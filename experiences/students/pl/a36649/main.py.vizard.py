# -*- coding: utf-8 -*-
"""Nocne Niebo - uwaznosc pod gwiazdami (Vizard 8.3.1, Desktop + VR OpenXR).
Oparte na wspolnym szablonie uruchomienia XR Living Lab (template/main.py).
"""
import os
import time
from collections import deque

import viz
import vizact
import vizinput
import vizshape


# =========================================================
# 1. URUCHOMIENIE WYŚWIETLANIA (DESKTOP / VR OPENXR)
# =========================================================
def start_display():
    choice = vizinput.choose(
        'Display mode / Tryb wyswietlania',
        ['Desktop / Monitor', 'VR / Gogle (OpenXR)'],
    )
    viz.setMultiSample(4)
    viz.setOption('viz.default_key.quit', 0)
    viz.go()
    hmd = None
    if choice == 1:
        try:
            import openxr
            openxr.config.AssignDefaultInputActions = True
            client = openxr.getClient()
            if client is None:
                raise RuntimeError('No OpenXR runtime / Brak runtime OpenXR')
            for space in (openxr.REFERENCE_SPACE_STAGE, openxr.REFERENCE_SPACE_LOCAL_FLOOR):
                if client.isReferenceSpaceSupported(space):
                    client.setReferenceSpace(space)
                    break
            else:
                raise RuntimeError('Floor tracking unavailable / Brak sledzenia podlogi')
            hmd = openxr.HMD(window=viz.MainWindow)
            head = hmd.getSensor()
            if head is None:
                raise RuntimeError('No head sensor / Brak sensora glowy')
            hmd.setMonoMirror(True)
            viz.mouse.setOverride(viz.ON)
            link = viz.link(head, viz.MainView)
            print('VR / Gogle: OpenXR')
            return ('VR', openxr, client, hmd, link)
        except Exception as exc:
            if hmd is not None:
                try:
                    hmd.remove()
                except Exception:
                    pass
            print('VR failed; desktop fallback / Blad VR; tryb desktop:', exc)
    viz.mouse.setOverride(viz.ON)
    # Pozycja leżąca/półleżąca na polanie, wzrok skierowany w górę na niebo (tylko Desktop)
    viz.MainView.setPosition([0, 0.4, 0])
    viz.MainView.setEuler([0, -45, 0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)


class ControllerButtons:
    # Rising edges only; ignore held buttons on focus regain.
    # Tylko nowe nacisniecia; ignoruj przytrzymanie po odzyskaniu fokusu.
    def __init__(self, display, bindings):
        self.mode, self.xr, self.client, self.hmd, self.link = display
        self.bindings = bindings
        self.previous = None
        self.warned = False

    def update(self):
        if self.mode != 'VR':
            return
        try:
            if self.client.getSessionState() != self.xr.SESSION_STATE_FOCUSED:
                self.previous = None
                return
            right = self.xr.getRightHand()
            if right is None:
                self.previous = None
                return
            current = [
                bool(right.getInputState(getattr(self.xr, name)))
                for name, callback in self.bindings
            ]
        except Exception as exc:
            self.previous = None
            if not self.warned:
                print('Controller unavailable; use keyboard / Kontroler niedostepny; uzyj klawiatury:', exc)
                self.warned = True
            return
        previous = self.previous
        self.previous = current
        if previous is not None:
            for i, pressed in enumerate(current):
                if pressed and not previous[i]:
                    self.bindings[i][1]()


# =========================================================
# 2. KONFIGURACJA SESJI I BIOPAC
# =========================================================
MARKER_MODE = 'OFF'      # 'OFF', 'TTL', 'NDT'
TTL_PORT = None          # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2  # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05   # Zero interval / Przerwa w stanie 0
MARKER_LOG = 'markers_log.csv'

# Czasy etapów w sekundach (łącznie 5 min = 300 s)
INTRO_DURATION = 45.0
EXERCISE_DURATION = 225.0  # 3 min 45 s
END_DURATION = 30.0
SESSION_SECONDS = INTRO_DURATION + EXERCISE_DURATION + END_DURATION

display = start_display()
mode = display[0]

# Desktop: strzałki obracają widok. VR: fizyczne śledzenie głowy, bez sztucznego ruchu.
DEFAULT_DESKTOP_POS = [0, 0.4, 0]
DEFAULT_DESKTOP_YAW = 0.0
DEFAULT_DESKTOP_PITCH = -45.0
yaw = DEFAULT_DESKTOP_YAW
pitch = DEFAULT_DESKTOP_PITCH


def look():
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    dt = min(viz.getFrameElapsed(), 0.1)
    yaw += 55 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) - int(viz.key.isDown(viz.KEY_LEFT)))
    pitch += 40 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) - int(viz.key.isDown(viz.KEY_UP)))
    pitch = max(-80, min(80, pitch))
    viz.MainView.setEuler([yaw, pitch, 0])


def home():
    global yaw, pitch
    if mode == 'DESKTOP':
        yaw = DEFAULT_DESKTOP_YAW
        pitch = DEFAULT_DESKTOP_PITCH
        viz.MainView.setPosition(DEFAULT_DESKTOP_POS)
        viz.MainView.setEuler([yaw, pitch, 0])


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resolve_asset(rel_path):
    """Szuka zasobu względem katalogu roboczego lub katalogu ze skryptem."""
    if os.path.exists(rel_path):
        return rel_path
    full_path = os.path.join(BASE_DIR, rel_path)
    if os.path.exists(full_path):
        return full_path
    return None


# =========================================================
# 3. SCENA 3D: NIEBO 360° (HDRI), POLANA I 3 KONSTELACJE
# =========================================================
viz.clearcolor(0.02, 0.03, 0.08)

# Podłoże (ciemna polana)
ground = vizshape.addPlane(size=(100, 100), axis=vizshape.AXIS_Y)
ground.color(0.03, 0.09, 0.04)

# Kopuła nocnego nieba z Twojej tekstury (ambientCG, CC0)
sky_path = resolve_asset('assets/NightSkyHDRI003_4K_TONEMAPPED.jpg')
if sky_path:
    sky_dome = vizshape.addSphere(radius=60, slices=48, stacks=48, flipFaces=True)
    sky_tex = viz.addTexture(sky_path)
    sky_dome.texture(sky_tex)
    sky_dome.disable(viz.LIGHTING)
else:
    print('UWAGA: Nie znaleziono pliku assets/NightSkyHDRI003_4K_TONEMAPPED.jpg – używam ciemnego tła.')


def create_constellation(points, edges, color=(0.65, 0.85, 1.0)):
    """Tworzy gładkie, świecące gwiazdy z delikatną poświatą i linie łączące konstelację."""
    group = viz.addGroup()
    lines = []

    # Gwiazdy konstelacji (małe jądro + jedna wewnętrzna poświata)
    for p in points:
        # 1. Jasne, małe jądro gwiazdy
        core = vizshape.addSphere(radius=0.07, slices=24, stacks=24, parent=group)
        core.setPosition(p)
        core.color(1.0, 1.0, 0.96)
        core.emissive(1.0, 1.0, 0.96)
        core.disable(viz.LIGHTING)

        # 2. Wewnętrzna poświata
        glow1 = vizshape.addSphere(radius=0.15, slices=24, stacks=24, parent=group)
        glow1.setPosition(p)
        glow1.color(0.8, 0.9, 1.0)
        glow1.emissive(0.8, 0.9, 1.0)
        glow1.alpha(0.28)
        glow1.disable(viz.LIGHTING)
        glow1.blendFunc(viz.GL_SRC_ALPHA, viz.GL_ONE)

    # Linie łączące gwiazdy
    for i, j in edges:
        viz.startLayer(viz.LINES)
        viz.lineWidth(2.0)
        viz.vertexColor(*color)
        viz.vertex(points[i])
        viz.vertex(points[j])
        line_node = viz.endLayer(parent=group)
        line_node.disable(viz.LIGHTING)
        line_node.alpha(0.0)
        lines.append(line_node)

    return group, lines


# Współrzędne 3 konstelacji na niebie nad użytkownikiem
wielki_woz_pts = [(-6, 14, 12), (-4, 15, 12), (-2, 14.5, 12), (0, 14, 12), (0.5, 12.2, 12), (3, 12.5, 12), (3.2, 14.5, 12)]
wielki_woz_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]

kasjopeja_pts = [(-10, 16, 10), (-8.5, 14, 10), (-7, 15.5, 10), (-5.5, 13.8, 10), (-4, 16, 10)]
kasjopeja_edges = [(0, 1), (1, 2), (2, 3), (3, 4)]

orion_pts = [(5, 17, 11), (8, 17.5, 11), (5.8, 14.5, 11), (6.5, 14.6, 11), (7.2, 14.7, 11), (5.2, 11.5, 11), (8.2, 12, 11)]
orion_edges = [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 1), (5, 6)]

group_c1, lines_c1 = create_constellation(wielki_woz_pts, wielki_woz_edges)
group_c2, lines_c2 = create_constellation(kasjopeja_pts, kasjopeja_edges)
group_c3, lines_c3 = create_constellation(orion_pts, orion_edges)


def fade_lines(line_list, target_alpha, duration=4.0):
    for node in line_list:
        node.clearActionList()
        node.addAction(vizact.fadeTo(target_alpha, time=duration))


def focus_constellation(group, line_list, active=True, duration=4.0):
    """Rozjaśnia i delikatnie powiększa aktywną konstelację (bez ruszania kamery)."""
    group.clearActionList()
    if active:
        fade_lines(line_list, 1.0, duration)
        group.addAction(vizact.sizeTo([1.08, 1.08, 1.08], time=duration))
    else:
        fade_lines(line_list, 0.25, duration)
        group.addAction(vizact.sizeTo([1.0, 1.0, 1.0], time=duration))


# =========================================================
# 4. AUDIO I INTERFEJS (TEKST NA EKRANIE / W PRZESTRZENI VR)
# =========================================================
def load_audio_safe(path, volume=1.0, loop=False):
    resolved = resolve_asset(path)
    if resolved:
        audio = viz.addAudio(resolved)
        audio.volume(volume)
        audio.loop(viz.ON if loop else viz.OFF)
        return audio
    return None


# Balans: muzyka cicho w tle (25%), lektor wyraźnie głośniej (100%)
music = load_audio_safe('assets/clair_de_lune.mp3', volume=0.25, loop=True)
voice_intro = load_audio_safe('assets/instrukcja_etap1.wav', volume=1.0)
voice_ex = load_audio_safe('assets/instrukcja_etap2.wav', volume=1.0)
voice_end = load_audio_safe('assets/instrukcja_etap3.wav', volume=1.0)

# W VR tekst umieszczony jest w przestrzeni 3D (viz.SCREEN nie wyświetla się poprawnie w goglach)
if mode == 'VR':
    hud_text = viz.addText('', parent=viz.WORLD)
    hud_text.setPosition([0, 2.2, 3.5])
    hud_text.setEuler([0, -15, 0])
    hud_text.setScale([0.11, 0.11, 0.11])
    hud_text.resolution(1)
    hud_text.alignment(viz.ALIGN_CENTER_CENTER)
    hud_text.color(0.95, 0.95, 1.0)
    hud_text.disable(viz.LIGHTING)
else:
    hud_text = viz.addText('', parent=viz.SCREEN)
    hud_text.setPosition(0.5, 0.18)
    hud_text.alignment(viz.ALIGN_CENTER_BOTTOM)
    hud_text.fontSize(22)
    hud_text.color(0.95, 0.95, 1.0)


def stop_all_audio():
    for a in (music, voice_intro, voice_ex, voice_end):
        if a:
            a.stop()


# =========================================================
# 5. STOPKA BIOPAC (OFF / TTL / NDT) + ZAPIS CSV
# =========================================================
server = None
ttl = None
marker_failed = False
ttl_queue = deque()
ttl_state = 'IDLE'
ttl_deadline = 0.0


def log_marker_csv(code, name):
    """Zapisuje znacznik do lokalnego pliku CSV niezależnie od trybu BIOPAC."""
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    line = f'{timestamp},{code},{name}\n'
    try:
        log_path = os.path.join(BASE_DIR, MARKER_LOG)
        header_needed = not os.path.exists(log_path)
        with open(log_path, 'a', encoding='utf-8') as f:
            if header_needed:
                f.write('timestamp,code,label\n')
            f.write(line)
    except Exception as exc:
        print('Błąd zapisu markera CSV:', exc)


def marker_error(exc):
    global marker_failed, ttl_state
    marker_failed = True
    ttl_queue.clear()
    ttl_state = 'IDLE'
    print('MARKER ERROR / BLAD MARKERA:', MARKER_MODE, exc)
    if ttl is not None:
        try:
            ttl.write(0, TTL_PORT)
        except Exception as reset_error:
            print('TTL ZERO FAILED / BLAD ZEROWANIA:', reset_error)


if MARKER_MODE not in ('OFF', 'TTL', 'NDT'):
    raise ValueError('MARKER_MODE must be OFF, TTL or NDT')

try:
    if MARKER_MODE == 'NDT':
        import biopacndt
        server = biopacndt.AcqNdtQuickConnect()
        if server is None:
            raise RuntimeError('No AcqKnowledge server / Brak serwera')
    elif MARKER_MODE == 'TTL':
        if type(TTL_PORT) is not int or TTL_PORT <= 0:
            raise ValueError('Set verified TTL_PORT / Ustaw sprawdzony TTL_PORT')
        if TTL_PULSE_SECONDS <= 0 or TTL_GAP_SECONDS <= 0:
            raise ValueError('TTL times must be positive / Czasy TTL musza byc dodatnie')
        import vizparallel
        ttl = vizparallel
        ttl.write(0, TTL_PORT)
    print('MARKER MODE / TRYB:', MARKER_MODE, '(verify recording / sprawdz zapis)')
except Exception as exc:
    marker_error(exc)


def ttl_tick():
    # Serialize pulses and leave a zero gap / Kolejkuj impulsy i rozdzielaj zerem.
    global ttl_state, ttl_deadline
    if MARKER_MODE != 'TTL' or marker_failed:
        return
    now = time.monotonic()
    try:
        if ttl_state == 'HIGH' and now >= ttl_deadline:
            ttl.write(0, TTL_PORT)
            ttl_state = 'GAP'
            ttl_deadline = time.monotonic() + TTL_GAP_SECONDS
        elif ttl_state == 'GAP' and now >= ttl_deadline:
            ttl_state = 'IDLE'
        if ttl_state == 'IDLE' and ttl_queue:
            code, name = ttl_queue.popleft()
            ttl.write(code, TTL_PORT)
            sent = time.monotonic()
            ttl_state = 'HIGH'
            ttl_deadline = sent + TTL_PULSE_SECONDS
            print('TTL WRITE / ZAPIS', sent, code, name)
    except Exception as exc:
        marker_error(exc)


def marker(code, name):
    if type(code) is not int or not 1 <= code <= 255:
        raise ValueError('Marker code must be 1..255 / Kod musi byc 1..255')
    print('MARKER REQUEST / ZADANIE', time.monotonic(), MARKER_MODE, code, name)
    log_marker_csv(code, name)
    if MARKER_MODE == 'OFF':
        return
    if marker_failed:
        print('NOT SENT / NIE WYSLANO:', code, name)
        return
    if MARKER_MODE == 'NDT':
        try:
            server.insertGlobalEvent('stimulus', str(code), name)
        except Exception as exc:
            marker_error(exc)
    else:
        ttl_queue.append((code, name))
        if ttl_state == 'IDLE':
            ttl_tick()
        else:
            print('TTL QUEUED / W KOLEJCE:', code, name)


def marker_shutdown():
    if MARKER_MODE == 'TTL' and ttl is not None:
        if ttl_state == 'HIGH' or ttl_queue:
            print('TTL interrupted / Przerwany impuls lub kolejka:', len(ttl_queue))
        ttl_queue.clear()
        try:
            ttl.write(0, TTL_PORT)
        except Exception as exc:
            marker_error(exc)


# =========================================================
# 6. LOGIKA 3 ETAPÓW, TIMERY I STEROWANIE
# =========================================================
current_stage = 'idle'
started = None
closing = False
timers = []


def clear_timers():
    for t in timers:
        t.remove()
    timers.clear()


def schedule(delay, func):
    t = vizact.ontimer2(delay, 0, func)
    timers.append(t)


def reset_constellations():
    for g, l in ((group_c1, lines_c1), (group_c2, lines_c2), (group_c3, lines_c3)):
        g.clearActionList()
        g.setScale([1.0, 1.0, 1.0])
        fade_lines(l, 0.0, 0.5)


def show_idle_message():
    hud_text.message(
        'NOCNE NIEBO – UWAŻNOŚĆ POD GWIAZDAMI\n\n'
        'Znajdź wygodną pozycję i skieruj wzrok w stronę nieba.\n'
        'ENTER / A – rozpocznij sesję (5 min)\n'
        'SPACE / prawy spust – znacznik testowy  |  ESC – wyjdź'
    )


def start_experience():
    """Etap 1: Wprowadzenie (0:00 - 0:45)."""
    global current_stage, started
    if closing or started is not None:
        return
    clear_timers()
    stop_all_audio()
    reset_constellations()

    current_stage = 'intro'
    started = time.monotonic()

    marker(1, 'START')

    hud_text.message(
        'NOCNE NIEBO – UWAŻNOŚĆ POD GWIAZDAMI\n\n'
        'Znajdź wygodną pozycję i skieruj wzrok w stronę nieba.\n'
        'W każdej chwili możesz przerwać (ESC) lub zrestartować (R).\n'
        'N – przejdź od razu do ćwiczenia.'
    )

    if music:
        music.play()
    if voice_intro:
        voice_intro.play()

    schedule(INTRO_DURATION, start_exercise)


def start_exercise():
    """Etap 2: Ćwiczenie właściwe (0:45 - 4:30)."""
    global current_stage
    if started is None or closing:
        return
    clear_timers()
    current_stage = 'exercise'
    hud_text.message('')

    if voice_intro:
        voice_intro.stop()
    if voice_ex:
        voice_ex.play()

    # Sekwencyjne podświetlanie konstelacji (3 x 75 s = 225 s)
    focus_constellation(group_c1, lines_c1, True, 4.0)                    # Wielki Wóz
    schedule(70.0, lambda: focus_constellation(group_c1, lines_c1, False, 4.0))
    schedule(75.0, lambda: focus_constellation(group_c2, lines_c2, True, 4.0))   # Kasjopeja
    schedule(145.0, lambda: focus_constellation(group_c2, lines_c2, False, 4.0))
    schedule(150.0, lambda: focus_constellation(group_c3, lines_c3, True, 4.0))  # Orion

    # Ostatnie 25 sekund: wszystkie konstelacje delikatnie widoczne razem
    schedule(200.0, lambda: (
        fade_lines(lines_c1, 0.65, 4.0),
        fade_lines(lines_c2, 0.65, 4.0),
        fade_lines(lines_c3, 0.65, 4.0),
    ))
    schedule(EXERCISE_DURATION, start_end_stage)


def start_end_stage():
    """Etap 3: Wyciszenie i zakończenie (4:30 - 5:00)."""
    global current_stage
    if started is None or closing:
        return
    clear_timers()
    current_stage = 'outro'

    for g, l in ((group_c1, lines_c1), (group_c2, lines_c2), (group_c3, lines_c3)):
        g.clearActionList()
        g.addAction(vizact.sizeTo([1.0, 1.0, 1.0], time=4.0))
        fade_lines(l, 0.0, 5.0)

    if voice_ex:
        voice_ex.stop()
    if voice_end:
        voice_end.play()

    schedule(END_DURATION, end)


def end():
    """Zakończenie sesji (automatyczne po 5:00 lub ręczne: E / przycisk B)."""
    global current_stage, started
    if started is None:
        return
    clear_timers()
    started = None
    current_stage = 'end'

    for g, l in ((group_c1, lines_c1), (group_c2, lines_c2), (group_c3, lines_c3)):
        g.clearActionList()
        g.addAction(vizact.sizeTo([1.0, 1.0, 1.0], time=4.0))
        fade_lines(l, 0.0, 5.0)

    if voice_intro:
        voice_intro.stop()
    if voice_ex:
        voice_ex.stop()

    marker(2, 'END')

    hud_text.message(
        'Dziękujemy za chwilę uważności.\n\n'
        'ENTER / A – uruchom ponownie  |  R – reset  |  ESC – wyjdź'
    )


def abort():
    global current_stage, started
    clear_timers()
    stop_all_audio()
    if started is not None:
        started = None
        current_stage = 'aborted'
        marker(4, 'ABORT')


def reset():
    global current_stage
    if closing:
        return
    abort()
    reset_constellations()
    home()
    current_stage = 'idle'
    show_idle_message()
    marker(5, 'RESET')


def test_marker():
    if not closing:
        marker(3, 'TEST')


def skip_intro():
    if not closing and current_stage == 'intro' and started is not None:
        start_exercise()


def update():
    ttl_tick()
    if closing:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    look()
    buttons.update()
    if started is not None and time.monotonic() - started >= SESSION_SECONDS:
        end()


buttons = ControllerButtons(display, [
    ('CONTROLLER_A_BUTTON', start_experience),
    ('CONTROLLER_TRIGGER_BUTTON', test_marker),
    ('CONTROLLER_B_BUTTON', end),
])

vizact.onkeydown(viz.KEY_RETURN, start_experience)
vizact.onkeydown(' ', test_marker)
vizact.onkeydown('e', end)
vizact.onkeydown('E', end)
vizact.onkeydown('r', reset)
vizact.onkeydown('R', reset)
vizact.onkeydown('n', skip_intro)
vizact.onkeydown('N', skip_intro)
vizact.onkeydown(viz.KEY_HOME, home)


def request_exit():
    global closing
    if closing:
        return
    closing = True
    abort()
    # update() drains queued TTL pulses before quit / zakoncz impulsy przed wyjsciem.


def on_exit():
    # Forced close can truncate TTL; always try to reset to zero.
    # Wymuszone zamkniecie moze skrocic impuls; sprobuj wyzerowac.
    if not closing:
        abort()
    else:
        clear_timers()
        stop_all_audio()
    marker_shutdown()


vizact.onkeydown(viz.KEY_ESCAPE, request_exit)
viz.callback(viz.EXIT_EVENT, on_exit)
vizact.onupdate(0, update)

show_idle_message()
print('ENTER/A: START | SPACE/trigger: TEST | E/B: END | R: RESET | N: skip intro | HOME: view | ESC: exit')
