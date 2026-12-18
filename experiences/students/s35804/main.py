# -*- coding: utf-8 -*-
# Copyright (c) 2026 Jakub Bar
# SPDX-License-Identifier: GPL-3.0-only
# Project: Leśna galeria
# Na podstawie przykładu „Liście na strumieniu – alfa 0.1” (XR Living Lab, IP PAN).
# Zmodyfikowano 2026-12-11: chodzenie WASD, polana, granice chodzenia, start na brzegu.
# Zmodyfikowano 2026-12-17/18: wystawa obrazów, zasłony, strzałka, dźwięki, przebieg ćwiczenia, pauza, restart, znaczniki BIOPAC.
"""Liście na strumieniu — alfa 0.1 / WorldViz Vizard 8 / Windows.

Uruchom F5 w Vizardzie. Nie wymaga modeli, tekstur ani bibliotek zewnętrznych.
ENTER: start sesji; SPACJA: liść; P: pauza; R: nowa sesja;
H: napisy; strzałki: rozglądanie; HOME: przywróć widok; ESC: wyjście.

Desktop or OpenXR PC VR selected at launch / Wybór Desktop lub OpenXR przy starcie.
Quest 3: Link/Air Link. A starts, trigger releases, B pauses; keyboard R/ESC.
Quest 3: A start, spust wypuszcza liść, B pauza; klawiatura R/ESC.
No external Vizconnect file / Bez zewnętrznego pliku Vizconnect.
Hardware tests pending / Testy sprzętowe oczekują.
Napisy są obiektami świata 3D, a nie przechwyceniem ekranu jednego oka.

Alfa ma oprawę proceduralną, bez nagrania głosu i bez dźwięku.
Nie zapisuje treści myśli ani danych użytkownika. To prototyp ćwiczenia,
nie zwalidowany program profilaktyki nawrotów.

Sprawdzone źródła API:
https://docs.worldviz.com/vizard/latest/commands/viz/startLayer.htm
https://docs.worldviz.com/vizard/latest/commands/viz/vertex.htm
https://docs.worldviz.com/vizard/latest/commands/viz/addText3D.htm
https://docs.worldviz.com/vizard/latest/commands/vizact/onupdate.htm
https://docs.worldviz.com/vizard/latest/vizconnect_tutorial_inputs_navigators.htm
"""
import math
import os
import random
import viz
import vizact
import vizshape                   # ZMIANA 4: gotowe kształty, m.in. prostokąt na obraz
import time                       # ZMIANA 11: dokładny czas dla znaczników
from collections import deque     # ZMIANA 11: kolejka impulsów TTL

# PARAMETRY: metry, sekundy. Zmiana seed odtwarza inny układ otoczenia.
# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import viz
import vizact
import vizinput

def start_display():
    choice = vizinput.choose('Display mode / Tryb wyswietlania',
                             ['Desktop / Monitor', 'VR / Gogle (OpenXR)'])
    viz.setOption('viz.default_key.quit', 0)   # ZMIANA 11: ESC obsługujemy sami (markery)
    viz.setMultiSample(4)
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
    viz.MainView.setPosition([0,1.55,0])
    viz.MainWindow.fov(55)           # ZMIANA 9: szersze pole widzenia (było 40)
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
            current = [bool(right.getInputState(getattr(self.xr, name)))
                       for name, callback in self.bindings]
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

SEED = 2418
SESSION_SECONDS = 300.0
FLOW_SPEED = 0.36                  # m/s, prędkość oddalania się liści
AMBIENT_LEAVES = 16
MAX_USER_LEAVES = 14              # pula, bez tworzenia obiektów co klatkę
RELEASE_COOLDOWN = 1.5
STREAM_WIDTH = 3.8
STREAM_LENGTH = 34.0
EYE_HEIGHT = 1.55
WALK_SPEED = 1.8                  # m/s, spokojne tempo spaceru (ZMIANA 1)
TREES_PER_SIDE = 30               # ZMIANA 2: gęstszy las (było 15 drzew na brzeg)
POLANA_X, POLANA_Z = -8.5, 12.0   # ZMIANA 2: środek polany (lewy brzeg strumienia)
POLANA_R = 5.0                    # ZMIANA 2: promień polany w metrach
START_X, START_Z = -5.5, 0.0      # ZMIANA 2c: start na lewym brzegu, przy strumieniu
MIN_X, MAX_X = -13.0, -2.8        # ZMIANA 2c: granice chodzenia lewo-prawo
MIN_Z, MAX_Z = -1.0, 30.0         # ZMIANA 2c: granice chodzenia tył-przód
MOUSE_SENSITIVITY = 150           # ZMIANA 7: o ile stopni obraca przeciągnięcie przez całe okno
START_PITCH = 8.0                 # ZMIANA 7: lekko w dół, żeby obraz mieścił się w kadrze
VR_WALK_SPEED = 1.2               # ZMIANA 12: tempo chodzenia gałką w goglach (m/s)
STICK_DEADZONE = 0.2              # ZMIANA 12: małe wychylenie gałki ignorujemy

# ZMIANA 4: wystawa - trzy obrazy na brzegu polany
ART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
PAINTING_W, PAINTING_H = 1.6, 1.2    # rozmiar obrazu w metrach (proporcje 4:3)
PAINTING_Y = 1.5                     # wysokość środka obrazu (oczy są na 1.55)
PAINTINGS = [                        # plik, X, Z - w kolejności oglądania
    ('obraz1_swit_nad_jeziorem.jpg', -4.4, 12.7),
    ('obraz2_lesna_sciezka.jpg',     -8.5, 16.2),
    ('obraz3_laka.jpg',             -12.6, 12.7),
]


COVER_SECONDS = 2.5                  # ZMIANA 5: ile sekund trwa zwijanie zasłony
VIEW_DISTANCE = 1.7                  # ZMIANA 6: z jakiej odległości oglądamy obraz (metry)


# ZMIANA 8: dźwięki
AUDIO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio')
FOREST_VOLUME = 0.45                  # głośność tła: strumień i ptaki (0-1)
BELL_VOLUME = 0.8                    # głośność dzwonka (0-1)

# ZMIANA 9: przebieg ćwiczenia (czasy w sekundach)
ORIENT_SECONDS = 15.0                # rozejrzenie się po polanie na początku
WALK_TIMEOUT = 15.0                  # po tym czasie obraz odsłoni się sam
VIEW_SECONDS = 60.0                  # minuta z jednym obrazem
ENDING_SECONDS = 25.0                # zakończenie
ARRIVE_RADIUS = 0.8                  # jak blisko środka kręgu trzeba stanąć (metry)
TIME_SPEED = 1.0                     # ZMIANA 10: 1.0 = normalnie, 3.0 = 3x szybciej (do testów)
PEEK_AMOUNT = 0.3                    # ZMIANA 10: jak mocno uchylić zasłonę przed podejściem (1.0 = całkiem)
BOARD_X, BOARD_Z = START_X, 3.5      # tablica startowa: na brzegu, przed startem

# ZMIANA 11: znaczniki BIOPAC (jak w template/main.py)
MARKER_MODE = 'OFF'                  # 'OFF' (tylko konsola), 'TTL' lub 'NDT'
TTL_PORT = None                      # sprawdzony adres portu LPT (tylko dla TTL)
TTL_PULSE_SECONDS = 0.2              # szerokość impulsu TTL
TTL_GAP_SECONDS = 0.05               # przerwa między impulsami TTL

class HardwareRig(object):
    def __init__(self):
        self.yaw, self.pitch = 0.0, START_PITCH   # ZMIANA 7: było 16.0
        self.last_mouse = None               # ZMIANA 7: poprzednia pozycja myszy
        self.pos = [START_X, START_Z]        # ZMIANA 1: pozycja gracza na ziemi [x, z]
        self.display = start_display()
        self.mode = self.display[0]
        self.nav = viz.addGroup()            # ZMIANA 12: "platforma", na której stoisz w VR
        if self.mode == 'VR':
            self.display[4].postMultLinkable(self.nav)   # gogle liczone względem platformy
        self.home()

    def home(self):
        if self.mode == 'DESKTOP':
            self.yaw, self.pitch = 0.0, START_PITCH   # ZMIANA 7: było 16.0
            self.pos = [START_X, START_Z]   # ZMIANA 2c: HOME wraca na nowy start
            viz.MainView.setPosition([START_X, EYE_HEIGHT, START_Z])
            viz.MainView.setEuler([self.yaw, self.pitch, 0])
        else:
            self.nav.setPosition([START_X, -.15, START_Z])   # ZMIANA 12: start w VR na brzegu

    def update_vr(self, dt):
        # ZMIANA 12: chodzenie lewą gałką kontrolera, w stronę, w którą patrzysz.
        try:
            hand = self.display[1].getLeftHand()
            if hand is None:
                return
            stick = hand.getInputState(self.display[1].CONTROLLER_THUMBSTICK_VALUE)
            side, forward = float(stick[0]), float(stick[1])
        except Exception:
            return                               # brak kontrolera - po prostu nie chodzimy
        if abs(side) < STICK_DEADZONE:
            side = 0.0
        if abs(forward) < STICK_DEADZONE:
            forward = 0.0
        if not (side or forward):
            return
        head = viz.MainView.getPosition()        # gdzie jesteś w świecie
        rad = math.radians(viz.MainView.getEuler()[0])   # gdzie patrzysz
        step = VR_WALK_SPEED * dt
        dx = step * (forward * math.sin(rad) + side * math.cos(rad))
        dz = step * (forward * math.cos(rad) - side * math.sin(rad))
        dx = max(MIN_X, min(MAX_X, head[0] + dx)) - head[0]   # granice polany
        dz = max(MIN_Z, min(MAX_Z, head[2] + dz)) - head[2]
        x, y, z = self.nav.getPosition()
        self.nav.setPosition([x + dx, y, z + dz])   # przesuwamy platformę razem z Tobą

    def update(self, dt):
        if self.mode != 'DESKTOP':
            self.update_vr(dt)                   # ZMIANA 12
            return
        self.yaw += 32 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) -
                               int(viz.key.isDown(viz.KEY_LEFT)))
        self.pitch += 25 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) -
                                 int(viz.key.isDown(viz.KEY_UP)))
                # ZMIANA 7: rozglądanie myszką - przytrzymaj lewy przycisk i przeciągnij.
        if viz.mouse.getState() & viz.MOUSEBUTTON_LEFT:
            mx, my = viz.mouse.getPosition()     # pozycja w oknie: od 0 do 1
            if self.last_mouse is not None:
                self.yaw += (mx - self.last_mouse[0]) * MOUSE_SENSITIVITY
                self.pitch -= (my - self.last_mouse[1]) * MOUSE_SENSITIVITY * .6
            self.last_mouse = (mx, my)
        else:
            self.last_mouse = None
        self.pitch = max(-25, min(65, self.pitch))
        viz.MainView.setEuler([self.yaw, self.pitch, 0])
        
                # ZMIANA 1: chodzenie W/S (przód/tył) i A/D (krok w bok).
        forward = int(viz.key.isDown('w')) - int(viz.key.isDown('s'))
        side = int(viz.key.isDown('d')) - int(viz.key.isDown('a'))
        if forward or side:
            rad = math.radians(self.yaw)   # kierunek, w którym patrzysz
            step = WALK_SPEED * dt         # ile metrów w tej klatce
            self.pos[0] += step * (forward * math.sin(rad) + side * math.cos(rad))
            self.pos[1] += step * (forward * math.cos(rad) - side * math.sin(rad))
                        # ZMIANA 2c: nie pozwól wyjść poza prostokąt chodzenia.
            self.pos[0] = max(MIN_X, min(MAX_X, self.pos[0]))
            self.pos[1] = max(MIN_Z, min(MAX_Z, self.pos[1]))
            viz.MainView.setPosition([self.pos[0], EYE_HEIGHT, self.pos[1]])


def mesh(triangles, color):
    viz.startLayer(viz.TRIANGLES)
    for tri in triangles:
        for point in tri:
            viz.vertex(point)
    node = viz.endLayer()
    node.color(color)
    node.disable(viz.LIGHTING)
    node.disable(viz.CULL_FACE)
    return node


def quad(a, b, c, d, color):
    return mesh([(a, b, c), (a, c, d)], color)


def box(position, size, color):
    x, y, z = [s * .5 for s in size]
    p = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
         (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),
             (3,2,6,7),(0,3,7,4),(1,5,6,2)]
    triangles = []
    for a,b,c,d in faces:
        triangles.extend([(p[a],p[b],p[c]), (p[a],p[c],p[d])])
    node = mesh(triangles, color)
    node.setPosition(position)
    return node


def crown(position, radius, height, color):
    triangles = []
    for i in range(9):
        a, b = i * math.tau / 9, (i+1) * math.tau / 9
        triangles.append(((radius*math.cos(a),0,radius*math.sin(a)),
                          (0,height,0),
                          (radius*math.cos(b),0,radius*math.sin(b))))
    node = mesh(triangles, color)
    node.setPosition(position)
    return node

def disc(position, radius, color, segments=24):
    # ZMIANA 2: płaskie koło (trawa na polanie), złożone z 24 trójkątów jak pizza.
    triangles = []
    for i in range(segments):
        a, b = i * math.tau / segments, (i+1) * math.tau / segments
        triangles.append(((0,0,0),
                          (radius*math.cos(a),0,radius*math.sin(a)),
                          (radius*math.cos(b),0,radius*math.sin(b))))
    node = mesh(triangles, color)
    node.setPosition(position)
    return node
    
def painting(filename, x, z):
    # ZMIANA 4: jeden obraz w drewnianej ramie na dwóch słupkach.
    group = viz.addGroup()                       # "pudełko" na wszystkie części obrazu
    path = os.path.join(ART_DIR, filename)
    if not os.path.exists(path):
        print('BRAK PLIKU OBRAZU:', path)
    canvas = vizshape.addQuad(size=[PAINTING_W, PAINTING_H])
    canvas.texture(viz.addTexture(path))         # nakładamy obraz na prostokąt
    canvas.disable(viz.LIGHTING)                 # kolory obrazu bez cieniowania
    canvas.setParent(group)
    frame = box([0, 0, -.04], [PAINTING_W+.16, PAINTING_H+.16, .06], (.36,.25,.16))
    frame.setParent(group)                       # rama tuż za obrazem
    for post_x in (-.6, .6):                     # dwa słupki do ziemi
        post = box([post_x, -1.17, -.08], [.07, .98, .07], (.30,.21,.13))
        post.setParent(group)
    group.setPosition([x, PAINTING_Y, z])
    yaw = math.degrees(math.atan2(POLANA_X - x, POLANA_Z - z))
    group.setEuler([yaw, 0, 0])                  # obraz patrzy na środek polany
    return group

class Cover(object):
    # ZMIANA 5: zasłona na obraz, która zwija się do góry jak roleta.
    def __init__(self, painting_group):
        rod = box([0, PAINTING_H/2+.06, .05], [PAINTING_W+.2, .05, .05], (.25,.17,.10))
        rod.setParent(painting_group)            # drążek nad obrazem (nie zmienia się)
        self.hinge = viz.addGroup()              # "zawias" na górnej krawędzi obrazu
        self.hinge.setParent(painting_group)
        self.hinge.setPosition([0, PAINTING_H/2+.05, .03])
        cloth = box([0, -(PAINTING_H+.1)/2, 0], [PAINTING_W+.1, PAINTING_H+.1, .02], (.82,.76,.64))
        cloth.setParent(self.hinge)              # płótno zasłony wisi pod zawiasem
        self.amount = 0.0                        # 0 = zasłonięty, 1 = odsłonięty
        self.target = 0.0                        # do jakiego stanu zmierzamy

    def open(self):
        self.target = 1.0

    def close(self):
        self.target = 0.0
    
    def peek(self):
        # ZMIANA 10: uchyla zasłonę, żeby obraz przyciągnął uwagę z daleka.
        self.target = PEEK_AMOUNT

    def update(self, dt):
        step = dt / COVER_SECONDS                # ile przybliżyć się w tej klatce
        if self.amount < self.target:
            self.amount = min(self.target, self.amount + step)
        elif self.amount > self.target:
            self.amount = max(self.target, self.amount - step)
        smooth = self.amount * self.amount * (3 - 2*self.amount)   # łagodny start i koniec
        self.hinge.setScale([1, max(.001, 1 - smooth), 1])

def view_spot(i):
    # ZMIANA 6: punkt na ziemi przed obrazem nr i, z którego dobrze go widać.
    _, x, z = PAINTINGS[i]
    dx, dz = POLANA_X - x, POLANA_Z - z          # kierunek od obrazu do środka polany
    length = math.hypot(dx, dz)
    return x + dx/length*VIEW_DISTANCE, z + dz/length*VIEW_DISTANCE


class Guide(object):
    # ZMIANA 6: złota strzałka nad obrazem i jasny krąg na ziemi - "tu podejdź".
    def __init__(self):
        self.arrow = crown([0,0,0], .18, -.38, (1.0,.80,.30))   # stożek czubkiem w dół
        self.spot = disc([0,-.14,0], .55, (.95,.86,.52))
        self.base_y = PAINTING_Y + PAINTING_H/2 + .75             # wysokość nad obrazem
        self.arrow_x, self.arrow_z = 0.0, 0.0
        self.time = 0.0
        self.hide()

    def show(self, i):
        _, self.arrow_x, self.arrow_z = PAINTINGS[i]
        spot_x, spot_z = view_spot(i)
        self.spot.setPosition([spot_x, -.14, spot_z])
        self.arrow.visible(viz.ON)
        self.spot.visible(viz.ON)

    def hide(self):
        self.arrow.visible(viz.OFF)
        self.spot.visible(viz.OFF)

    def update(self, dt):
        self.time += dt
        wave = math.sin(self.time * 2.0)             # fala: od -1 do 1 i z powrotem
        self.arrow.setPosition([self.arrow_x, self.base_y + .08*wave, self.arrow_z])
        self.spot.alpha(.55 + .3*wave)               # krąg delikatnie pulsuje
        
def load_sound(filename, volume, loop=False):
    # ZMIANA 8: wczytuje plik dźwiękowy z folderu audio i ustawia głośność.
    path = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(path):
        print('BRAK PLIKU DŹWIĘKU:', path)
        return None
    sound = viz.addAudio(path)
    sound.volume(volume)
    sound.loop(viz.ON if loop else viz.OFF)
    return sound



class Plaque(object):
    # ZMIANA 9: tabliczka z napisem pod obrazem (jak w muzeum).
    def __init__(self, painting_group):
        y = -(PAINTING_H/2 + .27)                # tuż pod ramą obrazu
        self.board = box([0, y, .02], [1.8, .36, .03], (.15,.23,.22))
        self.board.setParent(painting_group)
        self.text = viz.addText3D('')
        self.text.setParent(painting_group)
        self.text.alignment(viz.ALIGN_CENTER_CENTER)
        self.text.setPosition([0, y, .045])
        self.text.setEuler([180, 0, 0])         # napis czytelny od strony polany
        self.text.setScale([.068,.068,.068])
        self.text.color(.95,.94,.83)
        self.text.disable(viz.LIGHTING)
        self.hide()

    def show(self, message):
        self.text.message(message)
        self.board.visible(viz.ON)
        self.text.visible(viz.ON)

    def hide(self):
        self.board.visible(viz.OFF)
        self.text.visible(viz.OFF)



def make_leaf(color):
    # Dwie lekko nachylone połowy dają wyraźny grzbiet liścia.
    outline = [(0,0,-.20),(-.10,0,-.09),(-.12,0,.035),
               (-.075,0,.13),(0,0,.23),(.075,0,.13),
               (.12,0,.035),(.10,0,-.09)]
    triangles = [((0,.018,0), outline[i], outline[(i+1)%8])
                 for i in range(8)]
    node = mesh(triangles, color)
    vein = quad((-.004,.020,-.17),(.004,.020,-.17),
                (.004,.020,.19),(-.004,.020,.19),(.36,.25,.10))
    vein.setParent(node)
    return node


class StreamScene(object):
    def __init__(self):
        rng = random.Random(SEED)
        viz.clearcolor(.69,.80,.81)
        box([0,-.31,14], [90,.3,90], (.29,.39,.29))
                # ZMIANA 2: jaśniejsza trawa polany, 1 cm nad ziemią.
        disc([POLANA_X,-.15,POLANA_Z], POLANA_R, (.40,.52,.31))
        w = STREAM_WIDTH * .5
        quad((-w,-.025,-2),(-w,-.025,STREAM_LENGTH),
             (w,-.025,STREAM_LENGTH),(w,-.025,-2),(.24,.46,.49))
        for side in [-1,1]:
            box([side*(w+.22),-.055,15], [.44,.13,34], (.46,.46,.32))
        # Pomost do początku strumienia, poziom stóp y=0.
        for i in range(12):
            box([0,-.045,-1.5+i*.23], [2.1,.09,.21],
                (.42+(i%3)*.018,.33+(i%3)*.013,.23))
        for side in [-1,1]:
            for i in range(TREES_PER_SIDE):   # ZMIANA 2: było range(15)
                x = side*rng.uniform(3.3,14)
                z = rng.uniform(3,34)
                h = rng.uniform(3.4,6.5)
                # ZMIANA 2: drzewo bliżej środka polany niż jej promień - pomijamy.
                if math.hypot(x - POLANA_X, z - POLANA_Z) < POLANA_R:
                    continue
                box([x,h*.32,z], [.23,h*.64,.23], (.32,.29,.22))
                for layer in range(3):
                    crown([x,h*.32+layer*h*.16,z],
                          h*(.29-layer*.055),h*.40,
                          (.20+layer*.03,.34+layer*.045,.28+layer*.015))
        self.ripples = []
        for i in range(42):
            length = rng.uniform(.13,.5)
            node = quad((-.012,0,0),(.012,0,0),(.012,0,length),
                        (-.012,0,length),(.37,.58,.59))
            self.ripples.append((node,rng.uniform(-w+.1,w-.1),
                                 rng.uniform(1.2,STREAM_LENGTH),rng.uniform(0,6)))
        self.leaves = []
        for i in range(AMBIENT_LEAVES + MAX_USER_LEAVES):
            user = i >= AMBIENT_LEAVES
            color = (.88,.65,.25) if user else rng.choice([
                (.68,.48,.22),(.58,.61,.30),(.78,.55,.27)])
            node = make_leaf(color)
            node.setScale([1.25,1.25,1.25] if user else [.9,.9,.9])
            item = dict(node=node, user=user, active=not user,
                        x=rng.uniform(-1.2,1.2),z=rng.uniform(2,32),
                        phase=rng.uniform(0,6.28),speed=rng.uniform(.85,1.15))
            node.visible(not user)
            self.leaves.append(item)
        self.time = 0.0
        self.update(0)

    def release(self):
        free = next((v for v in self.leaves if v['user'] and not v['active']),None)
        if free is None:
            return False
        free.update(active=True, x=.10*math.sin(self.time), z=2.05)
        free['node'].visible(True)
        self.update(0)
        return True

    def reset_user_leaves(self):
        for v in self.leaves:
            if v['user']:
                v['active'] = False
                v['node'].visible(False)

    def update(self, dt):
        self.time += dt
        t = self.time
        for node,x,z,phase in self.ripples:
            node.setPosition([x+.025*math.sin(t*.3+phase),-.016,
                              1.2+(z-1.2+t*FLOW_SPEED*.8)%(STREAM_LENGTH-1.2)])
        for v in self.leaves:
            if not v['active']:
                continue
            v['z'] += dt*FLOW_SPEED*v['speed']
            if v['z'] > STREAM_LENGTH:
                if v['user']:
                    v['active'] = False
                    v['node'].visible(False)
                    continue
                v['z'] = 1.3
            p = v['phase']
            drift = .12*math.sin(.31*t+p)+.045*math.sin(.73*t+2*p)
            v['node'].setPosition([v['x']+drift,.012+.004*math.sin(t+p),v['z']])
            v['node'].setEuler([25*math.sin(.21*t+p),
                               2*math.sin(.8*t+p),3*math.sin(.61*t+p)])


# ZMIANA 9: teksty ćwiczenia "Jedna minuta z dziełem"
INTRO_TEXT = ('Leśna galeria\n'
              'Na polanie czekają trzy zasłonięte obrazy.\n'
              'Przy każdym spędzisz około minuty na spokojnym patrzeniu.\n'
              'Złota strzałka pokaże, dokąd podejść. Dzwonek oznacza koniec minuty.\n'
              'Naciśnij ENTER lub A, gdy chcesz zacząć.')
ORIENT_TEXT = ('Rozejrzyj się po polanie.\n'
               'Posłuchaj strumienia i ptaków.\n'
               'Oddychaj tak, jak jest Ci wygodnie.\n'
               'Za chwilę pojawi się złota strzałka.')
AWAY_TEXT = 'Ćwiczenie trwa przy obrazach na polanie.'
WALK_TEXT = 'Podejdź spokojnie do obrazu\ni stań w jasnym kręgu.'
VIEW_TEXTS = [   # trzy wskazówki na każdą minutę: 0-20 s, 20-40 s, 40-60 s
    ['Patrz spokojnie.\nZauważ kolory światła i wody.',
     'Nie musisz oceniać ani nazywać.\nPo prostu patrz.',
     'Jeśli uwaga odpłynie, to w porządku.\nŁagodnie wróć do obrazu.'],
    ['Zauważ linie i kształty drzew.',
     'Gdy pojawi się ocena,\nzauważ ją i wróć do patrzenia.',
     'Poszukaj jednego szczegółu,\nktóry umknął za pierwszym razem.'],
    ['Zauważ, jak kolory się przenikają.',
     'Myśli przychodzą i odchodzą.\nObraz zostaje.',
     'Oddychaj spokojnie.\nOstatnie chwile z tym obrazem.'],
]
ENDING_TEXT = 'Na dziś wystarczy.\nSpójrz jeszcze raz na całą wystawę.\nJaki szczegół zapamiętasz?'
DONE_TEXT = 'Dziękuję za ten spacer.\nR - zacznij od nowa\nESC - wyjście'
PAUSE_TEXT = 'Pauza\nMożesz przerwać w dowolnym momencie.\nP lub B - wróć do ćwiczenia.'
HINT_TEXT = ('ENTER/A: start   W A S D: chodzenie   mysz/strzałki: rozglądanie\n'
             'P/B: pauza   R: od nowa   H: napisy   ESC: wyjście')


class Experience(object):
    # ZMIANA 9: przebieg ćwiczenia "Jedna minuta z dziełem".
    # Etapy: INTRO -> ORIENT -> (WALK -> VIEW) x 3 -> END -> DONE
    def __init__(self, scene):
        self.scene = scene
        self.show_text = True
        # Tablica startowa: na brzegu, na wprost miejsca startu.
        self.board = box([BOARD_X,1.38,BOARD_Z],[3.45,1.10,.045],(.15,.23,.22))
        self.text = viz.addText3D('')
        self.text.alignment(viz.ALIGN_CENTER_CENTER)
        self.text.setPosition([BOARD_X,1.47,BOARD_Z-.05])
        self.text.setScale([.072,.072,.072])
        self.text.color(.95,.94,.83)
        self.text.disable(viz.LIGHTING)
        self.hint = viz.addText3D(HINT_TEXT)
        self.hint.alignment(viz.ALIGN_CENTER_CENTER)
        self.hint.setPosition([BOARD_X,.93,BOARD_Z-.05])
        self.hint.setScale([.042,.042,.042])
        self.hint.color(.77,.83,.76)
        self.hint.disable(viz.LIGHTING)
        self.plaques = [Plaque(p) for p in paintings]   # tabliczki pod obrazami
        self.paused = False
        self.reset()

    def reset(self):
        # Wszystko wraca do stanu początkowego: zasłony, strzałka, czas, pozycja.
        if self.paused:
            self.pause()                        # ZMIANA 10: najpierw wyłącz pauzę (napis, dźwięk)
        self.stage = 'INTRO'
        self.index = 0                 # który obraz (0, 1, 2)
        self.stage_time = 0.0          # ile sekund trwa obecny etap
        self.paused = False
        self.last_message = None
        for cover in covers:
            cover.close()
        guide.hide()
        rig.home()
        self.refresh()

    def start(self):
        if self.stage == 'INTRO':
            marker(1, 'START')                  # ZMIANA 11
            self.go('ORIENT')

    def active(self):
        # ZMIANA 11: czy ćwiczenie właśnie trwa?
        return self.stage in ('ORIENT', 'WALK', 'VIEW', 'END')

    def restart(self):
        # ZMIANA 11: klawisz R - przerwij (jeśli trwa) i przygotuj od nowa.
        if self.paused:
            self.pause()
        if self.active():
            marker(4, 'ABORT')
        self.reset()
        marker(5, 'RESET')

    def go(self, stage):
        # Przejście do nowego etapu i to, co ma się wtedy wydarzyć.
        self.stage = stage
        self.stage_time = 0.0
        if stage == 'WALK':
            guide.show(self.index)              # strzałka nad kolejnym obrazem
            covers[self.index].peek()           # ZMIANA 10: uchylona zasłona przyciąga wzrok
        elif stage == 'VIEW':
            guide.hide()
            covers[self.index].open()           # odsłaniamy obraz
            marker(11 + self.index, 'OBRAZ_%d_START' % (self.index + 1))   # ZMIANA 11
        elif stage == 'END':
            for cover in covers:
                cover.open()                    # na koniec cała wystawa
        elif stage == 'DONE':
            marker(2, 'END')                    # ZMIANA 11: pełny przebieg ukończony
        self.refresh()

    def pause(self):
        if self.stage in ('ORIENT', 'WALK', 'VIEW', 'END'):
            self.paused = not self.paused
            pause_label.visible(self.paused)    # ZMIANA 10: duży napis PAUZA na ekranie
            if forest_sound:
                if self.paused:
                    forest_sound.pause()        # cisza = wyraźny znak pauzy
                else:
                    forest_sound.play()         # gra dalej od tego samego miejsca
            self.refresh()
            if self.paused:
                marker(6, 'PAUSE')              # ZMIANA 11
            else:
                marker(7, 'RESUME')

    def toggle_text(self):
        self.show_text = not self.show_text
        for node in [self.board, self.text, self.hint]:
            node.visible(self.show_text)
        self.last_message = None                # wymuś odświeżenie tabliczek
        self.refresh()

    def arrived(self):
        # Czy użytkownik stoi w kręgu przed obecnym obrazem?
        pos = viz.MainView.getPosition()
        spot_x, spot_z = view_spot(self.index)
        return math.hypot(pos[0] - spot_x, pos[2] - spot_z) < ARRIVE_RADIUS

    def current_message(self):
        # Zwraca (gdzie, tekst). "gdzie" to 'board' albo numer obrazu.
        last = len(PAINTINGS) - 1
        if self.stage == 'INTRO':
            where, message = 'board', INTRO_TEXT
        elif self.stage == 'ORIENT':
            where, message = 'board', ORIENT_TEXT
        elif self.stage == 'WALK':
            where, message = self.index, WALK_TEXT
        elif self.stage == 'VIEW':
            part = min(2, int(self.stage_time / (VIEW_SECONDS / 3)))
            where, message = self.index, VIEW_TEXTS[self.index][part]
        elif self.stage == 'END':
            where, message = last, ENDING_TEXT
        else:
            where, message = last, DONE_TEXT
        if self.paused:
            message = PAUSE_TEXT
        return where, message

    def refresh(self):
        where, message = self.current_message()
        if (where, message) == self.last_message:
            return                              # nic się nie zmieniło
        self.last_message = (where, message)
        for plaque in self.plaques:
            plaque.hide()
        if where == 'board':
            self.text.message(message)
        else:
            self.text.message(AWAY_TEXT)
            if self.show_text:
                self.plaques[where].show(message)

    def update(self, dt):
        self.scene.update(dt)                   # strumień i liście płyną zawsze
        if not self.paused and self.stage not in ('INTRO', 'DONE'):
            self.stage_time += dt * TIME_SPEED   # ZMIANA 10
            if self.stage == 'ORIENT' and self.stage_time >= ORIENT_SECONDS:
                self.go('WALK')
            elif self.stage == 'WALK':
                if self.arrived() or self.stage_time >= WALK_TIMEOUT:
                    self.go('VIEW')
            elif self.stage == 'VIEW' and self.stage_time >= VIEW_SECONDS:
                ring_bell()                     # koniec minuty
                marker(21 + self.index, 'OBRAZ_%d_KONIEC' % (self.index + 1))   # ZMIANA 11
                covers[self.index].close()
                if self.index < len(PAINTINGS) - 1:
                    self.index += 1
                    self.go('WALK')
                else:
                    self.go('END')
            elif self.stage == 'END' and self.stage_time >= ENDING_SECONDS:
                self.go('DONE')
        self.refresh()
# ----- ZMIANA 11: STOPKA BIOPAC (skopiowana z template/main.py XR Living Lab) -----
# OFF: znaczniki tylko w konsoli. TTL: port LPT (vizparallel). NDT: AcqKnowledge przez sieć.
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

closing = False
# ----- koniec stopki BIOPAC -----



rig = HardwareRig()
scene = StreamScene()
paintings = [painting(f, x, z) for f, x, z in PAINTINGS]   # ZMIANA 4
covers = [Cover(p) for p in paintings]                       # ZMIANA 5
guide = Guide()                                              # ZMIANA 6
forest_sound = load_sound('las_i_ptaki.wav', FOREST_VOLUME, loop=True)   # ZMIANA 8
bell_sound = load_sound('dzwonek.wav', BELL_VOLUME)
if forest_sound:
    forest_sound.play()                                      # tło gra od startu


def ring_bell():
    # ZMIANA 8: dzwonek - sygnał końca minuty przy obrazie.
    if bell_sound:
        bell_sound.stop()                                    # przewiń na początek
        bell_sound.play()
pause_label = viz.addText('PAUZA\nP - wróć do ćwiczenia', viz.SCREEN)   # ZMIANA 10
pause_label.alignment(viz.ALIGN_CENTER_CENTER)
pause_label.setPosition([.5, .5, 0])         # środek ekranu (0-1)
pause_label.fontSize(46)
pause_label.setBackdrop(viz.BACKDROP_OUTLINE)
pause_label.visible(viz.OFF)
experience = Experience(scene)

def test_marker():
    # ZMIANA 11: SPACJA / spust - znacznik testowy (sprawdzenie zapisu).
    if not closing:
        marker(3, 'TEST')


def request_exit():
    # ZMIANA 11: ESC - przerwij (jeśli trwa), wyślij zaległe impulsy, potem zamknij.
    global closing
    if closing:
        return
    if experience.active():
        marker(4, 'ABORT')
    closing = True                               # update() zamknie program


def on_exit():
    # ZMIANA 11: zamknięcie okna krzyżykiem - też zaznacz przerwanie.
    if not closing and experience.active():
        marker(4, 'ABORT')
    marker_shutdown()



buttons = ControllerButtons(rig.display, [
    ('CONTROLLER_A_BUTTON', experience.start),
    ('CONTROLLER_TRIGGER_BUTTON', test_marker),   # ZMIANA 11
    ('CONTROLLER_B_BUTTON', experience.pause),
])

vizact.onkeydown(viz.KEY_RETURN, experience.start)
vizact.onkeydown('p', experience.pause)
vizact.onkeydown('r', experience.restart)     # ZMIANA 11: było experience.reset
vizact.onkeydown(' ', test_marker)              # ZMIANA 11
vizact.onkeydown(viz.KEY_ESCAPE, request_exit)  # ZMIANA 11
viz.callback(viz.EXIT_EVENT, on_exit)           # ZMIANA 11
vizact.onkeydown('h', experience.toggle_text)
vizact.onkeydown(viz.KEY_HOME, rig.home)

def update():
    ttl_tick()                                   # ZMIANA 11: impulsy TTL (tylko tryb TTL)
    if closing:                                  # ZMIANA 11: po ESC czekamy na impulsy
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    # Ograniczenie dt zapobiega skokom po zatrzymaniu debuggera/okna.
    dt = min(max(viz.getFrameElapsed(),0.0),.1)
    rig.update(dt)
    buttons.update()
    experience.update(dt)
    for cover in covers:                         # ZMIANA 5: animacja zasłon
        cover.update(dt)
    guide.update(dt)                             # ZMIANA 6: ruch strzałki


vizact.onupdate(0,update)
print('Leśna galeria | zajęcia 3 | ' + rig.mode)
print('ENTER start | WASD chodzenie | P pauza | R od nowa | SPACJA marker testowy | H napisy | ESC wyjście')
