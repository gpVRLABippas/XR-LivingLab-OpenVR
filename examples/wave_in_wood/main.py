# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-only
"""Fala w drewnie / Wave in Wood. Procedural kinetic study for Vizard 8."""
import math
from pathlib import Path

import viz
import vizact
import vizshape

TAU = 2.0 * math.pi
PERIOD = 7.0
CAMERA_START = (7.0, 3.65, 1.56)
HERE = Path(__file__).resolve().parent
GALLERY_ANCHOR = (0.0, 0.0, 1.0)

OAK = (0.31, 0.17, 0.095)
END_GRAIN = (0.47, 0.27, 0.15)
BEECH = (0.82, 0.55, 0.32)
LIGHT_WOOD = (0.89, 0.67, 0.44)
METAL = (0.29, 0.33, 0.36)
BRASS = (0.67, 0.46, 0.20)
DARK = (0.15, 0.16, 0.16)

viz.setMultiSample(4)
viz.fov(51)
viz.go()
viz.mouse.setOverride(viz.ON)
viz.clearcolor(0.16, 0.19, 0.22)


def load_gallery():
    local_paths = (
        'VizardEnvironments/worldviz_builtin/gallery.osgb',
        '../../VizardEnvironments/worldviz_builtin/gallery.osgb',
        '../art_portal/VizardEnvironments/worldviz_builtin/gallery.osgb',
        'assets/gallery.osgb',
        'gallery.osgb',
    )
    candidates = [(str((HERE / rel).resolve()), rel) for rel in local_paths
                  if (HERE / rel).is_file()]
    # The stock demo resolves through Vizard's own resource search path.
    candidates.append(('gallery.osgb', 'gallery.osgb (zasoby Vizard)'))
    try:
        install = Path(viz.res.getVizardPath())
        for rel in ('resources/gallery.osgb', 'examples/gallery/gallery.osgb'):
            if (install / rel).is_file():
                candidates.append((str(install / rel), rel + ' (instalacja Vizard)'))
    except (AttributeError, TypeError, OSError):
        pass
    for model_path, label in candidates:
        try:
            model = viz.addChild(model_path)
            if model is not None and model != viz.NULL:
                if hasattr(model, 'valid') and not model.valid():
                    continue
                print('Galeria:', label)
                return model, label
        except Exception as error:
            print('Nie mozna wczytac galerii:', label, error)
    print('Brak gallery.osgb; uzywam sali zastepczej.')
    return None, 'sala zastepcza'


gallery, gallery_source = load_gallery()
origin = GALLERY_ANCHOR if gallery is not None else (0.0, 0.0, 0.0)
sculpture = viz.addGroup()
sculpture.setPosition(origin)


def box(size, pos, color, parent=sculpture):
    node = vizshape.addBox(size=size)
    node.setParent(parent)
    node.setPosition(pos)
    node.color(color)
    return node


def ball(pos, scale, color, parent=sculpture):
    node = vizshape.addSphere(radius=1, slices=18, stacks=12)
    node.setParent(parent)
    node.setPosition(pos)
    node.setScale(scale)
    node.color(color)
    return node


def shaft(radius, pos, length=1.0, color=METAL):
    node = vizshape.addCylinder(height=length, radius=radius,
                                axis=vizshape.AXIS_Z, slices=16)
    node.setParent(sculpture)
    node.setPosition(pos)
    node.color(color)
    return node


def between(node, start, end):
    length = math.dist(start, end)
    if length <= 1e-6:
        return
    node.setPosition(tuple((a + b) * 0.5 for a, b in zip(start, end)))
    node.lookAt(end)
    node.setScale(1.0, 1.0, length)


# Low plinth, oak frame and contrasting mechanical strip.
if gallery is None:
    box((10, .12, 12), (0, -.06, 1), (.49, .43, .37), parent=viz.WORLD)
    box((10, 3.6, .12), (0, 1.8, 5.2), (.77, .76, .71), parent=viz.WORLD)
    for side in (-1, 1):
        box((.12, 3.6, 12), (side * 5, 1.8, 1),
            (.72, .71, .66), parent=viz.WORLD)
box((2.72, 0.22, 0.88), (0, 0.11, 0.02), (0.21, 0.23, 0.24))
box((2.53, 0.12, 0.36), (0, 0.29, 0), OAK)
box((2.53, 0.11, 0.32), (0, 2.38, 0), OAK)
for side in (-1, 1):
    x = side * 1.21
    box((0.115, 2.07, 0.30), (x, 1.345, 0), OAK)
    box((0.021, 1.87, 0.012), (x, 1.35, -0.157), END_GRAIN)
    for y in (0.41, 2.27):
        shaft(0.018, (x, y, -0.162), 0.020, BRASS)
box((2.27, 0.09, 0.12), (0, 0.52, 0.08), DARK)

# A dense, smoothly shaded mesh with a few broad hand-cut ridges.
def unit(v):
    size = math.sqrt(sum(x * x for x in v))
    return tuple(x / size for x in v) if size > 1e-10 else (0, 1, 0)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b))


def profile(rows, t):
    # Catmull-Rom interpolation; profiles are hand-shaped control sections.
    p = max(0.0, min(1.0, t)) * (len(rows)-1)
    i = min(len(rows)-2, int(p))
    f = p-i
    values = (rows[max(0, i-1)], rows[i], rows[i+1], rows[min(i+2, len(rows)-1)])
    return tuple(0.5 * (2*b + (-a+c)*f + (2*a-5*b+4*c-d)*f*f
                        + (-a+3*b-3*c+d)*f*f*f) for a,b,c,d in zip(*values))


def bump(x, y, xc, yc, sx, sy):
    return math.exp(-((x-xc)/sx)**2 - ((y-yc)/sy)**2)


def carved(rows, axis='y', face=False, sections=26, sides=32, parent=sculpture,
           warm=0.0, bend=0.0):
    def sample(t, a):
        h, rx, ry, offset = profile(rows, t)
        c, d = math.cos(a), math.sin(a)
        # Long low-amplitude cuts stay legible in side light.
        cut = 1 + .014*math.cos(11*a + 1.9*t) + .008*math.cos(19*a - 1.4*t)
        x, y = max(.0001, rx)*c*cut, max(.0001, ry)*d*cut
        if axis == 'z':
            return (x + offset, y + bend * t*t, h)
        z = y + offset
        if face:
            front = max(0.0, -d) ** 2
            # Nose bridge/tip, brows, cheeks, recessed orbits and lips.
            lift = (.023*bump(x,h,0,.005,.023,.067)
                    + .039*bump(x,h,0,-.038,.021,.027)
                    + .011*bump(abs(x),h,.026,-.045,.013,.013)
                    + .016*bump(abs(x),h,.048,.045,.036,.016)
                    + .020*bump(abs(x),h,.061,-.018,.034,.032)
                    - .020*bump(abs(x),h,.048,.025,.025,.014)
                    + .013*bump(x,h,0,-.086,.039,.013)
                    - .006*bump(x,h,0,-.093,.040,.005)
                    + .013*bump(x,h,0,-.128,.045,.021))
            z -= front*lift
        return (x, h, z)

    rings = []
    eps = .001
    for i in range(sections+1):
        t = i/sections
        ring = []
        for j in range(sides):
            a = 2*math.pi*j/sides
            p = sample(t,a)
            long = minus(sample(min(1,t+eps),a), sample(max(0,t-eps),a))
            around = minus(sample(t,a+eps), sample(t,a-eps))
            n = unit(cross(long, around) if axis == 'y' else cross(around, long))
            streaks = (.018*math.sin(13*a + 10*t + 1.3*math.sin(5*t))
                       + .010*math.sin(29*a + 5*t))
            shade = (.024*math.cos(a-.8) + streaks + warm)
            if face and p[2] < -.025:
                shade -= .060*bump(abs(p[0]), p[1], .048, .025, .025, .007)
                shade -= .055*bump(p[0], p[1], 0, -.093, .041, .005)
            rgb = (.80+shade, .566+shade*.85, .335+shade*.66)
            ring.append((p,n,rgb))
        rings.append(ring)
    viz.startLayer(viz.TRIANGLES)
    for i in range(sections):
        for j in range(sides):
            k = (j+1) % sides
            a,b,c,d = rings[i][j],rings[i][k],rings[i+1][j],rings[i+1][k]
            order = (a,b,c,b,d,c) if axis == 'z' else (a,c,b,b,c,d)
            for p,n,rgb in order:
                viz.normal(*n)
                viz.vertexColor(*rgb)
                viz.vertex(*p)
    return viz.endLayer(parent=parent)


# One continuous sternum/clavicle/neck silhouette instead of stacked balls.
box((.065,.97,.07), (0,1.05,.14), DARK)
carved([
    (1.19,.001,.012,.08), (1.24,.073,.061,.05),
    (1.32,.100,.078,.045), (1.45,.135,.098,.035),
    (1.54,.180,.106,.022), (1.63,.196,.099,.011),
    (1.69,.146,.082,.009), (1.73,.074,.064,.009),
    (1.80,.061,.060,.005), (1.89,.054,.053,.001),
], sections=30, sides=36)

head = viz.addGroup(parent=sculpture)
head.setPosition((0,1.994,-.021))
carved([
    (-.155,.011,.033,-.006), (-.132,.055,.070,-.005),
    (-.095,.083,.086,.005), (-.044,.101,.092,.008),
    (.008,.113,.098,.013), (.065,.110,.097,.016),
    (.115,.089,.083,.019), (.153,.054,.060,.021),
    (.164,.001,.003,.021),
], face=True, sections=52, sides=64, parent=head, warm=.035)
for side in (-1, 1):
    ear = ball((side*.107,-.011,.020),(.020,.039,.021), BEECH, head)
    ear.setEuler((0,0,-side*11))
    ball((side*.114,-.008,.006),(.008,.022,.006), END_GRAIN, head)


def build_link(index, side):
    link = viz.addGroup(parent=sculpture)
    profiles = (
        [(0,.031,.028,0),(.18,.059,.054,.006),(.44,.063,.050,.007),
         (.70,.049,.043,.004),(.92,.032,.029,0),(1,.028,.027,0)],
        [(0,.035,.030,0),(.20,.049,.038,.002),(.46,.045,.034,.001),
         (.72,.034,.028,-.002),(1,.025,.023,0)],
        [(0,.030,.024,0),(.25,.029,.023,.001),(.54,.026,.021,.002),
         (.85,.022,.019,.001),(1,.023,.019,0)],
        [(0,.022,.019,0),(.20,.031,.019,.003),(.48,.039,.021,.003),
         (.66,.033,.016,0),(.72,.023,.012,0)],
    )
    carved(profiles[index], axis='z', sections=21, sides=24,
           parent=link, warm=.015 if index in (0,3) else 0)
    if index == 3:
        # Distinct curled fingers, a thumb kicked out at the base.
        for x, reach, width in ((-.025,.94,.009),(-.009,1.04,.010),
                                (.009,1.01,.010),(.026,.89,.008)):
            x *= side
            carved([(.52,width,.012,x),(.68,width,.011,x*1.08),
                    (reach-.10,width*.77,.008,x*1.10),
                    (reach,.0008,.001,x*1.11)],
                   axis='z', sections=14, sides=14, parent=link, bend=-.018)
        carved([(.23,.015,.013,.018*side),(.38,.014,.013,.036*side),
                (.57,.009,.009,.047*side),(.63,.001,.001,.048*side)],
               axis='z', sections=14, sides=16, parent=link, bend=-.015)
    return link


# Four links per side with the original phase delays and drive.
LENGTHS = (0.265, 0.255, 0.19, 0.132)
arm_sets = []
for side in (-1, 1):
    links, joints, rods, cam_arms, cam_tips = [], [], [], [], []
    for i, width in enumerate((0.092, 0.078, 0.058, 0.047)):
        links.append(build_link(i, side))
        if i < 3:
            joints.append(ball((0, 0, 0), (width*.38,width*.34,width*.31), END_GRAIN))
    for _ in range(2):
        rods.append(shaft(0.009, (0, 0, 0)))
        cam_arms.append(shaft(0.014, (0, 0, 0), color=BRASS))
        cam_tips.append(ball((0, 0, 0), (0.026,) * 3, BRASS))
    arm_sets.append((side, links, joints, rods, cam_arms, cam_tips))
between(shaft(0.024, (0, 0, 0)), (-1.02, .66, .075), (1.02, .66, .075))

# The exposed belt has a path of two straights and two semicircles.
PULLEY_X = 0.82
PULLEY_Y = 0.445
PULLEY_R = 0.075
SPAN = 2 * PULLEY_X
BELT_LENGTH = 2 * SPAN + TAU * PULLEY_R
pulley_spokes = []
for side in (-1, 1):
    x = side * PULLEY_X
    shaft(PULLEY_R * 0.84, (x, PULLEY_Y, -0.17), 0.042)
    shaft(0.024, (x, PULLEY_Y, -0.215), 0.045, BRASS)
    pulley_spokes.append((x, box((0.116, 0.013, 0.013),
                               (x, PULLEY_Y, -0.197), BRASS)))
belt = [box((0.030, 0.012, 0.018), (0, 0, 0), METAL) for _ in range(92)]
box((0.17, 0.17, 0.21), (1.04, 0.44, 0.02), DARK)


def belt_point(distance):
    s = distance % BELT_LENGTH
    arc = math.pi * PULLEY_R
    if s < SPAN:
        return -PULLEY_X + s, PULLEY_Y + PULLEY_R, 0.0
    s -= SPAN
    if s < arc:
        a = math.pi / 2 - s / PULLEY_R
        return PULLEY_X + PULLEY_R * math.cos(a), PULLEY_Y + PULLEY_R * math.sin(a), a - math.pi / 2
    s -= arc
    if s < SPAN:
        return PULLEY_X - s, PULLEY_Y - PULLEY_R, math.pi
    a = -math.pi / 2 - (s - SPAN) / PULLEY_R
    return -PULLEY_X + PULLEY_R * math.cos(a), PULLEY_Y + PULLEY_R * math.sin(a), a - math.pi / 2


def arm_points(side, phase):
    points = [(side * 0.155, 1.64, -0.025)]
    for i, length in enumerate(LENGTHS):
        # The delay along the links makes the tips follow the shoulders.
        delayed = phase - i * .72 + side * .56
        angle = math.radians(-9 + i * 4 + (15 + 5 * i) * math.sin(delayed))
        x, y, z = points[-1]
        points.append((x + side * length * math.cos(angle), y + length * math.sin(angle), z))
    return points


def pose(phase):
    head.setEuler((4 * math.sin(phase - .3), 0, 3 * math.sin(phase)))
    for side, links, joints, rods, cams, tips in arm_sets:
        points = arm_points(side, phase)
        for i, link in enumerate(links):
            link.setPosition(points[i])
            link.lookAt(points[i+1])
            link.setScale(1.0, 1.0, LENGTHS[i])
        for i, joint in enumerate(joints):
            joint.setPosition(points[i+1])
        for i, joint_index in enumerate((2, 4)):
            pin = (side * (0.57 + .30 * i), .66, .075)
            a = phase + side * .56 - i * 1.44
            tip = (pin[0], pin[1] + .058 * math.sin(a), pin[2] + .058 * math.cos(a))
            upper = points[joint_index]
            between(cams[i], pin, tip)
            between(rods[i], tip, upper)
            tips[i].setPosition(tip)
    offset = phase / TAU * BELT_LENGTH
    for i, piece in enumerate(belt):
        x, y, a = belt_point(i / len(belt) * BELT_LENGTH + offset)
        piece.setPosition((x, y, -0.216))
        piece.setEuler((0, 0, math.degrees(a)))
    for _, spoke in pulley_spokes:
        spoke.setEuler((0, 0, -math.degrees(8 * phase)))


state = dict(t=0.0, yaw=CAMERA_START[0], radius=CAMERA_START[1],
             height=CAMERA_START[2], focus=1.30, paused=False, speed=1.0)
hud = viz.addText('Fala w drewnie | SPACJA: pauza | strzalki: widok | F: detal | R: reset',
                  parent=viz.SCREEN)
hud.setPosition(.025, .94)
hud.fontSize(18)


def view():
    angle = math.radians(state['yaw'])
    radius = state['radius']
    viz.MainView.setPosition((origin[0] + radius * math.sin(angle),
                              origin[1] + state['height'],
                              origin[2] - radius * math.cos(angle)))
    viz.MainView.lookAt((origin[0], origin[1]+state['focus'], origin[2]))


def status():
    label = 'PAUZA' if state['paused'] else 'RUCH'
    hud.message('Fala w drewnie | %s %.2fx | SPACJA: pauza | 1/2/3: tempo | strzalki: widok | R: reset'
                % (label, state['speed']))


def pause():
    state['paused'] = not state['paused']
    status()


def speed(value):
    state['speed'] = value
    status()


def reset_camera():
    state['yaw'], state['radius'], state['height'] = CAMERA_START
    state['focus'] = 1.30
    view()


def close_up():
    if state['focus'] > 1.5:
        reset_camera()
    else:
        state.update(radius=1.47, height=2.02, focus=1.94)
        view()


def reset():
    state.update(t=0.0, paused=False, speed=1.0)
    reset_camera()
    pose(0)
    status()


def update():
    dt = min(max(viz.getFrameElapsed(), 0.0), 0.05)
    pressed = viz.key.isDown
    state['yaw'] += 40 * dt * (int(pressed(viz.KEY_RIGHT)) - int(pressed(viz.KEY_LEFT)))
    if gallery is not None:
        state['yaw'] = max(-56, min(56, state['yaw']))
    zoom = int(pressed(viz.KEY_DOWN)) - int(pressed(viz.KEY_UP))
    state['radius'] = min(4.0 if gallery is not None else 5.5,
                          max(1.47, state['radius'] + zoom * dt * 1.25))
    view()
    if not state['paused']:
        state['t'] = (state['t'] + dt * state['speed']) % PERIOD
        pose(TAU * state['t'] / PERIOD)


reset()
vizact.onkeydown(' ', pause)
vizact.onkeydown('1', speed, .5)
vizact.onkeydown('2', speed, 1.0)
vizact.onkeydown('3', speed, 1.5)
vizact.onkeydown('r', reset)
vizact.onkeydown(viz.KEY_HOME, reset_camera)
vizact.onkeydown('f', close_up)
vizact.onkeydown(viz.KEY_ESCAPE, viz.quit)
vizact.onupdate(0, update)
