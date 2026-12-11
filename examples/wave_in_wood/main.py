# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-only
"""Fala w drewnie / Wave in Wood. Procedural kinetic study for Vizard 8."""
import math

import viz
import vizact
import vizshape

TAU = 2.0 * math.pi
PERIOD = 7.0
TARGET = (0.0, 1.30, 0.0)
CAMERA_START = (12.0, 3.65, 1.50)

OAK = (0.31, 0.17, 0.095)
END_GRAIN = (0.47, 0.27, 0.15)
BEECH = (0.82, 0.55, 0.32)
LIGHT_WOOD = (0.89, 0.67, 0.44)
METAL = (0.29, 0.33, 0.36)
BRASS = (0.67, 0.46, 0.20)
DARK = (0.15, 0.16, 0.16)

viz.setMultiSample(4)
viz.go()
viz.mouse.setOverride(viz.ON)
viz.clearcolor(0.16, 0.19, 0.22)


def box(size, pos, color):
    node = vizshape.addBox(size=size)
    node.setPosition(pos)
    node.color(color)
    return node


def ball(pos, scale, color):
    node = vizshape.addSphere(radius=1, slices=18, stacks=12)
    node.setPosition(pos)
    node.setScale(scale)
    node.color(color)
    return node


def shaft(radius, pos, length=1.0, color=METAL):
    node = vizshape.addCylinder(height=length, radius=radius,
                                axis=vizshape.AXIS_Z, slices=16)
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
box((18, 0.10, 18), (0, -0.07, 0), (0.27, 0.29, 0.30))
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

# Asymmetric hand-carved silhouette suggested with overlapping volumes.
box((0.095, 0.99, 0.08), (0, 1.03, 0.13), DARK)
ball((0, 1.48, 0.015), (0.19, 0.31, 0.107), BEECH)
ball((0, 1.78, -0.007), (0.069, 0.14, 0.073), END_GRAIN)
head = ball((0, 1.99, -0.04), (0.14, 0.185, 0.114), LIGHT_WOOD)
ball((0, 1.973, -0.151), (0.026, 0.038, 0.030), BEECH)
for side in (-1, 1):
    ball((side * 0.126, 1.97, -0.045), (0.029, 0.052, 0.035), BEECH)
    ball((side * 0.054, 2.015, -0.139), (0.013, 0.006, 0.007), END_GRAIN)

# Each arm is a four-link chain. Rods connect two joints to the moving cam rail.
LENGTHS = (0.265, 0.255, 0.19, 0.132)
arm_sets = []
for side in (-1, 1):
    links, joints, rods, cam_arms, cam_tips = [], [], [], [], []
    for i, width in enumerate((0.092, 0.078, 0.058, 0.047)):
        links.append(box((width, width * 0.79, 1), (0, 0, 0),
                         LIGHT_WOOD if i % 2 else BEECH))
        joints.append(ball((0, 0, 0), (width * .53,) * 3, END_GRAIN))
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
        for i, (link, joint) in enumerate(zip(links, joints)):
            between(link, points[i], points[i+1])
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
             height=CAMERA_START[2], paused=False, speed=1.0)
hud = viz.addText('Fala w drewnie | SPACJA: pauza | strzalki: widok | R: reset',
                  parent=viz.SCREEN)
hud.setPosition(.025, .94)
hud.fontSize(18)


def view():
    angle = math.radians(state['yaw'])
    radius = state['radius']
    viz.MainView.setPosition((radius * math.sin(angle), state['height'],
                              -radius * math.cos(angle)))
    viz.MainView.lookAt(TARGET)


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
    zoom = int(pressed(viz.KEY_DOWN)) - int(pressed(viz.KEY_UP))
    state['radius'] = min(5.5, max(2.4, state['radius'] + zoom * dt * 1.25))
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
vizact.onkeydown(viz.KEY_ESCAPE, viz.quit)
vizact.onupdate(0, update)
