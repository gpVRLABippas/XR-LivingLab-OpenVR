# Copyright (c) 2026 Jakub Bar
# SPDX-License-Identifier: GPL-3.0-only
# Project: Leśna galeria
# Skrypt napisany z pomocą asystenta AI (Claude, Anthropic). Nie jest potrzebny do uruchomienia main.py.
# Uruchomienie (poza Vizardem): python generuj_obrazy.py ../art
# Wymagane biblioteki: numpy, opencv-python, cairocffi
# Generator trzech obrazów do projektu "Leśna galeria" (s35804).
# Obrazy są tworzone w całości proceduralnie (bez żadnych cudzych zdjęć ani grafik).
import math, random, sys
import numpy as np, cv2, cairocffi as cairo

W, H = 1600, 1200
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)

def to_np(s):
    s.flush()
    a = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()
    return a[:, :, [2, 1, 0]].copy()           # BGRA -> RGB

def from_np(ctx, rgb):
    bgra = np.dstack([rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0], np.full((H, W), 255, np.uint8)]).copy()
    img = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
    ctx.set_source_surface(img, 0, 0); ctx.paint()
    return bgra                                 # trzymaj referencję

def c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0]/255, rgb[1]/255, rgb[2]/255, a)

def lerp(a, b, t):
    return tuple(a[i] + (b[i]-a[i])*t for i in range(3))

def vgrad(ctx, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for t, col in stops:
        g.add_color_stop_rgb(t, col[0]/255, col[1]/255, col[2]/255)
    ctx.set_source(g); ctx.rectangle(0, y0, W, y1-y0); ctx.fill()

def ridge(rng, base, amp, freqs):
    xs = np.arange(0, W+8, 8)
    y = np.full(xs.shape, float(base))
    for f, a in freqs:
        ph = rng.uniform(0, 6.28)
        y -= amp*a*(0.5+0.5*np.sin(xs/W*6.283*f + ph))
    return xs, y

def fill_ridge(ctx, xs, ys, bottom, col, a=1.0):
    ctx.move_to(0, bottom)
    for x, y in zip(xs, ys): ctx.line_to(x, y)
    ctx.line_to(W, bottom); ctx.close_path(); c(ctx, col, a); ctx.fill()

def soft_blob(ctx, x, y, rx, ry, col, a):
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, col[0]/255, col[1]/255, col[2]/255, a)
    g.add_color_stop_rgba(1, col[0]/255, col[1]/255, col[2]/255, 0)
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 6.2832); ctx.fill(); ctx.restore()

def painterly(rgb, rng, n, length, width, default_angle=0.0, jitter=12, alpha=(0.55, 0.9)):
    """Nakłada tysiące krótkich pociągnięć pędzla w kolorach obrazu bazowego."""
    blur = cv2.GaussianBlur(rgb, (0, 0), 2.0)
    gray = cv2.cvtColor(blur, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=5)
    gx = cv2.GaussianBlur(gx, (0, 0), 6); gy = cv2.GaussianBlur(gy, (0, 0), 6)
    mag = np.hypot(gx, gy)
    s, ctx = surface(); keep = from_np(ctx, blur)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    xs = rng.integers(0, W, n); ys = rng.integers(0, H, n)
    for x, y in zip(xs, ys):
        col = blur[y, x].astype(float) + rng.normal(0, jitter, 3)
        col = np.clip(col, 0, 255)
        if mag[y, x] > 40:
            ang = math.atan2(gy[y, x], gx[y, x]) + math.pi/2
        else:
            ang = default_angle(x, y) if callable(default_angle) else default_angle
        ang += rng.normal(0, 0.18)
        L = rng.uniform(*length) * (0.6 if mag[y, x] > 120 else 1.0)
        dx, dy = math.cos(ang)*L/2, math.sin(ang)*L/2
        c(ctx, col, rng.uniform(*alpha)); ctx.set_line_width(rng.uniform(*width))
        ctx.move_to(x-dx, y-dy); ctx.line_to(x+dx, y+dy); ctx.stroke()
    return to_np(s)

def finish(rgb, rng, name):
    rgb = painterly(rgb, rng, 26000, (4, 11), (2, 4), jitter=5, alpha=(0.3, 0.55))
    img = rgb.astype(np.float32)
    grain = rng.normal(0, 4.0, (H, W, 1)).astype(np.float32)
    weave = (np.sin(np.arange(W)/1.6)[None, :, None] + np.sin(np.arange(H)/1.6)[:, None, None]) * 1.5
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.22*(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2)
    img = (img + grain + weave) * vig[:, :, None]
    out = np.clip(img, 0, 255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/{name}', cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('zapisano', name)

# ---------------------------------------------------------------- 1. Świt nad jeziorem
def obraz_jezioro():
    rng = np.random.default_rng(11); r = random.Random(11)
    HZ = int(H*0.54)
    s, ctx = surface()
    vgrad(ctx, 0, HZ, [(0, (88, 112, 168)), (0.45, (196, 158, 170)), (0.8, (246, 196, 158)), (1, (255, 222, 176))])
    sx, sy = W*0.66, HZ-300
    soft_blob(ctx, sx, sy, 420, 260, (255, 226, 170), 0.55)
    soft_blob(ctx, sx, sy, 120, 120, (255, 240, 205), 0.9)
    c(ctx, (255, 246, 222)); ctx.arc(sx, sy, 38, 0, 6.2832); ctx.fill()
    haze = (238, 196, 180)
    layers = [(HZ-250, 170, (128, 118, 160), 0.55), (HZ-170, 150, (104, 100, 142), 0.35),
              (HZ-95, 110, (80, 82, 112), 0.18), (HZ-25, 60, (44, 62, 60), 0.05)]
    for i, (base, amp, col, hz) in enumerate(layers):
        xs, ys = ridge(r, base+amp, amp, [(1.3, .55), (2.9, .3), (7.1, .12), (17, .05)])
        fill_ridge(ctx, xs, ys, HZ, lerp(col, haze, hz))
        if i == 3:   # las na brzegu: drobne czubki drzew
            for x in range(0, W, 9):
                yb = ys[min(len(ys)-1, x//8)]
                h = r.uniform(10, 34)
                c(ctx, (36, 52, 50)); ctx.move_to(x-6, yb+4); ctx.line_to(x, yb-h); ctx.line_to(x+6, yb+4); ctx.fill()
        for k in range(5):   # mgła między warstwami
            soft_blob(ctx, r.uniform(0, W), base+amp*0.9, r.uniform(250, 520), r.uniform(18, 40), (250, 226, 214), 0.33)
    top = to_np(s)[:HZ]
    # woda = odbicie nieba i gór, pociemnione, z falkami
    refl = top[::-1].astype(np.float32)
    water = np.zeros((H-HZ, W, 3), np.float32)
    n = min(H-HZ, HZ)
    water[:n] = refl[:n]
    water = water*0.80 + np.array([40, 62, 96], np.float32)*0.20
    ys = np.arange(H-HZ, dtype=np.float32)
    mapx = (np.arange(W, dtype=np.float32)[None, :] + np.sin(ys[:, None]*0.35 + np.arange(W)[None, :]*0.004)*(2+ys[:, None]*0.03)).astype(np.float32)
    mapy = np.repeat(ys[:, None], W, 1).astype(np.float32)
    water = cv2.remap(water, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    base = np.vstack([top.astype(np.float32), water]).clip(0, 255).astype(np.uint8)
    s, ctx = surface(); keep = from_np(ctx, base)
    for k in range(70):   # złota ścieżka słońca na wodzie
        y = HZ + 6 + (k/70)**1.6*(H-HZ-40)
        w = 20 + (y-HZ)*0.35*r.uniform(0.5, 1.2)
        c(ctx, (255, 232, 186), r.uniform(0.35, 0.8)); ctx.rectangle(sx - w/2 + r.uniform(-30, 30), y, w, r.uniform(2, 5)); ctx.fill()
    c(ctx, (252, 230, 210), 0.5); ctx.rectangle(0, HZ-1, W, 3); ctx.fill()
    base = to_np(s)
    out = painterly(base, rng, 46000, (10, 26), (3, 7), default_angle=0.0)
    s, ctx = surface(); keep = from_np(ctx, out)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for side in (0, 1):   # trzciny na pierwszym planie
        for k in range(70):
            x0 = r.uniform(0, 260) if side == 0 else r.uniform(W-300, W)
            h = r.uniform(120, 330); bend = r.uniform(-40, 40)
            c(ctx, lerp((34, 44, 34), (92, 84, 58), r.random()), 0.9); ctx.set_line_width(r.uniform(2, 5))
            ctx.move_to(x0, H+5); ctx.curve_to(x0, H-h*0.5, x0+bend*0.5, H-h*0.8, x0+bend, H-h); ctx.stroke()
            if r.random() < 0.18:
                c(ctx, (70, 48, 30)); ctx.save(); ctx.translate(x0+bend, H-h); ctx.scale(5, 16); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore(); ctx.fill()
    def swan(x, y, sc, flip):
        for refl_pass in (1, 0):
            ctx.save(); ctx.translate(x, y); ctx.scale(sc*flip, sc*(-0.75 if refl_pass else 1))
            a = 0.28 if refl_pass else 1.0
            c(ctx, (255, 236, 222), a)
            ctx.move_to(-34, 0); ctx.curve_to(-30, -20, 10, -24, 30, -10); ctx.curve_to(36, -4, 28, 2, 20, 2); ctx.close_path(); ctx.fill()
            c(ctx, (246, 222, 210), a); ctx.set_line_width(5.5)
            ctx.move_to(-22, -12); ctx.curve_to(-30, -30, -20, -48, -28, -62); ctx.stroke()
            c(ctx, (250, 232, 220), a); ctx.arc(-30, -64, 5.5, 0, 6.2832); ctx.fill()
            c(ctx, (236, 120, 40), a); ctx.move_to(-34, -66); ctx.line_to(-46, -61); ctx.line_to(-34, -61); ctx.fill()
            c(ctx, (200, 170, 170), a*0.6); ctx.set_line_width(2); ctx.move_to(-20, -10); ctx.curve_to(0, -16, 16, -14, 26, -8); ctx.stroke()
            ctx.restore()
        c(ctx, (255, 240, 220), 0.5); ctx.set_line_width(1.5)
        for k in range(3):
            ctx.move_to(x-45*sc-k*14, y+3+k*4); ctx.line_to(x+40*sc+k*14, y+3+k*4); ctx.stroke()
    swan(W*0.41, HZ+120, 1.25, 1)
    swan(W*0.475, HZ+148, 1.05, 1)
    finish(to_np(s), rng, 'obraz1_swit_nad_jeziorem.jpg')

# ---------------------------------------------------------------- 2. Leśna ścieżka
def obraz_las():
    rng = np.random.default_rng(22); r = random.Random(22)
    VX, VY = W*0.54, H*0.47
    s, ctx = surface()
    vgrad(ctx, 0, H, [(0, (58, 78, 52)), (0.35, (150, 166, 108)), (0.47, (226, 222, 160)), (0.6, (120, 128, 70)), (1, (54, 66, 36))])
    soft_blob(ctx, VX, VY, 520, 330, (250, 238, 180), 0.85)
    # ścieżka
    ctx.move_to(W*0.18, H); ctx.curve_to(W*0.42, H*0.75, W*0.60, H*0.62, VX-6, VY+8)
    ctx.line_to(VX+8, VY+8); ctx.curve_to(W*0.64, H*0.64, W*0.72, H*0.80, W*0.92, H); ctx.close_path()
    g = cairo.LinearGradient(0, VY, 0, H); g.add_color_stop_rgb(0, 0.93, 0.87, 0.65); g.add_color_stop_rgb(1, 0.66, 0.52, 0.34)
    ctx.set_source(g); ctx.fill()
    # drzewa: od dalekich do bliskich
    trees = sorted([(r.random()**1.3, r.choice((-1, 1))) for _ in range(40)], key=lambda t: -t[0])
    for depth, side in trees:   # depth 1=daleko, 0=blisko
        near = 1-depth
        off = (70 + near*W*0.62) * r.uniform(0.55, 1.0)
        if near > 0.75 and off < W*0.38: off = W*0.38 + r.uniform(0, 160)
        x = VX + side*off
        yb = VY + 10 + near**1.3*(H*0.55)
        w = (6 + near**1.7*110) * r.uniform(0.7, 1.2)
        col = lerp(lerp((196, 200, 146), (34, 30, 24), near**0.8), (90, 70, 50), r.uniform(0, 0.25))
        c(ctx, col); ctx.move_to(x-w/2, yb); ctx.line_to(x-w*0.38, -10); ctx.line_to(x+w*0.38, -10); ctx.line_to(x+w/2, yb); ctx.fill()
        if near > 0.5:
            c(ctx, (200, 170, 100), 0.35); ctx.rectangle(x+w*0.15, 0, w*0.12, yb); ctx.fill()   # światło na korze
    for k in range(260):   # korony drzew
        x = r.uniform(-50, W+50); y = r.uniform(-60, H*0.30)*(1 if abs(x-VX) > 250 else 0.7)
        soft_blob(ctx, x, y, r.uniform(60, 160), r.uniform(40, 110), lerp((30, 52, 30), (98, 122, 60), r.random()), 0.85)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(150):   # paprocie przy ziemi: wachlarze łukowatych liści
        y = H*0.70 + (r.random()**0.6)*H*0.32; x = r.uniform(0, W)
        if abs(x - W*0.55) < (y-VY)*0.55: continue
        size = 40 + (y-H*0.7)/(H*0.3)*120
        col = lerp((44, 76, 32), (140, 160, 70), r.random())
        for f in range(9):
            a = -math.pi/2 + (f-4)*0.32 + r.uniform(-0.1, 0.1)
            L = size*r.uniform(0.6, 1.0)
            ex, ey = x + math.cos(a)*L, y + math.sin(a)*L*0.8
            c(ctx, col, 0.85); ctx.set_line_width(2 + size*0.04)
            ctx.move_to(x, y); ctx.curve_to(x + math.cos(a)*L*0.5, y + math.sin(a)*L*0.6, ex, ey - 10, ex + math.cos(a)*10, ey + 8); ctx.stroke()
    base = to_np(s)
    out = painterly(base, rng, 44000, (10, 28), (3, 8), default_angle=lambda x, y: math.pi/2 if y < H*0.6 else 0.3)
    # promienie słońca
    s, ctx = surface(); keep = from_np(ctx, out)
    rays = np.zeros((H, W), np.float32)
    for k in range(7):
        x0 = W*r.uniform(0.55, 1.05); spread = r.uniform(40, 110)
        pts = np.array([[x0, -10], [x0+spread, -10], [x0-W*0.42+spread*3, H], [x0-W*0.42, H]], np.int32)
        cv2.fillPoly(rays, [pts], r.uniform(0.25, 0.6))
    rays = cv2.GaussianBlur(rays, (0, 0), 28)
    img = out.astype(np.float32) + rays[:, :, None]*np.array([120, 104, 60], np.float32)
    s, ctx = surface(); keep = from_np(ctx, img.clip(0, 255).astype(np.uint8))
    # sarna na ścieżce
    def ell(x, y, rx, ry, rot=0.0):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore(); ctx.fill()
    def deer(x, y, sc):
        ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
        dark = (74, 52, 36)
        c(ctx, dark); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for (x0, y0, x1, y1, x2, y2, w) in ((-24, -44, -26, -22, -25, 0, 3.6), (-15, -44, -13, -22, -12, 0, 3.6),
                                           (20, -46, 30, -26, 25, 0, 4.0), (28, -46, 36, -24, 33, 0, 4.0)):
            ctx.set_line_width(w); ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
        ell(4, -52, 31, 12.5, -0.04)          # tułów
        ell(-19, -51, 13, 13)                 # pierś
        ell(25, -50, 12, 14)                  # udo
        ctx.move_to(-30, -56); ctx.line_to(-15, -62); ctx.line_to(-27, -94); ctx.line_to(-37, -90); ctx.close_path(); ctx.fill()   # szyja
        ell(-37, -95, 10, 7, -0.35)           # głowa
        ell(-46, -90, 6.5, 4.5, -0.2)         # pysk
        ell(-33, -106, 3.6, 8.5, -0.55)       # uszy
        ell(-27, -104, 3.6, 8.5, 0.25)
        c(ctx, (240, 230, 210)); ell(36, -57, 3.5, 5)   # ogon (lusterko)
        c(ctx, (255, 226, 150), 0.75); ctx.set_line_width(2.2)   # złota obwódka od światła
        ctx.move_to(-35, -101); ctx.curve_to(-30, -96, -26, -80, -18, -64); ctx.curve_to(-4, -65, 20, -65, 34, -60); ctx.stroke()
        ctx.restore()
        soft_blob(ctx, x+4*sc, y+2, 55*sc, 7*sc, (60, 46, 30), 0.35)
    deer(W*0.56, H*0.655, 1.25)
    finish(to_np(s), rng, 'obraz2_lesna_sciezka.jpg')

# ---------------------------------------------------------------- 3. Łąka z kwiatami
def obraz_laka():
    rng = np.random.default_rng(33); r = random.Random(33)
    HZ = int(H*0.44)
    s, ctx = surface()
    vgrad(ctx, 0, HZ+40, [(0, (74, 132, 206)), (0.7, (160, 200, 236)), (1, (214, 230, 238))])
    for k in range(9):   # chmury
        cx, cy = r.uniform(0, W), r.uniform(H*0.06, H*0.30)
        for j in range(14):
            soft_blob(ctx, cx + r.uniform(-170, 170), cy + r.uniform(-30, 25), r.uniform(50, 110), r.uniform(30, 60), (255, 255, 252), 0.75)
        soft_blob(ctx, cx, cy+40, 200, 30, (200, 210, 226), 0.35)
    xs, ys = ridge(r, HZ+10, 40, [(3, .5), (9, .3), (23, .2)])
    fill_ridge(ctx, xs, ys, H, (118, 150, 150))
    xs, ys = ridge(r, HZ+70, 70, [(1.1, .7), (2.7, .3)])
    fill_ridge(ctx, xs, ys, H, (160, 182, 92))
    xs, ys = ridge(r, HZ+190, 110, [(0.8, .7), (2.1, .3)])
    g = cairo.LinearGradient(0, HZ+80, 0, H); g.add_color_stop_rgb(0, 0.53, 0.68, 0.30); g.add_color_stop_rgb(1, 0.24, 0.42, 0.16)
    ctx.move_to(0, H)
    for x, y in zip(xs, ys): ctx.line_to(x, y)
    ctx.line_to(W, H); ctx.close_path(); ctx.set_source(g); ctx.fill()
    for k in range(24):   # samotne drzewa na wzgórzu
        if r.random() < 0.6: continue
        x = r.uniform(0, W); y = HZ + 50 + r.uniform(0, 40)
        soft_blob(ctx, x, y-26, 26, 30, (52, 86, 50), 0.95)
    base = to_np(s)
    out = painterly(base, rng, 40000, (10, 26), (3, 7), default_angle=lambda x, y: 0.0 if y < HZ else -math.pi/2 + 0.2)
    s, ctx = surface(); keep = from_np(ctx, out)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(7000):   # trawa
        y = HZ + 120 + (r.random()**0.7)*(H-HZ-100); x = r.uniform(0, W)
        t = (y-HZ)/(H-HZ); L = 6 + t*40
        c(ctx, lerp((92, 130, 52), (40, 82, 30), r.random()), 0.7); ctx.set_line_width(1 + t*2.5)
        ctx.move_to(x, y); ctx.line_to(x + r.uniform(-0.3, 0.3)*L, y - L); ctx.stroke()
    palette = [((214, 46, 38), 5), ((72, 98, 214), 3), ((250, 248, 240), 4), ((246, 206, 56), 3), ((168, 92, 190), 1.5)]
    cols = [p for p, wgt in palette for _ in range(int(wgt*2))]
    for k in range(2600):   # kwiaty: małe daleko, duże blisko
        y = HZ + 140 + (r.random()**0.85)*(H-HZ-130); x = r.uniform(0, W)
        t = (y-HZ)/(H-HZ); size = 1.2 + t**1.6*13
        col = r.choice(cols)
        for p in range(3 if size > 5 else 1):
            c(ctx, lerp(lerp(col, (255, 255, 255), r.uniform(0, 0.2)), (70, 110, 40), r.uniform(0, 0.25)), r.uniform(0.6, 0.9))
            ctx.save(); ctx.translate(x + r.uniform(-size*0.4, size*0.4), y + r.uniform(-size*0.3, size*0.3))
            ctx.scale(size*r.uniform(0.7, 1.1), size*r.uniform(0.5, 0.8)); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore(); ctx.fill()
        if size > 6:
            c(ctx, (60, 40, 20) if col != (246, 206, 56) else (200, 120, 20), 0.9); ctx.arc(x, y, size*0.25, 0, 6.2832); ctx.fill()
    def butterfly(x, y, sc, ang, wing, edge):
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc)
        for sgn in (-1, 1):
            c(ctx, wing)
            ctx.save(); ctx.translate(sgn*11, -8); ctx.rotate(sgn*0.5); ctx.scale(12, 9); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore(); ctx.fill()
            ctx.save(); ctx.translate(sgn*9, 7); ctx.rotate(-sgn*0.4); ctx.scale(8, 6); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore(); ctx.fill()
            c(ctx, edge); ctx.arc(sgn*16, -12, 2.6, 0, 6.2832); ctx.fill()
        c(ctx, (40, 30, 26)); ctx.save(); ctx.scale(2.2, 12); ctx.arc(0, 0, 1, 0, 6.2832); ctx.restore(); ctx.fill()
        ctx.set_line_width(1); ctx.move_to(0, -11); ctx.line_to(-5, -20); ctx.move_to(0, -11); ctx.line_to(5, -20); ctx.stroke()
        ctx.restore()
    butterfly(W*0.30, H*0.66, 2.2, 0.25, (240, 140, 40), (60, 30, 20))
    butterfly(W*0.69, H*0.58, 1.6, -0.35, (250, 250, 240), (60, 60, 70))
    butterfly(W*0.56, H*0.76, 1.9, 0.1, (90, 140, 230), (30, 30, 60))
    c(ctx, (50, 50, 60), 0.85); ctx.set_line_width(3)
    for bx, by, bs in ((W*0.22, H*0.17, 1.0), (W*0.26, H*0.20, 0.8)):   # dwa ptaki w oddali
        ctx.move_to(bx-14*bs, by-4*bs); ctx.curve_to(bx-8*bs, by-10*bs, bx-3*bs, by-6*bs, bx, by)
        ctx.curve_to(bx+3*bs, by-6*bs, bx+8*bs, by-10*bs, bx+14*bs, by-4*bs); ctx.stroke()
    finish(to_np(s), rng, 'obraz3_laka.jpg')

obraz_jezioro(); obraz_las(); obraz_laka()
