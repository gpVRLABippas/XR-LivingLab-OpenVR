# -*- coding: utf-8 -*-
"""XR Living Lab - Wystawa na leśnej polanie (Blisko-daleko / MBCT).
Autor: Mateusz Małolepszy (s35705)
Rok: 2026
Licencja kodu: GPL-3.0
Na podstawie minimalnego szablonu XR Living Lab IP PAN (WorldViz Vizard 8.3.1).
Bez zewnętrznych zasobów (geometria proceduralna). BIOPAC: domyślnie OFF.
"""
import math
import random
import time
from collections import deque

import viz
import vizact
import vizinput
import vizshape


def start_display():
    choice = vizinput.choose(
        'Display mode / Tryb wyswietlania',
        ['Desktop / Monitor', 'VR / Gogle (OpenXR)']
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
    viz.MainView.setPosition([0, 1.55, 0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)


class ControllerButtons:
    # Rising edges only; ignore held buttons on focus regain.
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


# Configuration / Konfiguracja
MARKER_MODE = 'OFF'      # 'OFF', 'TTL', 'NDT'
TTL_PORT = None          # Verified LPT I/O address
TTL_PULSE_SECONDS = 0.2
TTL_GAP_SECONDS = 0.05
SESSION_SECONDS = 300
SEED = 35705

display = start_display()
mode = display[0]
yaw = pitch = 0.0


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
        yaw = pitch = 0.0
        viz.MainView.setPosition([0, 1.55, 0])
        viz.MainView.setEuler([0, 0, 0])


# ----- YOUR SCENE / TWOJA SCENA -----
# Wystawa na leśnej polanie - 3 plany głębi (blisko, średnio, daleko)
viz.clearcolor(0.68, 0.78, 0.84)

# Podłoże polany
ground = vizshape.addBox(size=[80, 0.2, 80])
ground.setPosition([0, -0.1, 20])
ground.color([0.30, 0.42, 0.28])

# Ścieżka / oś prowadząca wzrok przez trzy plany
path = vizshape.addBox(size=[2.6, 0.04, 34])
path.setPosition([0, 0.01, 15])
path.color([0.55, 0.49, 0.40])


def add_tree(x, z, height=5.0):
    trunk_h = height * 0.45
    trunk = vizshape.addCylinder(height=trunk_h, radius=0.16, axis=vizshape.AXIS_Y)
    trunk.setPosition([x, trunk_h * 0.5, z])
    trunk.color([0.33, 0.25, 0.18])
    for i in range(3):
        cone = vizshape.addCone(
            height=height * (0.42 - i * 0.06),
            radius=height * (0.28 - i * 0.05),
            axis=vizshape.AXIS_Y
        )
        cone.setPosition([x, trunk_h + i * (height * 0.18) + 0.6, z])
        cone.color([0.16 + i * 0.03, 0.34 + i * 0.04, 0.22 + i * 0.02])


# Drzewa tworzące naturalną ramę polany (bez zasłaniania osi widoku)
rng = random.Random(SEED)
for side in (-1, 1):
    for i in range(14):
        tx = side * rng.uniform(4.2, 16.0)
        tz = rng.uniform(2.0, 38.0)
        add_tree(tx, tz, height=rng.uniform(4.5, 7.2))

# --- Plan 1: BLISKO (detal faktury/koloru, ~2.8 m) ---
near_plinth = vizshape.addBox(size=[0.7, 0.9, 0.7])
near_plinth.setPosition([-1.15, 0.45, 2.8])
near_plinth.color([0.82, 0.80, 0.75])

near_art = vizshape.addTorus(radius=0.28, tubeRadius=0.07)
near_art.setPosition([-1.15, 1.32, 2.8])
near_art.setEuler([0, 90, 20])
near_art.color([0.82, 0.46, 0.24])

near_label = viz.addText3D('1. BLISKO\nDetal i kształt')
near_label.alignment(viz.ALIGN_CENTER_CENTER)
near_label.setPosition([-1.15, 0.72, 2.43])
near_label.setScale([0.07, 0.07, 0.07])
near_label.color([0.15, 0.18, 0.16])
near_label.disable(viz.LIGHTING)

# --- Plan 2: ŚREDNIO (rzeźba w przestrzeni, ~9 m) ---
mid_plinth = vizshape.addBox(size=[1.4, 1.0, 1.4])
mid_plinth.setPosition([1.35, 0.5, 9.0])
mid_plinth.color([0.80, 0.79, 0.76])

mid_art_1 = vizshape.addBox(size=[0.95, 1.9, 0.22])
mid_art_1.setPosition([1.35, 1.95, 9.0])
mid_art_1.setEuler([22, 0, 0])
mid_art_1.color([0.24, 0.48, 0.62])

mid_art_2 = vizshape.addSphere(radius=0.38)
mid_art_2.setPosition([1.05, 1.85, 8.75])
mid_art_2.color([0.90, 0.78, 0.45])

mid_label = viz.addText3D('2. ŚREDNIO\nForma w przestrzeni')
mid_label.alignment(viz.ALIGN_CENTER_CENTER)
mid_label.setPosition([1.35, 0.75, 8.28])
mid_label.setScale([0.10, 0.10, 0.10])
mid_label.color([0.15, 0.18, 0.16])
mid_label.disable(viz.LIGHTING)

# --- Plan 3: DALEKO (monumentalna rama na tle lasu, ~22 m) ---
far_base = vizshape.addBox(size=[6.2, 0.5, 1.0])
far_base.setPosition([0, 0.25, 22.0])
far_base.color([0.75, 0.74, 0.70])

for side in (-1, 1):
    pillar = vizshape.addBox(size=[0.45, 4.4, 0.45])
    pillar.setPosition([side * 2.5, 2.7, 22.0])
    pillar.color([0.88, 0.85, 0.79])

top_beam = vizshape.addBox(size=[5.45, 0.45, 0.45])
top_beam.setPosition([0, 4.85, 22.0])
top_beam.color([0.88, 0.85, 0.79])

far_sun = vizshape.addSphere(radius=0.85)
far_sun.setPosition([0, 2.75, 22.0])
far_sun.color([0.86, 0.62, 0.28])

far_label = viz.addText3D('3. DALEKO\nCały horyzont')
far_label.alignment(viz.ALIGN_CENTER_CENTER)
far_label.setPosition([0, 0.30, 21.4])
far_label.setScale([0.18, 0.18, 0.18])
far_label.color([0.15, 0.18, 0.16])
far_label.disable(viz.LIGHTING)

# Krótka instrukcja 3D w polu widzenia (robocza wersja na zajęcia 1-2)
info_text = viz.addText3D(
    'Wystawa na leśnej polanie  |  Blisko – Średnio – Daleko\n'
    'Strzałki / głowa: rozglądanie   ENTER/A: start   ESC: wyjście'
)
info_text.alignment(viz.ALIGN_CENTER_CENTER)
info_text.setPosition([0, 2.35, 4.2])
info_text.setScale([0.075, 0.075, 0.075])
info_text.color([0.12, 0.17, 0.14])
info_text.disable(viz.LIGHTING)


def animate_art():
    t = viz.getFrameTime()
    near_art.setEuler([t * 12.0, 90, 20])
    far_sun.setPosition([0, 2.75 + 0.12 * math.sin(t * 0.6), 22.0])


vizact.onupdate(0, animate_art)
# ----------------------------------

# ----- BIOPAC FOOTER / STOPKA BIOPAC -----
server = None
ttl = None
marker_failed = False
ttl_queue = deque()
ttl_state = 'IDLE'
ttl_deadline = 0.0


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


started = None


def start():
    global started
    if not closing and started is None:
        started = time.monotonic()
        marker(1, 'START')


def end():
    global started
    if started is not None:
        started = None
        marker(2, 'END')


def abort():
    global started
    if started is not None:
        started = None
        marker(4, 'ABORT')


def reset():
    if closing:
        return
    abort()
    home()
    marker(5, 'RESET')


def test_marker():
    if not closing:
        marker(3, 'TEST')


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
    ('CONTROLLER_A_BUTTON', start),
    ('CONTROLLER_TRIGGER_BUTTON', test_marker),
    ('CONTROLLER_B_BUTTON', end),
])
vizact.onkeydown(viz.KEY_RETURN, start)
vizact.onkeydown(' ', test_marker)
vizact.onkeydown('e', end)
vizact.onkeydown('r', reset)
vizact.onkeydown(viz.KEY_HOME, home)
closing = False


def request_exit():
    global closing
    if closing:
        return
    closing = True
    abort()


def on_exit():
    if not closing:
        abort()
    marker_shutdown()


vizact.onkeydown(viz.KEY_ESCAPE, request_exit)
viz.callback(viz.EXIT_EVENT, on_exit)
vizact.onupdate(0, update)
print('ENTER/A: START | SPACE/trigger: TEST | E/B: END | R: RESET | HOME: view | ESC: exit')
