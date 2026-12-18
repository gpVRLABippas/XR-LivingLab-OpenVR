# -*- coding: utf-8 -*-
"""THE ART OF LETTING GO - lesny ogrod zen z rzeka w VR (WorldViz Vizard 8.3.1).

Sterowanie / Controls
  1  lub  TRIGGER (prawy kontroler)  - zmiana KOLORU rzezby glownej
  2  lub  A       (prawy kontroler)  - zmiana KSZTALTU rzezby glownej
  ENTER lub B (kontroler)            - start / koniec prowadzonej sesji (5 min)
  E - koniec sesji | R - reset | HOME - widok | SPACE - marker testowy | ESC - wyjscie
  Desktop: strzalki obracaja widok.

Szablon uruchomienia, kontrolery OpenXR i stopka markerow BIOPAC pochodza z
XR Living Lab; scena i interakcje sa nowe. Brak zewnetrznych zasobow.
"""
import viz
import vizact
import vizinput

def start_display():
    choice = vizinput.choose('Display mode / Tryb wyswietlania',
                             ['Desktop / Monitor', 'VR / Gogle (OpenXR)'])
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
    viz.MainView.setPosition([0,1.55,0])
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

import vizshape
import time
import math
import random

# Configuration / Konfiguracja
MARKER_MODE = 'OFF'     # 'OFF', 'TTL', 'NDT'
TTL_PORT = None         # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2 # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05  # Zero interval / Przerwa w stanie 0
SESSION_SECONDS = 300

# Ustawienia doswiadczenia (mozna zmieniac)
COLOR_FADE_SECONDS = 1.6    # plynna zmiana koloru
MORPH_SECONDS = 3.0         # plynna zmiana ksztaltu
SCULPTURE_SPIN = 3.0        # stopnie/s, bardzo wolny obrot rzezby (0 = brak)
CAPTION_SCALE = 0.06        # reserved for compatibility

display = start_display()
mode = display[0]
# Desktop: arrows rotate view. VR: physical head tracking, no artificial motion.
# Desktop: strzalki obracaja widok. VR: sledzenie glowy, bez sztucznego ruchu.
yaw = pitch = 0.0

def look():
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    dt = min(viz.getFrameElapsed(), .1)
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

# ===================== THE ART OF LETTING GO: FOREST RIVER =====================
# Procedural Japanese woodland, no external assets required.
# All landscape geometry is static to keep VR frame times predictable.
CX, CZ = 0.0, 4.5
GARDEN_R = 3.9
DAIS_R, DAIS_H = 2.15, 0.22
rng = random.Random(2026)
viz.clearcolor([0.59, 0.72, 0.77])
try:
    viz.MainView.getHeadLight().disable()
except Exception:
    pass
try:
    viz.fog(0.006)
    viz.fogcolor([0.59, 0.72, 0.77])
except Exception:
    pass

def box(size, pos, color):
    n = vizshape.addBox(size=size)
    n.setPosition(pos)
    n.color(color)
    return n

def oval(size, pos, color, slices=12):
    n = vizshape.addSphere(radius=0.5, slices=slices, stacks=8)
    n.setScale(size)
    n.setPosition(pos)
    n.color(color)
    return n

def cylinder(radius, height, pos, color, slices=9):
    n = vizshape.addCylinder(radius=radius, height=height, slices=slices)
    n.setPosition(pos)
    n.color(color)
    return n

def disc(radius, height, pos, color):
    return cylinder(radius, height, pos, color, 48)

def light(pos, color, intensity):
    try:
        n = viz.addLight()
        n.enable()
        n.position(pos[0], pos[1], pos[2], 1)
        n.color(color)
        n.intensity(intensity)
        return n
    except Exception:
        return None

# Golden-hour directional sunlight and gentle skylight.
try:
    sun = viz.addLight()
    sun.enable()
    sun.position(-0.45, 0.88, -0.28, 0)
    sun.color([1.0, 0.87, 0.69])
    sun.ambient([0.32, 0.38, 0.38])
except Exception:
    pass
light([-8, 10, 1], [1.0, 0.82, 0.58], 0.48)
light([8, 8, 11], [0.63, 0.79, 0.77], 0.23)

# Ground, hills and river: the stream follows the right edge of the clearing.
box([105, 0.42, 115], [0, -0.28, 8], [0.25, 0.37, 0.23])
for x,z,sx,sz,h in [(-25,22,32,22,4), (27,30,29,24,5),
                     (-22,-17,27,20,3), (28,-17,26,22,3)]:
    oval([sx,h,sz], [x,-0.1,z], [0.26,0.38,0.27], 16)

# River is assembled from overlapping smooth water segments, with natural bends.
# Center line stays away from the visitor and the sculpture.
def river_x(z):
    return 11.4 + 1.7*math.sin(z*0.115 + 0.7)
for i in range(69):
    z = -29.0 + i*1.10
    x = river_x(z)
    width = 5.8 + 0.65*math.sin(z*0.19)
    oval([width+1.25,0.16,2.1], [x,-0.035,z], [0.33,0.34,0.29], 16)
    oval([width,0.045,2.05], [x,0.035,z],
         [0.19+0.015*(i%3),0.43+0.014*(i%4),0.49+0.012*(i%3)], 16)
    if i%3 == 0:
        oval([width*0.58,0.012,0.09], [x-0.35,0.064,z+0.2],
             [0.47,0.65,0.65], 10)

# Dry clearing and raked gravel platform.
disc(GARDEN_R+0.45,0.10,[CX,0.045,CZ],[0.34,0.38,0.31])
disc(GARDEN_R,0.09,[CX,0.105,CZ],[0.76,0.73,0.64])
for radius in [2.55,2.85,3.15,3.45,3.73]:
    for i in range(52):
        angle = 2*math.pi*i/52
        x = CX+radius*math.cos(angle)
        z = CZ+radius*math.sin(angle)
        oval([0.12,0.015,0.045],[x,0.161,z],[0.63,0.61,0.54],8)
for i in range(40):
    a = i*2*math.pi/40
    x = CX+(GARDEN_R+0.2)*math.cos(a)
    z = CZ+(GARDEN_R+0.2)*math.sin(a)
    oval([rng.uniform(.24,.42),.17,rng.uniform(.24,.43)],
         [x,.12,z],[.40,.43,.39])
disc(DAIS_R+0.19,0.14,[CX,0.22,CZ],[0.34,0.38,0.34])
disc(DAIS_R,DAIS_H,[CX,0.33,CZ],[0.54,0.56,0.51])
disc(DAIS_R-0.10,0.04,[CX,0.46,CZ],[0.68,0.68,0.62])

# Path through the clearing, with slightly irregular stepping stones.
for i in range(12):
    z = -3.0+i*0.55
    x = 0.16*math.sin(i*1.9)
    stone = oval([rng.uniform(.67,.86),.14,rng.uniform(.43,.54)],
                 [x,.095,z],[.53,.55,.51],12)
    stone.setEuler([rng.uniform(-10,10),rng.uniform(-20,20),0])

# Rocks, moss and undergrowth along the water and around the woodland.
for i in range(100):
    z = rng.uniform(-25,39)
    x = river_x(z) + rng.choice([-1,1])*rng.uniform(3.1,5.4)
    s = rng.uniform(.25,1.05)
    oval([s*1.6,s*.68,s*1.1],[x,s*.25,z],
         rng.choice([[.38,.42,.40],[.45,.46,.42],[.34,.40,.36]]))
for i in range(190):
    x = rng.uniform(-35,35)
    z = rng.uniform(-31,43)
    if x*x+(z-CZ)**2 < 37 or abs(x-river_x(z))<4.3:
        continue
    s = rng.uniform(.35,1.1)
    oval([s*.65,s*.22,s*.60],[x,.10,z],
         rng.choice([[.24,.39,.23],[.29,.44,.26],[.32,.43,.25]]),8)
    for j in range(3):
        blade = oval([.08*s,.58*s,.09*s],
                     [x+(j-1)*.15*s,.35*s,z], [.30,.48,.26],8)
        blade.setEuler([0,j*32,(j-1)*15])

# Bamboo groves: segmented stalks, branching leaves, several heights.
def bamboo(x,z,scale):
    h = rng.uniform(4.2,7.3)*scale
    green = rng.choice([[.29,.48,.25],[.35,.53,.29],[.42,.56,.30]])
    cylinder(.065*scale,h,[x,h/2,z],green,8)
    for j in range(1,8):
        yy = h*j/8.0
        cylinder(.074*scale,.055*scale,[x,yy,z],[.52,.59,.35],8)
    for j in range(4):
        yy = h*(.56+.11*j)
        angle = rng.uniform(0,2*math.pi)
        for k in range(3):
            dx = math.cos(angle+k*1.8)
            dz = math.sin(angle+k*1.8)
            leaf = oval([.18*scale,.055*scale,.85*scale],
                        [x+dx*.42*scale,yy+(.12*k)*scale,z+dz*.42*scale],
                        rng.choice([[.22,.40,.22],[.28,.47,.24],[.36,.53,.28]]),8)
            leaf.setEuler([math.degrees(angle+k*1.8),rng.uniform(-18,18),rng.uniform(-20,20)])

for i in range(125):
    x = rng.uniform(-31,31)
    z = rng.uniform(-24,39)
    if x*x+(z-CZ)**2<75 or abs(x-river_x(z))<5.0:
        continue
    # Dense bamboo forest to the left and in the distant background.
    if x > -10 and z < 18 and rng.random() < .65:
        continue
    bamboo(x,z,rng.uniform(.78,1.30))

# Broadleaf trees and pine-like trees form layered canopies.
def tree(x,z,scale,kind):
    h = rng.uniform(3.4,5.0)*scale
    cylinder(.20*scale,h,[x,h/2,z],[.31,.23,.16],10)
    if kind == 0:
        # Rounded, layered deciduous crown.
        for k in range(7):
            a = k*2*math.pi/7
            dx = .95*math.cos(a)*scale
            dz = .95*math.sin(a)*scale
            oval([2.0*scale,1.15*scale,1.85*scale],
                 [x+dx,h+(.35 if k%2 else .05)*scale,z+dz],
                 rng.choice([[.25,.42,.25],[.32,.49,.29],[.39,.52,.31]]),12)
    else:
        for k in range(4):
            yy = h*(.68+.18*k)
            oval([(2.4-.36*k)*scale,.65*scale,(2.4-.36*k)*scale],
                 [x,yy,z],[.20+.025*k,.37+.02*k,.25],12)
for i in range(85):
    x = rng.uniform(-39,39)
    z = rng.uniform(-32,46)
    if x*x+(z-CZ)**2<110 or abs(x-river_x(z))<5.2:
        continue
    tree(x,z,rng.uniform(.75,1.4),i%3!=0)

# Foreground composition: two distinctive trees and a few river boulders.
for x,z,scale,kind in [(-7,8,1.25,0),(-8,-4,1.1,1),
                       (6,-5,1.05,0),(5,14,1.1,1),(-5,16,1.3,0)]:
    tree(x,z,scale,kind)
for x,z,s in [(7,1,.8),(7,7,.95),(8,12,1.15),(-4,11,.65)]:
    oval([1.4*s,.7*s,1.2*s],[x,.28*s,z],[.44,.46,.42],12)

# Warm stone lanterns illuminate the entrance and the sculpture.
for x,z in [(-2.8,-.7),(2.8,-.7),(-4.7,6.4),(4.6,7.8)]:
    cylinder(.18,.55,[x,.32,z],[.40,.41,.37])
    box([.55,.46,.55],[x,.80,z],[.76,.65,.44])
    cylinder(.40,.10,[x,1.09,z],[.34,.35,.32])
    light([x,.89,z],[1.0,.72,.43],.09)

# Typography is rendered as a screen overlay below, never across the sculpture.

# ===================== RZEZBA: CIAGLE WSTEGI 3D =====================
# Jedna szczelna, dwustronna siatka trojkatow na kazda wstege.
# Brak cylindrow, brak widocznych polaczen miedzy segmentami.
RIBBON_COUNT = 3
RIBBON_STEPS = 76             # wiecej = gladniejsze brzegi
RIBBON_WIDTH = 0.31           # szerokosc materialu w metrach
RIBBON_THICKNESS = 0.026     # cienka, lecz przestrzenna blacha
MESH_UPDATE_FPS = 30         # ogranicza przebudowy podczas morphingu

PALETTE = [
    ('patynowany braz', [0.48, 0.38, 0.28]),
    ('szałwiowa ceramika', [0.43, 0.55, 0.46]),
    ('terakota', [0.66, 0.39, 0.30]),
    ('przygaszona lawenda', [0.48, 0.43, 0.57]),
    ('mglisty blekit', [0.38, 0.51, 0.58]),
    ('piaskowy kamien', [0.68, 0.59, 0.45]),
]

def ribbon_point(kind, strand, t):
    phase = strand * (2.0 * math.pi / RIBBON_COUNT)
    if kind == 0:  # splatane, pionowe wstegi
        a = 2.0 * math.pi * t + phase
        return (0.82 * math.cos(a) + 0.18 * math.sin(3*a + phase),
                0.28 + 2.55*t,
                0.72 * math.sin(a))
    if kind == 1:  # otwarta, unoszaca sie spirala
        a = 2.6 * math.pi * t + phase
        r = 0.22 + 0.82*t
        return (r * math.cos(a), 0.25 + 2.55*t,
                r * math.sin(a))
    if kind == 2:  # szeroka fala przechodzaca przez os rzezby
        x = -1.35 + 2.7*t
        return (x,
                1.35 + 0.78*math.sin(2.0*math.pi*t + phase),
                0.72*math.sin(2.0*math.pi*t + phase + 1.1))
    if kind == 3:  # trzy asymetryczne luki / petle
        a = 2.0*math.pi*t + phase
        return (0.95*math.sin(a),
                1.42 + 1.10*math.cos(a) + 0.24*math.sin(2*a),
                0.48*math.sin(2*a + phase))
    # forma rozchylajaca sie ku gorze, jak rozkwitajacy plynny gest
    a = 1.8*math.pi*t + phase
    r = 0.18 + 1.02*t
    return (r*math.cos(a), 0.25 + 2.65*t,
            r*math.sin(a))



SHAPES = [
    ('Otwarta spirala', 1), ('Splątana forma', 0),
    ('Płynąca fala', 2), ('Asymetryczne łuki', 3), ('Rozkwit', 4),
]
main_root = viz.addGroup()
main_root.setPosition([CX, DAIS_H, CZ])
parts = [None] * RIBBON_COUNT
shape_index = 0
morph_time = None
morph_from = 0
morph_to = 0
morph_progress = 1.0
color_index = 0
current_color = list(PALETTE[0][1])
color_from = list(current_color)
color_to = list(current_color)
color_time = None
spin_angle = 0.0
mesh_clock = 0.0


def vsub(a,b):
    return [a[i]-b[i] for i in range(3)]

def vcross(a,b):
    return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]

def vunit(a):
    n = max(1e-8,math.sqrt(sum(v*v for v in a)))
    return [v/n for v in a]

def lerp(a,b,t):
    return [a[i]*(1-t)+b[i]*t for i in range(3)]

def ribbon_path(kind,strand,t):
    return list(ribbon_point(kind,strand,t))

def blended_path(strand,t):
    if morph_time is None:
        return ribbon_path(SHAPES[shape_index][1],strand,t)
    return lerp(ribbon_path(SHAPES[morph_from][1],strand,t),
                ribbon_path(SHAPES[morph_to][1],strand,t),morph_progress)

def triangle(a,b,c,na=None,nb=None,nc=None):
    face = vunit(vcross(vsub(b,a),vsub(c,a)))
    for vertex, normal in ((a,na),(b,nb),(c,nc)):
        viz.normal(*(normal if normal is not None else face))
        viz.vertex(*vertex)

def quad(a,b,c,d,na=None,nb=None,nc=None,nd=None):
    triangle(a,b,c,na,nb,nc)
    triangle(a,c,d,na,nc,nd)

def build_solid_ribbon(strand):
    # Rotation-minimizing frame (parallel transport).
    # The former rotating guide could become parallel to the tangent, causing
    # abrupt 180-degree flips and twisted triangles.
    sections = []
    previous_across = None
    previous_tangent = None
    for i in range(RIBBON_STEPS+1):
        t = i/float(RIBBON_STEPS)
        p = blended_path(strand,t)
        p0 = blended_path(strand,max(0.0,t-0.001))
        p1 = blended_path(strand,min(1.0,t+0.001))
        tangent = vunit(vsub(p1,p0))
        if previous_across is None:
            guide = [0.0,1.0,0.0]
            if abs(sum(tangent[j]*guide[j] for j in range(3))) > 0.92:
                guide = [1.0,0.0,0.0]
            across = vunit(vcross(tangent,guide))
        else:
            # Project the last frame onto the new normal plane; no sign flips.
            dot = sum(previous_across[j]*tangent[j] for j in range(3))
            projected = [previous_across[j]-dot*tangent[j] for j in range(3)]
            if sum(v*v for v in projected) < 1e-7:
                guide = [0.0,1.0,0.0] if abs(tangent[1]) < .92 else [1.0,0.0,0.0]
                projected = vcross(tangent,guide)
            across = vunit(projected)
            if sum(across[j]*previous_across[j] for j in range(3)) < 0:
                across = [-v for v in across]
        normal = vunit(vcross(tangent,across))
        previous_across = across
        previous_tangent = tangent
        taper = 0.62+0.38*math.sin(math.pi*t)**0.65
        halfw = 0.5*RIBBON_WIDTH*taper
        halfd = 0.5*RIBBON_THICKNESS
        def corner(w,d):
            return [p[j]+across[j]*w+normal[j]*d for j in range(3)]
        sections.append((corner(-halfw,halfd),corner(halfw,halfd),
                         corner(-halfw,-halfd),corner(halfw,-halfd),normal))
    viz.startLayer(viz.TRIANGLES)
    for i in range(RIBBON_STEPS):
        a,b,c,d,n = sections[i]
        e,f,g,h,m = sections[i+1]
        quad(a,e,f,b,n,m,m,n)   # smoothly illuminated front
        nn = [-v for v in n]
        mm = [-v for v in m]
        quad(d,h,g,c,nn,mm,mm,nn)   # smoothly illuminated reverse
        quad(b,f,h,d)   # right edge
        quad(c,g,e,a)   # left edge
    a,b,c,d,n = sections[0]
    quad(c,a,b,d)
    a,b,c,d,n = sections[-1]
    quad(a,c,d,b)
    node = viz.endLayer()
    node.setParent(main_root)
    # Enable Vizard fixed-function lighting: normals determine light and shade.
    node.enable(viz.LIGHTING)
    try:
        node.specular([0.55, 0.52, 0.44])
        node.shininess(38)
    except Exception:
        pass  # Older Vizard builds may not expose material setters.
    return node

def tint(base,i):
    factor = 1.0+0.035*(i-1)
    return [min(1.0,c*factor) for c in base]

def apply_color(base):
    for i,part in enumerate(parts):
        if part is not None:
            part.color(tint(base,i))

def rebuild_ribbons():
    for i in range(RIBBON_COUNT):
        if parts[i] is not None:
            parts[i].remove()
        parts[i] = build_solid_ribbon(i)
    apply_color(current_color)

rebuild_ribbons()

def change_color():
    global color_index,color_from,color_to,color_time
    if closing:
        return
    color_index = (color_index+1)%len(PALETTE)
    color_from = list(current_color)
    color_to = list(PALETTE[color_index][1])
    color_time = 0.0
    marker(10,'COLOR')
    print('Kolor / Color:',PALETTE[color_index][0])

def change_shape():
    global shape_index,morph_time,morph_from,morph_to,morph_progress
    if closing:
        return
    # If a morph is already running, finish it before beginning the next one.
    # This avoids jumps caused by changing the source path mid-animation.
    if morph_time is not None:
        morph_time = None
        morph_progress = 1.0
    morph_from = shape_index
    shape_index = (shape_index+1)%len(SHAPES)
    morph_to = shape_index
    morph_progress = 0.0
    morph_time = 0.0
    marker(11,'SHAPE')
    print('Ksztalt / Shape:',SHAPES[shape_index][0])

def color_update(dt):
    global color_time,current_color
    if color_time is None:
        return
    color_time += dt
    k = min(color_time/COLOR_FADE_SECONDS,1.0)
    e = k*k*(3-2*k)
    current_color = lerp(color_from,color_to,e)
    apply_color(current_color)
    if k>=1:
        color_time = None

def morph_update(dt):
    global morph_time,morph_progress,mesh_clock
    if morph_time is None:
        return
    morph_time += dt
    mesh_clock += dt
    k = min(morph_time/MORPH_SECONDS,1.0)
    morph_progress = k*k*(3-2*k)
    if mesh_clock >= 1.0/MESH_UPDATE_FPS or k>=1:
        mesh_clock = 0.0
        rebuild_ribbons()
    if k>=1:
        morph_time = None

def reset_sculpture():
    global shape_index,morph_time,morph_progress,color_index,current_color,color_time
    shape_index = 0
    morph_time = None
    morph_progress = 1.0
    color_index = 0
    color_time = None
    current_color = list(PALETTE[0][1])
    rebuild_ribbons()

def sculpture_update(dt):
    global spin_angle
    spin_angle = (spin_angle+SCULPTURE_SPIN*dt)%360.0
    main_root.setEuler([spin_angle,0,0])
    color_update(dt)
    morph_update(dt)

# ===================== NAPISY I PROWADZONA SESJA =====================
IDLE_TEXT = 'Witaj w ogrodzie.\nZatrzymaj się na chwilę i weź spokojny oddech.'
END_TEXT = 'Dziękujemy za wspólną chwilę.\nSesja dobiegła końca. Powoli wróć do otoczenia.'

# Krótkie, dwuwierszowe komunikaty bez zbędnych instrukcji w trakcie medytacji.
PROMPTS = [
    (0, 'Stań wygodnie i rozluźnij ramiona.\nPoczuj spokojny rytm oddechu.'),
    (20, 'Spójrz na rzeźbę.\nDostrzeż światło, cień i płynące linie.'),
    (50, 'Zmień kolor: 1 lub trigger.\nObserwuj zmianę bez oceniania.'),
    (90, 'Gdy pojawi się myśl, po prostu ją zauważ.\nNie musisz za nią podążać.'),
    (120, 'Pozwól myśli odpłynąć.\nŁagodnie wróć uwagą do rzeźby.'),
    (150, 'Zmień formę: 2 lub przycisk A.\nZobacz, jak wstęgi odnajdują nowy kształt.'),
    (190, 'Nie wszystko trzeba zatrzymywać.\nMyśli, podobnie jak kształty, przemijają.'),
    (230, 'Powróć do oddechu.\nPoczuj przestrzeń wokół siebie.'),
    (270, 'Zbliżamy się do końca.\nZauważ, jak czujesz się w tej chwili.'),
]
last_prompt = -1

# Screen-space UI stays legible irrespective of camera position or garden light.
# Bottom panel uses normalized screen coordinates; no text intersects the statue.
# High-contrast panels with a subtle warm border.
def ui_panel(y, height, alpha):
    border = viz.addTexQuad(parent=viz.SCREEN, size=[0.89,height+0.012])
    border.setPosition([0.5,y,0])
    border.color([0.67,0.73,0.59])
    border.alpha(0.95)
    border.disable(viz.LIGHTING)
    panel = viz.addTexQuad(parent=viz.SCREEN, size=[0.88,height])
    panel.setPosition([0.5,y,0])
    panel.color([0.025,0.060,0.059])
    panel.alpha(alpha)
    panel.disable(viz.LIGHTING)
    return (border, panel)

caption_panel = ui_panel(0.132, 0.245, 0.96)
header_panel = ui_panel(0.922, 0.142, 0.94)

# A restrained drop shadow replaces the heavy eight-direction outline.
# One soft-looking offset layer improves legibility without thickening letters.
class OutlinedLabel:
    def __init__(self, text, x, y, size, color, offset=0.00065):
        self.shadow = viz.addText(text, parent=viz.SCREEN,
                                  pos=[x+offset,y-offset,0], fontSize=size,
                                  align=viz.ALIGN_CENTER_CENTER)
        self.shadow.color([0.0,0.018,0.018])
        self.shadow.alpha(0.23)
        self.shadow.disable(viz.LIGHTING)
        self.front = viz.addText(text, parent=viz.SCREEN,
                                 pos=[x,y,0], fontSize=size,
                                 align=viz.ALIGN_CENTER_CENTER)
        self.front.color(color)
        self.front.disable(viz.LIGHTING)

    def message(self, text):
        self.shadow.message(text)
        self.front.message(text)

    def set_y(self, y):
        # Preserve the subtle shadow offset when moving the prompt.
        x = 0.5
        self.front.setPosition([x,y,0])
        self.shadow.setPosition([x+0.00075,y-0.00075,0])

    def visible(self, enabled):
        flag = viz.ON if enabled else viz.OFF
        self.shadow.visible(flag)
        self.front.visible(flag)

header = OutlinedLabel('THE ART OF LETTING GO', 0.5, 0.949, 32, [1.0,0.94,0.80])
header_sub = OutlinedLabel('OGRÓD UWAŻNOŚCI', 0.5, 0.887, 19, [0.89,0.98,0.91])
caption = OutlinedLabel(IDLE_TEXT, 0.5, 0.165, 27, [0.56,0.34,0.23], 0.00075)
controls = OutlinedLabel('ENTER / B  ·  SESJA     |     1 / TRIGGER  ·  KOLOR     |     2 / A  ·  FORMA',
                         0.5, 0.054, 17, [0.92,0.98,0.92])

def set_caption(text):
    caption.message(text)

def set_session_ui(active):
    # During meditation only the guided prompts remain on screen.
    header.visible(not active)
    header_sub.visible(not active)
    controls.visible(not active)
    for item in header_panel:
        item.visible(viz.OFF if active else viz.ON)
    # Keep the prompt panel to preserve contrast over the changing landscape.
    for item in caption_panel:
        item.visible(viz.ON)
    caption.visible(True)
    # During the session, place prompts closer to the lower edge.
    caption.set_y(0.095 if active else 0.165)
    panel_y = 0.086 if active else 0.132
    for item in caption_panel:
        item.setPosition([0.5,panel_y,0])

def session_tick():
    global last_prompt
    if started is None:
        return
    elapsed = time.monotonic() - started
    idx = 0
    for i, (t, text) in enumerate(PROMPTS):
        if elapsed >= t:
            idx = i
    if idx != last_prompt:
        last_prompt = idx
        set_caption(PROMPTS[idx][1])

def on_session_start():
    global last_prompt
    last_prompt = -1
    set_session_ui(True)
    session_tick()

def on_session_end(completed):
    global last_prompt
    last_prompt = -1
    set_caption(END_TEXT if completed else IDLE_TEXT)
    set_session_ui(False)

print("--------------------------------")
print("THE ART OF LETTING GO")
print("--------------------------------")
print("1 / trigger - zmien KOLOR rzezby")
print("2 / A       - zmien KSZTALT rzezby")
print("ENTER / B   - start / koniec sesji")
print("E - koniec | R - reset | HOME - widok | ESC - wyjscie")
print("--------------------------------")

# ----- BIOPAC FOOTER / STOPKA BIOPAC -----
# NDT: WorldViz biopacndt. TTL: physical parallel port via vizparallel.
# NDT: zdarzenia sieciowe. TTL: fizyczny port LPT przez vizparallel.
from collections import deque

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

# Kody markerow: 1 START, 2 END, 3 TEST, 4 ABORT, 5 RESET, 10 COLOR, 11 SHAPE
started = None

def start():
    global started
    if not closing and started is None:
        started = time.monotonic()
        marker(1,'START')
        on_session_start()

def end():
    global started
    if started is not None:
        started = None
        marker(2,'END')
        on_session_end(True)

def abort():
    global started
    if started is not None:
        started = None
        marker(4,'ABORT')
        on_session_end(False)

def toggle_session():
    # Przycisk B kontrolera: start, a przy trwajacej sesji - koniec.
    if started is None:
        start()
    else:
        end()

def reset():
    if closing:
        return
    abort()
    home()
    reset_sculpture()
    set_caption(IDLE_TEXT)
    set_session_ui(False)
    marker(5,'RESET')

def test_marker():
    if not closing:
        marker(3,'TEST')

def update():
    ttl_tick()
    if closing:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    look()
    sculpture_update(min(viz.getFrameElapsed(), .1))
    buttons.update()
    session_tick()
    if started is not None and time.monotonic() - started >= SESSION_SECONDS:
        end()

buttons = ControllerButtons(display, [
    ('CONTROLLER_TRIGGER_BUTTON', change_color),
    ('CONTROLLER_A_BUTTON', change_shape),
    ('CONTROLLER_B_BUTTON', toggle_session),
])
vizact.onkeydown('1',change_color)
vizact.onkeydown('2',change_shape)
vizact.onkeydown(viz.KEY_RETURN,start)
vizact.onkeydown(' ',test_marker)
vizact.onkeydown('e',end)
vizact.onkeydown('r',reset)
vizact.onkeydown(viz.KEY_HOME,home)
closing = False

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
    marker_shutdown()

vizact.onkeydown(viz.KEY_ESCAPE, request_exit)
viz.callback(viz.EXIT_EVENT,on_exit)
vizact.onupdate(0,update)
print('1/trigger: COLOR | 2/A: SHAPE | ENTER/B: START-END | E: END | R: RESET | HOME: view | ESC: exit')
