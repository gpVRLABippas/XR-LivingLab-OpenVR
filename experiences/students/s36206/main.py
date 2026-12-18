# --- Projekt: Plenerowa Galeria nad Rzeka (s36206, 2026, GPL-3.0) ---
import os
import math
import zlib
import random
import wave
import struct
import tempfile
import viz
import vizshape
import vizact

viz.setMultiSample(4)
viz.go()
viz.mouse(viz.OFF)

print('[MARKER] START')
vizact.onexit(lambda: print('[MARKER] END'))

# 1. Podstawowe ustawienia i oswietlenie (bez viz.fog / getHeadLight)
viz.MainWindow.clip(0.2, 600)
viz.clearcolor(0.55, 0.79, 0.96)

slonce = viz.addLight()
slonce.enable()
slonce.position(0.45, 1.0, -0.35, 0)
slonce.color(1.0, 0.95, 0.86)

niebo_swiatlo = viz.addLight()
niebo_swiatlo.enable()
niebo_swiatlo.position(-0.5, 0.65, 0.55, 0)
niebo_swiatlo.color(0.32, 0.40, 0.52)

# Stale parku i gracza
PLAYER_R = 0.42
EYE_HEIGHT = 1.65
PARK_LIMIT = 21.1
BANK_CURB_HALF_W = 2.35

START_X, START_Z = -10.2, 0.0
START_YAW = 90.0
START_PITCH = 4.0

# Listy kolizji: AABB (xmin, xmax, zmin, zmax) oraz okregi (x, z, r)
kolizje_box = []
kolizje_circle = []

def dodaj_kolizje_box(xmin, xmax, zmin, zmax):
    kolizje_box.append((xmin, xmax, zmin, zmax))

def dodaj_kolizje_okrag(cx, cz, r):
    kolizje_circle.append((cx, cz, r))

# Pozycje 6 sztalug (zadeklarowane wczesniej, by drzewa nigdy nie nachodzily)
OBRAZY_DANE = [
    (-4.85, -10.0, -7.5, -10.0, 'assets/obraz1.jpg', 1),
    (-4.85,  -6.2, -7.5,  -6.2, 'assets/obraz2.jpg', 2),
    (-4.85,   7.2, -7.5,   7.2, 'assets/obraz3.jpg', 3),
    ( 4.85,  -9.5,  7.5,  -9.5, 'assets/obraz4.jpg', 4),
    ( 4.85,   6.8,  7.5,   6.8, 'assets/obraz5.jpg', 5),
    ( 4.85,  10.6,  7.5,  10.6, 'assets/obraz6.jpg', 6),
]

# --- Generator malarskich obrazow PNG (czysty Python, zero zewnetrznych plikow) ---
def _clamp(v, lo=0.0, hi=1.0):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v

def _lerp(a, b, t):
    return a + (b - a) * t

def _lerp3(c1, c2, t):
    t = _clamp(t)
    return (
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    )

def _smooth(e0, e1, x):
    t = _clamp((x - e0) / float(e1 - e0))
    return t * t * (3.0 - 2.0 * t)

def _zapisz_png_rgb(sciezka, width, height, piksele):
    def chunk(typ, data):
        crc = zlib.crc32(typ + data) & 0xFFFFFFFF
        return struct.pack('!I', len(data)) + typ + data + struct.pack('!I', crc)

    raw = bytearray()
    row_len = width * 3
    for y in range(height):
        raw.append(0)
        start = y * row_len
        raw.extend(piksele[start:start + row_len])

    ihdr = struct.pack('!IIBBBBB', width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 1)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', idat) + chunk(b'IEND', b'')
    with open(sciezka, 'wb') as f:
        f.write(png)

def _maluj_obraz(nr, w=240, h=160):
    buf = bytearray(w * h * 3)
    rng = random.Random(36206 + nr * 101)

    # Przygotowanie gwiazd dla obrazu 3
    gwiazdy = []
    if nr == 3:
        for _ in range(18):
            gwiazdy.append((rng.uniform(0.06, 0.94), rng.uniform(0.48, 0.94), rng.uniform(0.012, 0.032)))

    # Przygotowanie kwiatkow dla obrazu 1
    kwiatki1 = [(rng.uniform(0.03, 0.97), rng.uniform(0.02, 0.22),
                 rng.choice([(245, 92, 82), (255, 224, 102), (252, 246, 232), (235, 145, 185)]))
                for _ in range(38)] if nr == 1 else []

    # Przygotowanie lilii dla obrazu 6
    lilie6 = []
    if nr == 6:
        for _ in range(16):
            vy = rng.uniform(0.06, 0.44)
            rx = 0.055 - vy * 0.06
            lilie6.append((rng.uniform(0.08, 0.92), vy, rx, rng.random() < 0.55))

    # Przygotowanie pni brzoz dla obrazu 4
    brzozy = [(0.11, 0.022), (0.24, 0.016), (0.35, 0.011), (0.65, 0.011), (0.76, 0.016), (0.89, 0.022)]

    idx = 0
    for py in range(h):
        v = 1.0 - py / float(h - 1)  # 0 = dol, 1 = gora
        for px in range(w):
            u = px / float(w - 1)    # 0 = lewo, 1 = prawo
            grain = (math.sin(px * 0.72 + py * 0.28) + math.cos(py * 1.1 - px * 0.31)) * 3.2

            if nr == 1:
                # 1. Zloty zachod nad rzeka (impresjonizm)
                horizon = 0.44
                sun_u, sun_v = 0.55, 0.50
                sd = math.hypot((u - sun_u) * 1.45, v - sun_v)
                if v >= horizon:
                    t = (v - horizon) / (1.0 - horizon)
                    col = _lerp3((255, 222, 148), (242, 166, 118), _smooth(0.0, 0.36, t))
                    col = _lerp3(col, (82, 134, 194), _smooth(0.28, 0.95, t))
                    # Chmury
                    cl = math.sin(u * 9.0 + math.sin(v * 14.0)) * math.cos(v * 18.0 - u * 4.0)
                    if cl > 0.30 and v > 0.52:
                        col = _lerp3(col, (255, 238, 212), (cl - 0.30) * 1.1)
                    # Slonce i aura
                    col = _lerp3(col, (255, 240, 178), math.exp(-sd * sd * 24.0) * 0.65)
                    if sd < 0.068:
                        col = _lerp3(col, (255, 250, 222), _smooth(0.068, 0.042, sd))
                else:
                    # Odbicie nieba w rzece
                    tr = (horizon - v) / horizon
                    col = _lerp3((248, 206, 138), (94, 138, 176), _smooth(0.0, 0.85, tr))
                    ripple = math.sin(v * 165.0 + math.sin(u * 20.0) * 2.0) * 0.5 + 0.5
                    glow = math.exp(-((u - sun_u) * (5.2 - tr * 2.5)) ** 2) * (0.45 + 0.55 * ripple)
                    col = _lerp3(col, (255, 238, 170), glow * 0.85)
                    col = _lerp3(col, (215, 190, 150), (ripple - 0.5) * 0.14)

                # Dalekie wzgorza
                h1 = 0.44 + 0.075 * math.sin(u * 5.2 + 0.4) + 0.032 * math.cos(u * 12.0)
                if 0.41 < v < h1:
                    col = _lerp3((126, 118, 148), (96, 114, 112), _smooth(h1, 0.42, v))

                # Zielone brzegi po obu stronach zakretu rzeki
                river_c = 0.55 - 0.11 * math.sin((0.44 - v) * 6.0)
                river_hw = 0.05 + (0.44 - v) * 0.42
                if v < 0.44 and abs(u - river_c) > river_hw:
                    g_t = _clamp((abs(u - river_c) - river_hw) * 4.0)
                    col = _lerp3((82, 118, 56), (48, 92, 42), g_t + 0.18 * math.sin(u * 24.0))
                    if v < 0.25:
                        col = _lerp3(col, (108, 144, 62), 0.35 * (0.5 + 0.5 * math.sin(u * 40.0 + v * 30.0)))

                # Drzewa przy brzegach
                if u < 0.28:
                    crown = 0.62 + 0.14 * math.sin(u * 18.0) + 0.05 * math.cos(v * 35.0)
                    edge_dist = (0.28 - u) * 3.5
                    if v > 0.24 and v < crown and (u < 0.21 + 0.05 * math.sin(v * 22.0)):
                        shade = _clamp(u / 0.26)
                        col = _lerp3((30, 56, 30), (146, 152, 66), shade * shade)
                        col = (col[0] + grain * 1.4, col[1] + grain * 1.4, col[2] + grain)
                    elif 0.14 < v <= 0.40 and 0.11 < u < 0.145:
                        col = (68, 48, 32)
                if u > 0.78:
                    crown_r = 0.58 + 0.11 * math.sin((1.0 - u) * 20.0)
                    if v > 0.28 and v < crown_r and (u > 0.82 - 0.03 * math.cos(v * 26.0)):
                        shade = _clamp((1.0 - u) / 0.22)
                        col = _lerp3((32, 60, 32), (168, 158, 72), shade * shade)
                        col = (col[0] + grain * 1.4, col[1] + grain * 1.2, col[2] + grain)

                # Kwiaty na pierwszym planie
                for fu, fv, fc in kwiatki1:
                    if abs(u - fu) < 0.009 and abs(v - fv) < 0.012 and v < 0.24:
                        col = fc

            elif nr == 2:
                # 2. Alpejskie jezioro o poranku
                hz = 0.46
                if v >= hz:
                    t = (v - hz) / (1.0 - hz)
                    col = _lerp3((212, 232, 246), (62, 126, 202), _smooth(0.0, 0.9, t))
                    cl = math.sin(u * 8.0 + v * 6.0) * math.cos(u * 13.0 - v * 12.0)
                    if cl > 0.38 and v > 0.68:
                        col = _lerp3(col, (250, 248, 250), (cl - 0.38) * 1.2)
                else:
                    tr = (hz - v) / hz
                    col = _lerp3((140, 198, 224), (24, 86, 122), _smooth(0.0, 0.95, tr))

                # Pasma gorskie + odbicie w jeziorze
                def gora(x_pos):
                    p1 = max(0.0, 0.34 - abs(x_pos - 0.26) * 1.28)
                    p2 = max(0.0, 0.40 - abs(x_pos - 0.56) * 1.18)
                    p3 = max(0.0, 0.28 - abs(x_pos - 0.86) * 1.32)
                    rid = 0.025 * math.sin(x_pos * 28.0) + 0.012 * math.cos(x_pos * 55.0)
                    return hz + max(p1, p2, p3) + rid

                mh = gora(u)
                if hz <= v < mh:
                    sun_face = 1.0 if (u < 0.26 or (0.39 < u < 0.56) or (0.72 < u < 0.86)) else 0.0
                    snow_line = 0.61 + 0.04 * math.sin(u * 19.0)
                    if v > snow_line:
                        col = _lerp3((182, 202, 226), (252, 248, 246), sun_face * 0.85 + 0.15)
                    else:
                        col = _lerp3((68, 86, 118), (118, 134, 158), sun_face * 0.75 + 0.25)
                        col = _lerp3(col, (226, 232, 238), _clamp((v - snow_line + 0.06) * 6.0) * 0.5)
                elif v < hz:
                    mir_v = hz + (hz - v) * 0.95
                    if mir_v < mh:
                        rip = math.sin(v * 180.0 + u * 18.0) * 0.5 + 0.5
                        mcol = (210, 224, 238) if mir_v > 0.63 else (52, 98, 126)
                        col = _lerp3(col, mcol, 0.42 + 0.18 * rip)
                    else:
                        rip = math.sin(v * 145.0) * 0.5 + 0.5
                        col = _lerp3(col, (230, 244, 252), rip * 0.16)

                # Pasmo lasu iglastego u podnoza gor
                tl = hz + 0.055 + 0.025 * abs(math.sin(u * 62.0)) + 0.015 * math.sin(u * 19.0)
                if hz - 0.01 <= v < tl:
                    col = _lerp3((24, 64, 42), (42, 92, 54), _clamp((v - hz) * 14.0))
                if v < hz and (hz - v) < 0.08 + 0.02 * math.sin(u * 55.0):
                    col = _lerp3(col, (22, 62, 50), 0.35)

                # Kamienisty brzeg z kwiatami na dole
                bank = 0.09 + 0.06 * (1.0 - u) + 0.02 * math.sin(u * 18.0)
                if v < bank:
                    col = _lerp3((62, 96, 48), (118, 114, 102), _smooth(0.03, bank, v) * 0.7)
                    if abs(math.sin(u * 68.0 + v * 35.0)) > 0.92:
                        col = (242, 236, 178)

            elif nr == 3:
                # 3. Gwiezdzista noc nad woda (styl Van Gogha)
                hz = 0.36
                mu, mv = 0.74, 0.75
                if v >= hz:
                    swirl = math.sin((u - 0.38) * 18.0 + math.sin((v - 0.65) * 16.0) * 2.2)
                    swirl2 = math.cos(math.hypot(u - 0.45, v - 0.66) * 26.0)
                    mix = _clamp(0.5 + 0.35 * swirl + 0.25 * swirl2)
                    col = _lerp3((16, 30, 82), (42, 78, 152), mix)
                    if swirl2 > 0.55 and v > 0.52:
                        col = _lerp3(col, (124, 166, 212), (swirl2 - 0.55) * 0.9)
                    # Ksiezyc i aureole
                    md = math.hypot((u - mu) * 1.45, v - mv)
                    col = _lerp3(col, (248, 214, 96), math.exp(-md * md * 28.0) * 0.72)
                    if md < 0.088:
                        col = _lerp3(col, (255, 244, 172), _smooth(0.088, 0.056, md))
                    # Gwiazdy
                    for gu, gv, gr in gwiazdy:
                        gd = math.hypot((u - gu) * 1.45, v - gv)
                        if gd < gr * 2.4:
                            col = _lerp3(col, (255, 236, 138), math.exp(-(gd / gr) ** 2 * 1.8) * 0.95)
                else:
                    # Jezioro z odbiciem ksiezyca
                    col = _lerp3((12, 26, 68), (28, 52, 108), (v / hz))
                    rip = math.sin(v * 150.0 + math.sin(u * 22.0) * 1.5) * 0.5 + 0.5
                    m_glow = math.exp(-((u - mu) * 5.8) ** 2) * (0.45 + 0.55 * rip)
                    col = _lerp3(col, (248, 218, 104), m_glow * 0.90)
                    col = _lerp3(col, (92, 132, 188), rip * 0.14)

                # Wzgorza
                hh = hz + 0.065 + 0.045 * math.sin(u * 7.5 + 0.8) + 0.02 * math.cos(u * 16.0)
                if hz <= v < hh:
                    col = _lerp3((14, 24, 52), (24, 48, 66), _clamp((v - hz) * 9.0))

                # Cyprys po lewej stronie (falisty ksztalt plomienia)
                cy_c = 0.17 + 0.018 * math.sin(v * 18.0)
                cy_w = max(0.0, 0.072 * (1.0 - v * 0.95) + 0.012 * math.sin(v * 34.0))
                if v < 0.86 and abs(u - cy_c) < cy_w:
                    edge = abs(u - cy_c) / max(0.001, cy_w)
                    col = _lerp3((12, 22, 20), (36, 62, 42), edge * 0.75)

            elif nr == 4:
                # 4. Zlota jesien w alei brzozowej
                hz = 0.44
                if v >= hz:
                    t = (v - hz) / (1.0 - hz)
                    col = _lerp3((248, 226, 174), (104, 152, 204), _smooth(0.0, 0.9, t))
                else:
                    # Trawnik zaslany zlotymi liscmi
                    leaf = 0.5 + 0.5 * math.sin(u * 48.0 + math.cos(v * 62.0) * 2.0)
                    col = _lerp3((128, 108, 42), (206, 134, 42), leaf)
                    # Alejka w perspektywie
                    pw_half = 0.04 + (hz - v) * 0.58
                    if abs(u - 0.5) < pw_half:
                        col = _lerp3((184, 162, 132), (218, 164, 72), _clamp(leaf * 0.6))

                # Daleki jesienny las
                fh = hz + 0.14 + 0.05 * math.sin(u * 15.0) + 0.03 * math.cos(u * 31.0)
                if hz <= v < fh:
                    aut = 0.5 + 0.5 * math.sin(u * 26.0 + v * 19.0)
                    col = _lerp3((186, 68, 34), (234, 174, 44), aut)
                    if v < hz + 0.04:
                        col = _lerp3(col, (96, 56, 28), 0.45)

                # Korony i pnie brzoz
                for bx, bw in brzozy:
                    top = 0.88 - abs(bx - 0.5) * 0.12
                    base = max(0.04, 0.42 - (bw * 16.0))
                    # Korona zlocistych lisci
                    cd = math.hypot((u - bx) * 1.15, (v - 0.66) * 0.88)
                    rad_c = 0.11 + bw * 4.5 + 0.02 * math.sin(u * 42.0 + v * 35.0)
                    if cd < rad_c and v > 0.44:
                        lit = _clamp((v - 0.44) * 1.8)
                        aut_c = _lerp3((198, 92, 28), (248, 206, 58), lit * 0.7 + 0.3 * math.sin(u * 55.0))
                        col = _lerp3(col, aut_c, 0.88)
                    # Bialy pien brzozy z ciemnymi centkami
                    if base < v < top - 0.10 and abs(u - bx) < bw:
                        side_sh = _smooth(-bw, bw, u - bx)
                        col = _lerp3((192, 188, 182), (248, 246, 240), side_sh)
                        if abs(math.sin(v * 95.0 + bx * 40.0)) > 0.90:
                            col = (48, 44, 40)

            elif nr == 5:
                # 5. Pole lawendy o zachodzie slonca (Prowansja)
                hz = 0.50
                if v >= hz:
                    t = (v - hz) / (1.0 - hz)
                    col = _lerp3((252, 198, 152), (222, 152, 186), _smooth(0.0, 0.45, t))
                    col = _lerp3(col, (108, 118, 192), _smooth(0.38, 1.0, t))
                    streak = math.sin(v * 34.0 + math.sin(u * 8.0))
                    if streak > 0.45:
                        col = _lerp3(col, (255, 224, 192), (streak - 0.45) * 0.65)
                else:
                    # Perspektywiczne rzedy lawendy zbiegajace sie na horyzoncie
                    angle = (u - 0.50) / max(0.03, (hz + 0.04 - v))
                    row = math.sin(angle * 7.8)
                    t_dist = _clamp((hz - v) / hz)
                    if row > -0.15:
                        bush_tex = 0.5 + 0.5 * math.sin(u * 85.0 + v * 65.0)
                        c_far = (146, 118, 188)
                        c_near = _lerp3((96, 52, 156), (176, 126, 222), bush_tex * 0.7 + 0.3 * row)
                        col = _lerp3(c_far, c_near, _smooth(0.0, 0.7, t_dist))
                    else:
                        col = _lerp3((126, 118, 102), (162, 146, 116), t_dist)

                # Dalekie liliowe wzgorza
                mh = hz + 0.06 + 0.04 * math.sin(u * 6.0 + 1.2)
                if hz - 0.02 < v < mh:
                    col = _lerp3((126, 108, 158), (168, 138, 178), _clamp((v - hz) * 14.0))

                # Domek prowansalski i cyprysy na wzgorzu
                if 0.63 < u < 0.70 and 0.49 < v < 0.54:
                    col = (242, 232, 214)
                if 0.625 < u < 0.705 and 0.54 <= v < 0.562:
                    col = (182, 78, 52)
                for cx_p in (0.60, 0.73):
                    if abs(u - cx_p) < 0.011 * (1.0 - (v - 0.49) * 5.0) and 0.49 < v < 0.62:
                        col = (36, 62, 38)

            else:
                # 6. Staw z liliami i mostkiem (inspirowane Monetem)
                # Gorna gestwa ogrodu
                canopy_n = math.sin(u * 24.0 + math.sin(v * 20.0) * 2.0) * math.cos(v * 28.0 - u * 12.0)
                if v >= 0.55:
                    col = _lerp3((36, 86, 48), (112, 162, 72), _clamp(0.5 + 0.5 * canopy_n))
                else:
                    # Staw z refleksami barwnymi
                    rip = math.sin(v * 140.0 + math.sin(u * 20.0)) * 0.5 + 0.5
                    col = _lerp3((42, 98, 92), (96, 152, 162), _clamp(0.5 + 0.35 * canopy_n + 0.15 * rip))
                    col = _lerp3(col, (162, 198, 178), rip * 0.18)

                # Lukowy mostek nad stawem
                arch = 0.54 + 0.11 * math.sin(math.pi * u)
                if abs(v - arch) < 0.022 or abs(v - (arch + 0.055)) < 0.012:
                    col = _lerp3((142, 156, 128), (192, 196, 164), _clamp((v - arch) * 18.0))
                elif arch < v < arch + 0.055 and abs(math.sin(u * 75.0)) > 0.72:
                    col = (146, 158, 130)

                # Galazki wierzby zwisajace po bokach
                if (u < 0.22 or u > 0.78) and v > 0.42:
                    if math.sin(u * 115.0 + math.sin(v * 12.0)) > 0.42:
                        col = _lerp3((82, 132, 58), (144, 178, 86), v)

                # Liscie i kwiaty lilii wodnych na stawie
                for lu, lv, lr, has_fl in lilie6:
                    ld = math.hypot((u - lu), (v - lv) * 1.95)
                    if ld < lr:
                        col = _lerp3((38, 92, 46), (78, 136, 62), ld / lr)
                        if has_fl and ld < lr * 0.42:
                            col = (248, 214, 224)

            buf[idx]     = int(_clamp(col[0] + grain, 0, 255))
            buf[idx + 1] = int(_clamp(col[1] + grain, 0, 255))
            buf[idx + 2] = int(_clamp(col[2] + grain, 0, 255))
            idx += 3

    return buf

def przygotuj_obraz_png(nr):
    sciezka = os.path.join(tempfile.gettempdir(), 'xr_park_galeria_v3_%d.png' % nr)
    if not os.path.exists(sciezka):
        w, h = 240, 160
        piksele = _maluj_obraz(nr, w, h)
        _zapisz_png_rgb(sciezka, w, h, piksele)
    return sciezka

# Funkcje pomocnicze do tekstur i modeli z folderu assets/
def naloz_teksture(obiekt, sciezka, su=1, sv=1):
    if os.path.exists(sciezka):
        try:
            tex = viz.addTexture(sciezka)
            tex.wrap(viz.WRAP_S, viz.REPEAT)
            tex.wrap(viz.WRAP_T, viz.REPEAT)
            obiekt.texture(tex)
            obiekt.color(1, 1, 1)
            m = viz.Matrix()
            m.postScale(su, sv, 1)
            obiekt.texmat(m)
            return True
        except Exception as err:
            print('[WARN] Blad tekstury:', sciezka, err)
    return False

def wczytaj_model_dopasowany(sciezka, wys_docelowa, x, y, z, yaw=0.0):
    if not os.path.exists(sciezka):
        return None
    try:
        node = viz.addChild(sciezka)
        bb = node.getBoundingBox()
        h = max(0.001, bb.ymax - bb.ymin)
        skala = wys_docelowa / h
        node.setScale([skala, skala, skala])
        cx = (bb.xmin + bb.xmax) * 0.5 * skala
        cz = (bb.zmin + bb.zmax) * 0.5 * skala
        node.setEuler([yaw, 0, 0])
        rad = math.radians(yaw)
        ox = cx * math.cos(rad) + cz * math.sin(rad)
        oz = -cx * math.sin(rad) + cz * math.cos(rad)
        node.setPosition([x - ox, y - bb.ymin * skala, z - oz])
        return node
    except Exception as err:
        print('[WARN] Blad modelu:', sciezka, err)
        return None

def czy_na_moscie(x, z):
    if -4.35 <= x <= 4.35 and -4.0 <= z <= 4.0:
        return True
    if -3.05 <= x <= 3.05 and 13.6 <= z <= 16.4:
        return True
    if -3.05 <= x <= 3.05 and -16.4 <= z <= -13.6:
        return True
    return False

def wysokosc_terenu(x, z):
    if -4.3 <= x <= 4.3 and -4.3 <= z <= 4.3:
        return 0.16
    if 4.3 < abs(x) <= 4.8 and abs(z) <= 2.0:
        return 0.11
    if 4.8 < abs(x) <= 5.3 and abs(z) <= 2.0:
        return 0.06
    if abs(x) <= 3.0 and abs(abs(z) - 15.0) <= 1.6:
        return 0.14
    if 3.0 < abs(x) <= 3.5 and abs(abs(z) - 15.0) <= 1.6:
        return 0.07
    if 12.1 <= x <= 16.9 and -2.4 <= z <= 2.4:
        return 0.12
    return 0.02

def kolizja_w_punkcie(x, z):
    if abs(x) > PARK_LIMIT or abs(z) > PARK_LIMIT:
        return True, 'fence'

    if not czy_na_moscie(x, z):
        if abs(x) < BANK_CURB_HALF_W + PLAYER_R:
            return True, 'water'

    for xmin, xmax, zmin, zmax in kolizje_box:
        cx = max(xmin, min(x, xmax))
        cz = max(zmin, min(z, zmax))
        if (x - cx) ** 2 + (z - cz) ** 2 < PLAYER_R ** 2:
            return True, 'obj'

    for ox, oz, r in kolizje_circle:
        lim = r + PLAYER_R
        if (x - ox) ** 2 + (z - oz) ** 2 < lim ** 2:
            return True, 'obj'

    return False, ''

# 2. Chmury i wzgorza w tle
for cx, cy, cz in [(-24, 30, 38), (18, 33, 45), (-4, 36, 68), (30, 29, 20), (-32, 31, 14), (10, 32, -45)]:
    for dx, dy, r in [(-2.6, 0, 2.7), (0, 0.7, 3.4), (2.7, -0.1, 2.5)]:
        oblok = vizshape.addSphere(radius=r)
        oblok.setScale([1.45, 0.52, 1.0])
        oblok.setPosition([cx + dx, cy + dy, cz])
        oblok.color(0.96, 0.98, 1.0)

for wx, wz, wr, wh in [(-42, 48, 22, 6.5), (44, 44, 24, 7.0), (0, 68, 32, 8.5), (-52, 6, 20, 5.0), (52, 8, 20, 5.5), (0, -64, 28, 7.0)]:
    pag = vizshape.addSphere(radius=wr)
    pag.setScale([1.2, wh / float(wr), 1.2])
    pag.setPosition([wx, -0.4, wz])
    pag.color(0.20, 0.41, 0.18)

# 3. Dwa brzegi laki (rozdzielone rzeka) + koryto + plynaca woda
for side in (-1, 1):
    brzeg = vizshape.addBox(size=[57.8, 0.2, 120.0])
    brzeg.setPosition([side * 31.1, -0.1, 0])
    if not naloz_teksture(brzeg, 'assets/trawa.jpg', 22, 45):
        brzeg.color(0.23, 0.47, 0.20)

    krawedz = vizshape.addBox(size=[0.30, 0.24, 120.0])
    krawedz.setPosition([side * 2.2, -0.02, 0])
    krawedz.color(0.50, 0.49, 0.46)

koryto = vizshape.addBox(size=[5.2, 0.08, 120.0])
koryto.setPosition([0, -0.24, 0])
koryto.color(0.14, 0.22, 0.26)

woda = vizshape.addBox(size=[4.5, 0.04, 120.0])
woda.setPosition([0, -0.07, 0])
ma_tex_wody = naloz_teksture(woda, 'assets/woda.jpg', 2, 40)
if not ma_tex_wody:
    woda.color(0.15, 0.50, 0.74)
woda.alpha(0.88)

# Plynace refleksy na rzece
fale_lista = []
for i in range(28):
    x_f = -1.45 + (i % 4) * 0.96
    z_f = -28.0 + (i // 4) * 8.5 + (i % 3) * 1.6
    fala = vizshape.addBox(size=[0.42, 0.012, 1.9])
    fala.setPosition([x_f, -0.025, z_f])
    fala.color(0.76, 0.93, 1.0)
    fala.alpha(0.45)
    fale_lista.append((fala, x_f, z_f, 0.9 + (i % 3) * 0.2))

# 4. Alejki parkowe
def dodaj_alejke(cx, cz, sx, sz):
    p = vizshape.addBox(size=[sx, 0.04, sz])
    p.setPosition([cx, 0.0, cz])
    if not naloz_teksture(p, 'assets/sciezka.jpg', max(1, sx * 0.5), max(1, sz * 0.5)):
        p.color(0.74, 0.69, 0.59)

dodaj_alejke(-7.5, 0.0, 2.6, 33.2)
dodaj_alejke( 7.5, 0.0, 2.6, 33.2)
dodaj_alejke( 0.0, 0.0, 39.0, 3.4)
dodaj_alejke( 0.0, 15.0, 35.0, 2.6)
dodaj_alejke( 0.0, -15.0, 35.0, 2.6)
dodaj_alejke(-10.4, 9.5, 3.6, 2.0)

# 5. Centralny plac nad rzeka + HISTORYCZNY POSAG NA COKOLE + WAZY ANTYCZNE
plac = vizshape.addBox(size=[8.6, 0.20, 8.6])
plac.setPosition([0, 0.06, 0])
if not naloz_teksture(plac, 'assets/bruk.jpg', 4, 4):
    plac.color(0.68, 0.67, 0.64)

for side in (-1, 1):
    st1 = vizshape.addBox(size=[0.52, 0.06, 4.0])
    st1.setPosition([side * 5.05, 0.03, 0])
    st1.color(0.64, 0.63, 0.60)
    st2 = vizshape.addBox(size=[0.52, 0.11, 4.0])
    st2.setPosition([side * 4.55, 0.055, 0])
    st2.color(0.66, 0.65, 0.62)

def barierka(cx, cz, sx, sz):
    mur = vizshape.addBox(size=[sx, 0.85, sz])
    mur.setPosition([cx, 0.56, cz])
    mur.color(0.76, 0.74, 0.70)
    czapa = vizshape.addBox(size=[sx + 0.08, 0.10, sz + 0.08])
    czapa.setPosition([cx, 1.02, cz])
    czapa.color(0.62, 0.60, 0.57)
    dodaj_kolizje_box(cx - sx * 0.5, cx + sx * 0.5, cz - sz * 0.5, cz + sz * 0.5)

barierka(0.0, 4.18, 8.6, 0.26)
barierka(0.0, -4.18, 8.6, 0.26)
for sx_side in (-1, 1):
    barierka(sx_side * 4.18, 3.15, 0.26, 2.3)
    barierka(sx_side * 4.18, -3.15, 0.26, 2.3)

# --- Klasyczny neoklasycystyczny postument historyczny ---
MARMUR_JASNY = (0.90, 0.88, 0.84)
MARMUR_CIEN  = (0.81, 0.79, 0.75)
KAMIEN_BAZA  = (0.66, 0.64, 0.60)
BRAZ_PATYNA  = (0.28, 0.40, 0.34)
ZLOTO_STARE  = (0.78, 0.63, 0.30)

dodaj_kolizje_box(-1.34, 1.34, -1.34, 1.34)

# Schodki pod pomnik (y: 0.16 -> 0.46)
stp1 = vizshape.addBox(size=[2.60, 0.16, 2.60])
stp1.setPosition([0, 0.24, 0]); stp1.color(0.62, 0.60, 0.56)
stp2 = vizshape.addBox(size=[2.16, 0.14, 2.16])
stp2.setPosition([0, 0.39, 0]); stp2.color(0.68, 0.66, 0.62)

# Baza, trzon i kolumienki narozne (y: 0.46 -> 2.10)
baza_c = vizshape.addBox(size=[1.66, 0.16, 1.66])
baza_c.setPosition([0, 0.54, 0]); baza_c.color(KAMIEN_BAZA)
trzon_c = vizshape.addBox(size=[1.28, 1.20, 1.28])
trzon_c.setPosition([0, 1.22, 0]); trzon_c.color(MARMUR_CIEN)

for cx_k in (-0.64, 0.64):
    for cz_k in (-0.64, 0.64):
        kol = vizshape.addCylinder(height=1.20, radius=0.11)
        kol.setPosition([cx_k, 1.22, cz_k]); kol.color(MARMUR_JASNY)
        kap = vizshape.addBox(size=[0.27, 0.10, 0.27])
        kap.setPosition([cx_k, 1.77, cz_k]); kap.color(KAMIEN_BAZA)
        pod_k = vizshape.addBox(size=[0.27, 0.10, 0.27])
        pod_k.setPosition([cx_k, 0.67, cz_k]); pod_k.color(KAMIEN_BAZA)

# 4 brazowe tablice pamiatkowe ze zloconymi ramkami
for px_t, pz_t, rot_t in [(0, 0.65, 0), (0, -0.65, 180), (0.65, 0, 90), (-0.65, 0, -90)]:
    ram_t = vizshape.addBox(size=[0.80, 0.64, 0.03])
    ram_t.setPosition([px_t, 1.22, pz_t]); ram_t.setEuler([rot_t, 0, 0]); ram_t.color(ZLOTO_STARE)
    ply_t = vizshape.addBox(size=[0.70, 0.54, 0.04])
    ply_t.setPosition([px_t, 1.22, pz_t]); ply_t.setEuler([rot_t, 0, 0]); ply_t.color(BRAZ_PATYNA)

gzyms_c = vizshape.addBox(size=[1.68, 0.16, 1.68])
gzyms_c.setPosition([0, 1.90, 0]); gzyms_c.color(KAMIEN_BAZA)
plinta_r = vizshape.addBox(size=[1.12, 0.12, 1.12])
plinta_r.setPosition([0, 2.04, 0]); plinta_r.color(MARMUR_JASNY)

# --- Historyczna figura klasyczna (Alegoria Harmonii i Sztuki z lira i pochodnia) ---
if wczytaj_model_dopasowany('assets/rzezba.glb', 2.5, 0, 2.10, 0, -90) is None:
    rzezba = viz.addGroup()
    rzezba.setPosition([0, 2.10, 0])
    rzezba.setEuler([-90, 0, 0])  # zwrocona przodem do startu na zachodzie

    def _marmur(obj, col=MARMUR_JASNY):
        obj.setParent(rzezba)
        obj.color(col)
        return obj

    # Stopnie i fałdowana antyczna szata (suknia)
    for hy, hh, hr, hcol in [
        (0.12, 0.24, 0.37, MARMUR_CIEN),
        (0.38, 0.30, 0.31, MARMUR_JASNY),
        (0.65, 0.28, 0.25, MARMUR_CIEN),
        (0.88, 0.22, 0.20, MARMUR_JASNY),
    ]:
        s_part = _marmur(vizshape.addCylinder(height=hh, radius=hr), hcol)
        s_part.setPosition([0, hy, 0])

    # Pionowe faldy szaty wokol sukni
    for ang_deg in range(0, 360, 45):
        rad_a = math.radians(ang_deg)
        fald = _marmur(vizshape.addCylinder(height=0.82, radius=0.068), MARMUR_JASNY)
        fald.setPosition([math.sin(rad_a) * 0.26, 0.42, math.cos(rad_a) * 0.25])
        fald.setEuler([ang_deg, -10, 0])

    # Pas z patynowanego brazu
    pas = _marmur(vizshape.addTorus(radius=0.20, tubeRadius=0.032), ZLOTO_STARE)
    pas.setPosition([0, 1.00, 0])
    pas.setEuler([0, 90, 0])

    # Tors, ramiona i klasyczna szarfa
    tors_d = _marmur(vizshape.addSphere(radius=0.20), MARMUR_JASNY)
    tors_d.setScale([1.05, 0.96, 0.78]); tors_d.setPosition([0, 1.12, 0])
    tors_g = _marmur(vizshape.addSphere(radius=0.23), MARMUR_JASNY)
    tors_g.setScale([1.14, 1.02, 0.78]); tors_g.setPosition([0, 1.33, 0.01])

    szarfa = _marmur(vizshape.addBox(size=[0.11, 0.56, 0.05]), BRAZ_PATYNA)
    szarfa.setPosition([0.0, 1.24, 0.17])
    szarfa.setEuler([0, 0, -34])

    bark = _marmur(vizshape.addSphere(radius=0.14), MARMUR_JASNY)
    bark.setScale([2.1, 0.75, 0.85]); bark.setPosition([0, 1.44, 0])

    # Szyja, glowa, upiete wlosy i zlocony wieniec laurowy
    szyja = _marmur(vizshape.addCylinder(height=0.18, radius=0.075), MARMUR_JASNY)
    szyja.setPosition([0, 1.56, 0.01])
    glowa_r = _marmur(vizshape.addSphere(radius=0.135), MARMUR_JASNY)
    glowa_r.setScale([0.88, 1.08, 0.96]); glowa_r.setPosition([0, 1.73, 0.02])
    wlosy_r = _marmur(vizshape.addSphere(radius=0.138), MARMUR_CIEN)
    wlosy_r.setScale([0.92, 0.85, 0.98]); wlosy_r.setPosition([0, 1.79, -0.02])
    kok = _marmur(vizshape.addSphere(radius=0.078), MARMUR_CIEN)
    kok.setPosition([0, 1.74, -0.12])
    wieniec = _marmur(vizshape.addTorus(radius=0.122, tubeRadius=0.019), ZLOTO_STARE)
    wieniec.setPosition([0, 1.81, 0.01])
    wieniec.setEuler([0, 72, 0])

    # Prawa reka uniesiona ku gorze z brazowa pochodnia i plomieniem
    ram_p = _marmur(vizshape.addCylinder(height=0.34, radius=0.062), MARMUR_JASNY)
    ram_p.setPosition([-0.34, 1.56, 0.05]); ram_p.setEuler([15, 0, -48])
    prze_p = _marmur(vizshape.addCylinder(height=0.34, radius=0.052), MARMUR_JASNY)
    prze_p.setPosition([-0.49, 1.82, 0.12]); prze_p.setEuler([10, 0, -14])
    dlon_p = _marmur(vizshape.addSphere(radius=0.052), MARMUR_JASNY)
    dlon_p.setPosition([-0.52, 1.99, 0.14])

    poch_trzon = _marmur(vizshape.addCylinder(height=0.44, radius=0.028), BRAZ_PATYNA)
    poch_trzon.setPosition([-0.53, 2.09, 0.15]); poch_trzon.setEuler([0, 0, -8])
    poch_kielich = _marmur(vizshape.addCylinder(height=0.10, radius=0.075), ZLOTO_STARE)
    poch_kielich.setPosition([-0.55, 2.30, 0.15])
    plomien1 = _marmur(vizshape.addSphere(radius=0.08), (0.98, 0.78, 0.28))
    plomien1.setScale([0.85, 1.55, 0.85]); plomien1.setPosition([-0.55, 2.42, 0.15])

    # Lewa reka trzymajaca antyczna brazowa lire
    ram_l = _marmur(vizshape.addCylinder(height=0.32, radius=0.060), MARMUR_JASNY)
    ram_l.setPosition([0.33, 1.32, 0.04]); ram_l.setEuler([10, 0, 34])
    prze_l = _marmur(vizshape.addCylinder(height=0.28, radius=0.050), MARMUR_JASNY)
    prze_l.setPosition([0.38, 1.22, 0.18]); prze_l.setEuler([68, 0, 8])
    dlon_l = _marmur(vizshape.addSphere(radius=0.050), MARMUR_JASNY)
    dlon_l.setPosition([0.38, 1.22, 0.29])

    lira_baza = _marmur(vizshape.addBox(size=[0.22, 0.08, 0.07]), BRAZ_PATYNA)
    lira_baza.setPosition([0.38, 1.25, 0.30])
    for lx_s in (-0.11, 0.11):
        ramie_lr = _marmur(vizshape.addCylinder(height=0.34, radius=0.022), BRAZ_PATYNA)
        ramie_lr.setPosition([0.38 + lx_s, 1.43, 0.30])
        ramie_lr.setEuler([0, 0, -14 if lx_s < 0 else 14])
    lira_gora = _marmur(vizshape.addBox(size=[0.30, 0.036, 0.04]), ZLOTO_STARE)
    lira_gora.setPosition([0.38, 1.60, 0.30])
    for sx_st in (-0.06, -0.02, 0.02, 0.06):
        struna = _marmur(vizshape.addCylinder(height=0.32, radius=0.006), ZLOTO_STARE)
        struna.setPosition([0.38 + sx_st, 1.43, 0.30])

    # Rzezbione klasyczne skrzydla za plecami
    for strona in (-1, 1):
        for i_p in range(5):
            ang_p = 18.0 + i_p * 11.0
            dl_p = 0.72 - i_p * 0.09
            pioro = _marmur(vizshape.addBox(size=[0.11, dl_p, 0.045]), MARMUR_JASNY if i_p % 2 == 0 else MARMUR_CIEN)
            pioro.setPosition([
                strona * (0.18 + i_p * 0.075),
                1.56 - i_p * 0.11,
                -0.20 - i_p * 0.03,
            ])
            pioro.setEuler([strona * -22, -26, strona * -ang_p])

# 4 klasyczne wazy antyczne z kwiatami w naroznikach placu
def dodaj_waze_z_kwiatami(wx, wz):
    y0 = 0.16
    stopa = vizshape.addCylinder(height=0.36, radius=0.22)
    stopa.setPosition([wx, y0 + 0.18, wz]); stopa.color(KAMIEN_BAZA)
    misa1 = vizshape.addCylinder(height=0.26, radius=0.14)
    misa1.setPosition([wx, y0 + 0.49, wz]); misa1.color(MARMUR_CIEN)
    misa2 = vizshape.addSphere(radius=0.30)
    misa2.setScale([1.0, 0.56, 1.0]); misa2.setPosition([wx, y0 + 0.70, wz]); misa2.color(MARMUR_JASNY)
    obrecz = vizshape.addTorus(radius=0.28, tubeRadius=0.035)
    obrecz.setPosition([wx, y0 + 0.80, wz]); obrecz.setEuler([0, 90, 0]); obrecz.color(KAMIEN_BAZA)
    for k_ang in range(0, 360, 60):
        rk = math.radians(k_ang)
        lisc = vizshape.addSphere(radius=0.13)
        lisc.setScale([1.1, 0.6, 1.1])
        lisc.setPosition([wx + math.cos(rk) * 0.16, y0 + 0.87, wz + math.sin(rk) * 0.16])
        lisc.color(0.18, 0.44, 0.18)
        kw = vizshape.addSphere(radius=0.075)
        kw.setPosition([wx + math.cos(rk) * 0.14, y0 + 0.96, wz + math.sin(rk) * 0.14])
        kw.color(0.92, 0.28, 0.34) if k_ang % 120 == 0 else kw.color(0.98, 0.94, 0.88)
    srodek_kw = vizshape.addSphere(radius=0.095)
    srodek_kw.setPosition([wx, y0 + 1.02, wz]); srodek_kw.color(0.96, 0.78, 0.26)
    dodaj_kolizje_okrag(wx, wz, 0.38)

for ux, uz in [(-3.35, -3.35), (-3.35, 3.35), (3.35, -3.35), (3.35, 3.35)]:
    dodaj_waze_z_kwiatami(ux, uz)

# 6. Dwa drewniane mostki (polnocny i poludniowy)
for bz in (-15.0, 15.0):
    podest = vizshape.addBox(size=[6.0, 0.16, 3.2])
    podest.setPosition([0, 0.06, bz])
    if not naloz_teksture(podest, 'assets/drewno.jpg', 3, 2):
        podest.color(0.45, 0.29, 0.16)
    for side in (-1, 1):
        stopien = vizshape.addBox(size=[0.52, 0.07, 3.2])
        stopien.setPosition([side * 3.25, 0.035, bz])
        stopien.color(0.40, 0.25, 0.14)
    for rside in (-1, 1):
        rz = bz + rside * 1.50
        porecz = vizshape.addBox(size=[6.2, 0.10, 0.14])
        porecz.setPosition([0, 0.96, rz]); porecz.color(0.42, 0.26, 0.14)
        srodkowa = vizshape.addBox(size=[6.0, 0.07, 0.08])
        srodkowa.setPosition([0, 0.56, rz]); srodkowa.color(0.38, 0.23, 0.12)
        for bx in (-2.9, -1.0, 1.0, 2.9):
            sl = vizshape.addBox(size=[0.14, 0.96, 0.14])
            sl.setPosition([bx, 0.54, rz]); sl.color(0.34, 0.20, 0.11)
        dodaj_kolizje_box(-3.15, 3.15, rz - 0.14, rz + 0.14)

# 7. Budowle: Pawilon galerii (solidny) + Altana (filary)
pw_x, pw_z = -14.5, 9.5
sciany = vizshape.addBox(size=[5.2, 3.1, 4.0])
sciany.setPosition([pw_x, 1.55, pw_z]); sciany.color(0.88, 0.84, 0.74)
cok_p = vizshape.addBox(size=[5.4, 0.35, 4.2])
cok_p.setPosition([pw_x, 0.175, pw_z]); cok_p.color(0.48, 0.46, 0.43)
dach1 = vizshape.addBox(size=[5.8, 0.16, 2.6])
dach1.setPosition([pw_x, 3.55, pw_z - 1.05]); dach1.setEuler([0, 26, 0]); dach1.color(0.44, 0.20, 0.16)
dach2 = vizshape.addBox(size=[5.8, 0.16, 2.6])
dach2.setPosition([pw_x, 3.55, pw_z + 1.05]); dach2.setEuler([0, -26, 0]); dach2.color(0.40, 0.18, 0.14)
drzwi = vizshape.addBox(size=[0.12, 2.15, 1.25])
drzwi.setPosition([pw_x + 2.61, 1.08, pw_z]); drzwi.color(0.32, 0.20, 0.11)
for wz_off in (-1.2, 1.2):
    okno = vizshape.addBox(size=[0.10, 1.15, 0.90])
    okno.setPosition([pw_x + 2.61, 1.75, pw_z + wz_off]); okno.color(0.62, 0.80, 0.92)
dodaj_kolizje_box(pw_x - 2.75, pw_x + 2.75, pw_z - 2.15, pw_z + 2.15)

al_x, al_z = 14.5, 0.0
al_pod = vizshape.addBox(size=[4.8, 0.12, 4.8])
al_pod.setPosition([al_x, 0.06, al_z]); al_pod.color(0.62, 0.60, 0.57)
for dx in (-2.05, 2.05):
    for dz in (-2.05, 2.05):
        filar = vizshape.addBox(size=[0.28, 3.0, 0.28])
        filar.setPosition([al_x + dx, 1.62, al_z + dz]); filar.color(0.40, 0.26, 0.14)
        dodaj_kolizje_okrag(al_x + dx, al_z + dz, 0.24)
al_dach1 = vizshape.addBox(size=[5.4, 0.14, 2.9])
al_dach1.setPosition([al_x, 3.60, al_z - 1.2]); al_dach1.setEuler([0, 22, 0]); al_dach1.color(0.36, 0.22, 0.13)
al_dach2 = vizshape.addBox(size=[5.4, 0.14, 2.9])
al_dach2.setPosition([al_x, 3.60, al_z + 1.2]); al_dach2.setEuler([0, -22, 0]); al_dach2.color(0.32, 0.20, 0.12)

# 8. Lawki, latarnie, drzewa (z blokada kolizji z obrazami!)
def dodaj_lawke(x, z, yaw):
    grp = viz.addGroup()
    grp.setPosition([x, wysokosc_terenu(x, z), z])
    grp.setEuler([yaw, 0, 0])
    if wczytaj_model_dopasowany('assets/lawka.glb', 0.85, x, wysokosc_terenu(x, z), z, yaw) is None:
        siedz = vizshape.addBox(size=[1.65, 0.07, 0.50])
        siedz.setParent(grp); siedz.setPosition([0, 0.45, 0]); siedz.color(0.46, 0.29, 0.15)
        oparc = vizshape.addBox(size=[1.65, 0.40, 0.07])
        oparc.setParent(grp); oparc.setPosition([0, 0.72, -0.22]); oparc.setEuler([0, -10, 0]); oparc.color(0.42, 0.26, 0.13)
        for lx in (-0.68, 0.68):
            for lz in (-0.18, 0.18):
                noga = vizshape.addBox(size=[0.08, 0.44, 0.08])
                noga.setParent(grp); noga.setPosition([lx, 0.22, lz]); noga.color(0.18, 0.20, 0.22)
    rad = math.radians(yaw)
    if abs(math.cos(rad)) > 0.7:
        dodaj_kolizje_box(x - 0.85, x + 0.85, z - 0.35, z + 0.35)
    else:
        dodaj_kolizje_box(x - 0.35, x + 0.35, z - 0.85, z + 0.85)

for lx, lz, lyaw in [
    (-9.5, -7.5, 90), (-9.5, 6.5, 90),
    (9.5, -8.5, -90), (9.5, 9.0, -90),
    (16.05, 0.0, -90),
]:
    dodaj_lawke(lx, lz, lyaw)

def dodaj_latarnie(x, z):
    slup = vizshape.addCylinder(height=3.0, radius=0.06)
    slup.setPosition([x, 1.5, z]); slup.color(0.16, 0.18, 0.20)
    klosz = vizshape.addSphere(radius=0.20)
    klosz.setPosition([x, 3.12, z]); klosz.color(1.0, 0.94, 0.70)
    daszek = vizshape.addCylinder(height=0.10, radius=0.26)
    daszek.setPosition([x, 3.32, z]); daszek.color(0.14, 0.16, 0.18)
    dodaj_kolizje_okrag(x, z, 0.18)

for fx, fz in [(-5.8, -2.2), (-5.8, 2.2), (5.8, -2.2), (5.8, 2.2), (-5.8, 12.8), (5.8, 12.8), (-5.8, -12.8), (5.8, -12.8)]:
    dodaj_latarnie(fx, fz)

def dodaj_drzewo(x, z, skala=1.0, iglaste=False, kolizja=True, yaw=0):
    # Twarda blokada: zadne drzewo nie moze stanac blizej niz 4.5 m od sztalugi
    for ex, ez, _, _, _, _ in OBRAZY_DANE:
        if math.hypot(x - ex, z - ez) < 4.5:
            print('[INFO] Pominieto drzewo blisko obrazu:', x, z)
            return

    sciezka = 'assets/sosna.glb' if iglaste else 'assets/drzewo.glb'
    if wczytaj_model_dopasowany(sciezka, 5.2 * skala, x, 0.0, z, yaw) is None:
        if iglaste:
            pien = vizshape.addCylinder(height=2.2 * skala, radius=0.18 * skala)
            pien.setPosition([x, 1.1 * skala, z]); pien.color(0.32, 0.20, 0.12)
            for ty, tr, col in [
                (2.2, 1.45, (0.12, 0.30, 0.16)),
                (3.1, 1.18, (0.14, 0.35, 0.18)),
                (3.9, 0.88, (0.16, 0.39, 0.20)),
                (4.6, 0.56, (0.18, 0.43, 0.22)),
            ]:
                warstwa = vizshape.addSphere(radius=tr * skala)
                warstwa.setScale([1.0, 0.58, 1.0])
                warstwa.setPosition([x, ty * skala, z]); warstwa.color(col)
        else:
            pien = vizshape.addCylinder(height=2.8 * skala, radius=0.20 * skala)
            pien.setPosition([x, 1.4 * skala, z]); pien.color(0.36, 0.24, 0.14)
            for bx, bz, rot_z in [(-0.4, 0.1, 30), (0.4, -0.1, -30)]:
                gal = vizshape.addCylinder(height=1.2 * skala, radius=0.08 * skala)
                gal.setPosition([x + bx * skala, 2.35 * skala, z + bz * skala])
                gal.setEuler([0, 0, rot_z]); gal.color(0.34, 0.22, 0.13)
            for dx, dy, dz, r, col in [
                (0.0, 3.2, 0.0, 1.30, (0.17, 0.41, 0.17)),
                (-0.78, 2.9, 0.40, 0.95, (0.21, 0.47, 0.19)),
                (0.75, 2.95, -0.35, 0.92, (0.14, 0.35, 0.15)),
                (0.25, 3.85, 0.30, 0.88, (0.24, 0.52, 0.22)),
                (-0.40, 3.65, -0.45, 0.82, (0.18, 0.43, 0.18)),
                (0.0, 4.35, 0.0, 0.72, (0.26, 0.54, 0.23)),
            ]:
                k = vizshape.addSphere(radius=r * skala)
                k.setScale([1.05, 0.86, 1.0])
                k.setPosition([x + dx * skala, dy * skala, z + dz * skala]); k.color(col)
    if kolizja:
        dodaj_kolizje_okrag(x, z, 0.36 * skala)

# Wszystkie drzewa odsunięte daleko od sztalug i promenad
drzewa_park = [
    (-12.5, -5.5, 1.05, False), (-16.2, -10.5, 1.25, True), (-11.8, -11.8, 0.95, False),
    (-18.2, -4.0, 1.20, False), (-18.2, 4.2, 1.15, True), (-11.8, 18.8, 1.10, False),
    (-18.5, 17.8, 1.28, True), (-17.5, -19.0, 1.22, False), (-11.5, -18.8, 1.05, True),
    (-4.8, 18.8, 1.00, False), (-4.8, -18.8, 1.02, True),
    (12.6, -6.5, 1.05, False), (16.8, -10.5, 1.22, True), (18.2, -5.5, 1.12, False),
    (12.8, 6.8, 1.15, False), (17.2, 10.2, 1.25, True), (18.5, 18.2, 1.26, False),
    (11.6, 18.8, 1.05, True), (17.2, -19.0, 1.20, False), (11.8, -18.8, 1.05, False),
    (4.8, 18.8, 1.02, True), (4.8, -18.8, 1.00, False),
]
for idx, (dx, dz, ds, dig) in enumerate(drzewa_park):
    dodaj_drzewo(dx, dz, ds, dig, True, (idx * 67) % 360)

for idx, (dx, dz) in enumerate([
    (-26, -18), (-28, -4), (-26, 12), (-25, 25), (-12, 27), (10, 28),
    (26, 22), (28, 6), (26, -10), (27, -24), (10, -28), (-12, -27),
]):
    dodaj_drzewo(dx, dz, 1.35 + (idx % 3) * 0.2, idx % 2 == 0, False, (idx * 43) % 360)

# --- 9. Kwiaty, krzewy ozdobne, paprocie, trzciny, lilie wodne ---
rng_nat = random.Random(36206)

def dodaj_rabate(cx, cz, promien_x, promien_z, ile, paleta):
    # Ziemia rabaty
    gleba = vizshape.addCylinder(height=0.05, radius=1.0)
    gleba.setScale([promien_x, 1.0, promien_z])
    gleba.setPosition([cx, 0.02, cz]); gleba.color(0.28, 0.20, 0.14)
    for _ in range(ile):
        ang = rng_nat.uniform(0, math.pi * 2)
        rad = math.sqrt(rng_nat.uniform(0.05, 0.90))
        fx = cx + math.cos(ang) * promien_x * rad
        fz = cz + math.sin(ang) * promien_z * rad
        wys = rng_nat.uniform(0.22, 0.42)
        # Kepa lisci
        lisc = vizshape.addSphere(radius=rng_nat.uniform(0.08, 0.13))
        lisc.setScale([1.2, 0.55, 1.2])
        lisc.setPosition([fx, 0.07, fz])
        lisc.color(rng_nat.uniform(0.14, 0.22), rng_nat.uniform(0.38, 0.52), rng_nat.uniform(0.14, 0.22))
        # Lodyga i kolorowy kwiat
        lodyga = vizshape.addCylinder(height=wys, radius=0.012)
        lodyga.setPosition([fx, 0.04 + wys * 0.5, fz]); lodyga.color(0.20, 0.46, 0.18)
        k_col = rng_nat.choice(paleta)
        glowka = vizshape.addSphere(radius=rng_nat.uniform(0.048, 0.075))
        glowka.setScale([1.15, 0.72, 1.15])
        glowka.setPosition([fx, 0.06 + wys, fz]); glowka.color(k_col)

pal_tulipany = [(0.92, 0.24, 0.26), (0.98, 0.80, 0.20), (0.96, 0.46, 0.30), (0.96, 0.94, 0.90)]
pal_lawenda  = [(0.56, 0.38, 0.82), (0.68, 0.50, 0.92), (0.46, 0.30, 0.72)]
pal_ogrod    = [(0.96, 0.52, 0.68), (0.98, 0.96, 0.92), (0.58, 0.74, 0.96), (0.98, 0.86, 0.32)]

for r_dane in [
    (-10.4, -2.9, 1.35, 0.85, 16, pal_tulipany),
    (-10.4,  2.9, 1.35, 0.85, 16, pal_ogrod),
    ( 10.4, -2.9, 1.35, 0.85, 16, pal_lawenda),
    ( 10.4,  2.9, 1.35, 0.85, 16, pal_tulipany),
    (-11.4,  7.4, 1.10, 0.65, 12, pal_lawenda),
    (-11.4, 11.6, 1.10, 0.65, 12, pal_ogrod),
    (-14.5,  6.7, 1.90, 0.65, 16, pal_tulipany),
    ( 12.2, -3.1, 1.30, 0.70, 14, pal_ogrod),
    ( 12.2,  3.1, 1.30, 0.70, 14, pal_lawenda),
    ( -3.4, -5.6, 0.78, 1.25, 12, pal_ogrod),
    (  3.4, -5.6, 0.78, 1.25, 12, pal_lawenda),
    ( -3.4,  5.6, 0.78, 1.25, 12, pal_tulipany),
    (  3.4,  5.6, 0.78, 1.25, 12, pal_ogrod),
]:
    dodaj_rabate(*r_dane)

def dodaj_krzew(cx, cz, skala=1.0, kwiaty_col=None):
    for dx, dy, dz, r, g_col in [
        (0.0, 0.42, 0.0, 0.56, (0.14, 0.36, 0.16)),
        (-0.32, 0.34, 0.18, 0.42, (0.18, 0.44, 0.19)),
        (0.30, 0.35, -0.18, 0.40, (0.12, 0.32, 0.14)),
        (0.05, 0.66, 0.08, 0.34, (0.21, 0.48, 0.21)),
    ]:
        kula = vizshape.addSphere(radius=r * skala)
        kula.setScale([1.1, 0.85, 1.0])
        kula.setPosition([cx + dx * skala, dy * skala, cz + dz * skala]); kula.color(g_col)
    if kwiaty_col is not None:
        for _ in range(7):
            a = rng_nat.uniform(0, 6.28)
            bk = vizshape.addSphere(radius=0.055 * skala)
            bk.setPosition([cx + math.cos(a) * 0.42 * skala, rng_nat.uniform(0.45, 0.78) * skala, cz + math.sin(a) * 0.40 * skala])
            bk.color(kwiaty_col)

for kx, kz, ks, kcol in [
    (-19.5, -15.5, 1.15, (0.94, 0.62, 0.74)), (-19.5, -12.0, 0.95, None),
    (-19.5,  12.5, 1.10, (0.76, 0.58, 0.94)), (-19.5,  15.5, 1.05, (0.96, 0.94, 0.90)),
    ( 19.5, -14.5, 1.12, (0.96, 0.86, 0.36)), ( 19.5, -11.5, 0.95, None),
    ( 19.5,  11.8, 1.10, (0.94, 0.58, 0.66)), ( 19.5,  14.8, 1.05, None),
    (-11.2, -13.1, 0.90, (0.95, 0.94, 0.90)), ( 11.2, -13.1, 0.90, (0.94, 0.62, 0.74)),
    (-11.2,  17.2, 0.95, (0.78, 0.58, 0.92)), ( 11.2,  17.2, 0.95, None),
    (-17.8,   9.5, 1.10, (0.96, 0.56, 0.68)), ( 17.6,   2.9, 0.92, (0.95, 0.94, 0.90)),
    ( 17.6,  -2.9, 0.92, (0.96, 0.82, 0.34)),
]:
    dodaj_krzew(kx, kz, ks, kcol)

# Kamienie wzdluz brzegow rzeki, paprocie i trzciny z palkami wodnymi
def dodaj_paproc(px_f, pz_f, skala=1.0):
    for a_deg in range(0, 360, 60):
        rad_a = math.radians(a_deg)
        lisc = vizshape.addBox(size=[0.11 * skala, 0.02, 0.55 * skala])
        lisc.setPosition([px_f + math.sin(rad_a) * 0.24 * skala, 0.14 * skala, pz_f + math.cos(rad_a) * 0.24 * skala])
        lisc.setEuler([a_deg, 26, 0])
        lisc.color(0.18, 0.48, 0.18)

def dodaj_trzcinowisko(tx, tz):
    for _ in range(6):
        ox = rng_nat.uniform(-0.22, 0.22)
        oz = rng_nat.uniform(-0.28, 0.28)
        th = rng_nat.uniform(0.62, 0.98)
        zdzblo = vizshape.addCylinder(height=th, radius=0.015)
        zdzblo.setPosition([tx + ox, th * 0.5 - 0.02, tz + oz])
        zdzblo.setEuler([rng_nat.uniform(-12, 12), rng_nat.uniform(-10, 10), 0])
        zdzblo.color(0.28, 0.48, 0.20)
        if rng_nat.random() < 0.55:
            palka = vizshape.addCylinder(height=0.14, radius=0.028)
            palka.setPosition([tx + ox, th - 0.10, tz + oz])
            palka.color(0.32, 0.18, 0.10)

for i in range(34):
    z_k = -19.5 + i * 1.18
    if abs(z_k) < 4.5 or abs(abs(z_k) - 15.0) < 2.2:
        continue
    for side in (-1, 1):
        kx = side * (2.68 + math.sin(i * 2.1 + side) * 0.16)
        if wczytaj_model_dopasowany('assets/kamien.glb', 0.42 + (i % 3) * 0.14, kx, -0.02, z_k, (i * 59) % 360) is None:
            kam = vizshape.addSphere(radius=0.22 + (i % 3) * 0.06)
            kam.setScale([1.25, 0.52, 1.0])
            kam.setPosition([kx, 0.07, z_k])
            sz = 0.43 + (i % 4) * 0.04
            kam.color(sz, sz, sz * 1.04)
        if i % 3 == 0:
            dodaj_paproc(kx + side * 0.38, z_k, 0.85)
        if i % 4 == 1:
            dodaj_trzcinowisko(side * 2.44, z_k)

# Paprocie pod drzewami w parku
for dx, dz, ds, _ in drzewa_park[:12]:
    dodaj_paproc(dx + 0.65, dz + 0.45, 0.95)

# Lilie wodne (nenufary) na spokojniejszych brzegach rzeki
for lx, lz in [(-1.55, -8.0), (-1.40, -7.4), (-1.62, -6.9), (1.52, 7.6), (1.38, 8.2), (1.60, 8.7),
               (-1.50, 10.5), (-1.35, 11.1), (1.48, -10.8), (1.36, -11.4)]:
    lisc_w = vizshape.addCylinder(height=0.015, radius=rng_nat.uniform(0.18, 0.28))
    lisc_w.setPosition([lx, -0.042, lz]); lisc_w.color(0.16, 0.44, 0.22)
    if rng_nat.random() < 0.65:
        kw_w = vizshape.addSphere(radius=0.065)
        kw_w.setScale([1.15, 0.62, 1.15])
        kw_w.setPosition([lx, -0.012, lz])
        kw_w.color(0.98, 0.82, 0.88) if rng_nat.random() < 0.5 else kw_w.color(0.98, 0.98, 0.94)

# --- 10. Wystawa 6 malarskich obrazow na eleganckich sztalugach ---
print('[ART] Przygotowywanie 6 obrazow galerii...')
for ex, ez, tx, tz, plik_zewn, nr_obr in OBRAZY_DANE:
    grp = viz.addGroup()
    grp.setPosition([ex, 0.0, ez])
    grp.lookAt([tx, 0.0, tz])

    # Dwie przednie nogi, tylna podpora i polka
    for nx in (-0.46, 0.46):
        noga = vizshape.addBox(size=[0.07, 1.32, 0.07])
        noga.setParent(grp); noga.setPosition([nx, 0.66, -0.02]); noga.color(0.35, 0.22, 0.12)
    podpora = vizshape.addBox(size=[0.07, 1.72, 0.07])
    podpora.setParent(grp); podpora.setPosition([0, 0.80, -0.36]); podpora.setEuler([0, 22, 0]); podpora.color(0.30, 0.19, 0.10)
    uchwyt_top = vizshape.addBox(size=[0.11, 0.26, 0.08])
    uchwyt_top.setParent(grp); uchwyt_top.setPosition([0, 2.26, -0.03]); uchwyt_top.color(0.35, 0.22, 0.12)
    polka = vizshape.addBox(size=[1.50, 0.08, 0.20])
    polka.setParent(grp); polka.setPosition([0, 1.21, 0.04]); polka.color(0.42, 0.26, 0.14)

    # Ciemna drewniana rama + zlocona wkladka wewnetrzna
    rama_zewn = vizshape.addBox(size=[1.46, 1.04, 0.06])
    rama_zewn.setParent(grp); rama_zewn.setPosition([0, 1.75, -0.01]); rama_zewn.color(0.28, 0.17, 0.10)
    rama_zlota = vizshape.addBox(size=[1.34, 0.92, 0.04])
    rama_zlota.setParent(grp); rama_zlota.setPosition([0, 1.75, 0.015]); rama_zlota.color(0.76, 0.62, 0.30)

    # Plotno z wlasnym plikiem z assets/ albo wygenerowanym obrazem PNG
    plotno = vizshape.addBox(size=[1.26, 0.84, 0.02])
    plotno.setParent(grp); plotno.setPosition([0, 1.75, 0.038])
    sciezka_obr = plik_zewn if os.path.exists(plik_zewn) else przygotuj_obraz_png(nr_obr)
    try:
        tex_o = viz.addTexture(sciezka_obr)
        plotno.texture(tex_o)
        plotno.color(1, 1, 1)
        plotno.disable(viz.LIGHTING)  # rowne, zywe kolory niezaleznie od strony swiatla
    except Exception as err:
        print('[WARN] Blad ladowania obrazu:', sciezka_obr, err)
        plotno.color(0.85, 0.82, 0.72)

    # Mala mosiezna tabliczka pod obrazem
    tab = vizshape.addBox(size=[0.28, 0.055, 0.015])
    tab.setParent(grp); tab.setPosition([0, 1.21, 0.148]); tab.color(0.82, 0.68, 0.34)

    dodaj_kolizje_okrag(ex, ez, 0.76)

# 11. Zewnetrzne ogrodzenie parku (x, z = +-22.0)
for coord in (-22.0, 22.0):
    pl1 = vizshape.addBox(size=[44.2, 0.12, 0.12])
    pl1.setPosition([0, 0.85, coord]); pl1.color(0.36, 0.24, 0.14)
    pl2 = vizshape.addBox(size=[44.2, 0.12, 0.12])
    pl2.setPosition([0, 0.45, coord]); pl2.color(0.36, 0.24, 0.14)
    pb1 = vizshape.addBox(size=[0.12, 0.12, 44.2])
    pb1.setPosition([coord, 0.85, 0]); pb1.color(0.36, 0.24, 0.14)
    pb2 = vizshape.addBox(size=[0.12, 0.12, 44.2])
    pb2.setPosition([coord, 0.45, 0]); pb2.color(0.36, 0.24, 0.14)

for pos_s in range(-22, 23, 4):
    for side in (-22.0, 22.0):
        s1 = vizshape.addBox(size=[0.20, 1.15, 0.20])
        s1.setPosition([pos_s, 0.57, side]); s1.color(0.30, 0.19, 0.11)
        s2 = vizshape.addBox(size=[0.20, 1.15, 0.20])
        s2.setPosition([side, 0.57, pos_s]); s2.color(0.30, 0.19, 0.11)

# 12. Postac gracza (widoczna w TPP po wcisnieciu V)
postac_root = viz.addGroup()
noga_l_pivot = viz.addGroup(); noga_l_pivot.setParent(postac_root); noga_l_pivot.setPosition([-0.12, 0.82, 0])
noga_p_pivot = viz.addGroup(); noga_p_pivot.setParent(postac_root); noga_p_pivot.setPosition([ 0.12, 0.82, 0])
reka_l_pivot = viz.addGroup(); reka_l_pivot.setParent(postac_root); reka_l_pivot.setPosition([-0.28, 1.38, 0])
reka_p_pivot = viz.addGroup(); reka_p_pivot.setParent(postac_root); reka_p_pivot.setPosition([ 0.28, 1.38, 0])

model_postaci = wczytaj_model_dopasowany('assets/postac.glb', 1.75, 0, 0, 0, 0)
if model_postaci is not None:
    model_postaci.setParent(postac_root)
else:
    for piv, col, sz, oy in [
        (noga_l_pivot, (0.20, 0.28, 0.42), [0.16, 0.80, 0.18], -0.40),
        (noga_p_pivot, (0.20, 0.28, 0.42), [0.16, 0.80, 0.18], -0.40),
        (reka_l_pivot, (0.26, 0.52, 0.48), [0.13, 0.62, 0.13], -0.28),
        (reka_p_pivot, (0.26, 0.52, 0.48), [0.13, 0.62, 0.13], -0.28),
    ]:
        cz = vizshape.addBox(size=sz)
        cz.setParent(piv); cz.setPosition([0, oy, 0]); cz.color(col)
    tulow = vizshape.addBox(size=[0.42, 0.62, 0.24])
    tulow.setParent(postac_root); tulow.setPosition([0, 1.13, 0]); tulow.color(0.26, 0.52, 0.48)
    glowa = vizshape.addSphere(radius=0.17)
    glowa.setParent(postac_root); glowa.setPosition([0, 1.62, 0]); glowa.color(0.92, 0.78, 0.66)
    wlosy = vizshape.addSphere(radius=0.175)
    wlosy.setParent(postac_root); wlosy.setPosition([0, 1.68, -0.02])
    wlosy.setScale([1.0, 0.78, 1.0]); wlosy.color(0.24, 0.16, 0.11)

postac_root.visible(viz.OFF)

# 13. Dzwiek spiewajacych ptakow (assets/ptaki.wav lub generator tymczasowy)
def wygeneruj_spiew_ptakow(sciezka_out):
    sr = 16000
    czas_s = 12.0
    n = int(sr * czas_s)
    buf = [0.0] * n
    rng = random.Random(42)

    def dodaj_nute(t0, dur, f1, f2, amp):
        i0 = int(t0 * sr)
        m = int(dur * sr)
        if i0 + m >= n:
            return
        phase = 0.0
        for k in range(m):
            u = k / float(m)
            env = math.sin(math.pi * u) ** 1.4
            freq = f1 + (f2 - f1) * u + math.sin(2.0 * math.pi * 12.0 * u) * 35.0
            phase += 2.0 * math.pi * freq / sr
            buf[i0 + k] += (math.sin(phase) + 0.12 * math.sin(2.0 * phase)) * env * amp

    t = 0.4
    while t < czas_s - 1.2:
        typ = rng.choice([0, 1, 2])
        if typ == 0:
            dodaj_nute(t, 0.13, 2700, 3450, 0.22)
            dodaj_nute(t + 0.18, 0.15, 3200, 2500, 0.20)
        elif typ == 1:
            for j in range(3):
                dodaj_nute(t + j * 0.16, 0.11, 2900 + j * 220, 3600 + j * 150, 0.16)
        else:
            dodaj_nute(t, 0.22, 2300, 2950, 0.18)
            dodaj_nute(t + 0.29, 0.26, 2150, 1950, 0.15)
        t += rng.uniform(1.0, 2.2)

    with wave.open(sciezka_out, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = [max(-32767, min(32767, int(s * 24000))) for s in buf]
        wf.writeframes(struct.pack('<' + 'h' * len(frames), *frames))

audio_ptaki = None
audio_wlaczone = True
try:
    sciezka_ptaki = None
    for kandydat in ('assets/ptaki.wav', 'assets/ptaki.mp3'):
        if os.path.exists(kandydat):
            sciezka_ptaki = kandydat
            break
    if sciezka_ptaki is None:
        sciezka_ptaki = os.path.join(tempfile.gettempdir(), 'xr_park_ptaki_temp.wav')
        if not os.path.exists(sciezka_ptaki):
            wygeneruj_spiew_ptakow(sciezka_ptaki)
    audio_ptaki = viz.addAudio(sciezka_ptaki)
    audio_ptaki.loop(viz.ON)
    audio_ptaki.volume(0.32)
    audio_ptaki.play()
except Exception as err:
    print('[WARN] Audio ptakow niedostepne:', err)

try:
    for kandydat_w in ('assets/woda.wav', 'assets/woda.mp3'):
        if os.path.exists(kandydat_w):
            kotwica_wody = viz.addGroup()
            kotwica_wody.setPosition([0, 0.2, 0])
            dzwiek_wody = kotwica_wody.playsound(kandydat_w, viz.LOOP)
            dzwiek_wody.minmax(3.0, 22.0)
            dzwiek_wody.volume(0.45)
            break
except Exception as err:
    print('[WARN] Audio wody niedostepne:', err)

# 14. Stan gracza, kamera FPP/TPP i sterowanie mysza
px, pz = START_X, START_Z
py = wysokosc_terenu(px, pz)
player_yaw = START_YAW
player_pitch = START_PITCH
tryb_fpp = True
mysz_zablokowana = False
faza_kroku = 0.0
przesuniecie_wody = 0.0

hud_shadow = viz.addText('', parent=viz.ORTHO)
hud_shadow.setPosition([17, 15, 0]); hud_shadow.fontSize(14); hud_shadow.color(0.05, 0.08, 0.10)
hud_text = viz.addText('', parent=viz.ORTHO)
hud_text.setPosition([16, 16, 0]); hud_text.fontSize(14); hud_text.color(1.0, 1.0, 1.0)

def odswiez_hud():
    t_cam = 'FPP' if tryb_fpp else 'TPP'
    t_snd = 'ON' if audio_wlaczone else 'OFF'
    t_msg = 'WASD: ruch | Shift: bieg | TAB/LPM: mysz | V: %s | M: dzwiek %s | R: start | ESC: wyjscie' % (t_cam, t_snd)
    hud_text.message(t_msg)
    hud_shadow.message(t_msg)

def przelacz_kamere():
    global tryb_fpp
    tryb_fpp = not tryb_fpp
    postac_root.visible(viz.OFF if tryb_fpp else viz.ON)
    odswiez_hud()

def przelacz_mysz():
    global mysz_zablokowana
    mysz_zablokowana = not mysz_zablokowana
    viz.mouse.setTrap(viz.ON if mysz_zablokowana else viz.OFF)
    viz.mouse.setVisible(viz.OFF if mysz_zablokowana else viz.ON)

def przelacz_dzwiek():
    global audio_wlaczone
    audio_wlaczone = not audio_wlaczone
    if audio_ptaki is not None:
        if audio_wlaczone:
            audio_ptaki.play()
        else:
            audio_ptaki.pause()
    odswiez_hud()

def reset_start():
    global px, pz, py, player_yaw, player_pitch
    px, pz = START_X, START_Z
    py = wysokosc_terenu(px, pz)
    player_yaw = START_YAW
    player_pitch = START_PITCH

def obsluga_myszy(e):
    global player_yaw, player_pitch
    if mysz_zablokowana or viz.mouse.getState() & viz.MOUSEBUTTON_LEFT:
        czulosc = 0.22
        player_yaw = (player_yaw + e.dx * czulosc) % 360.0
        player_pitch = max(-65.0, min(65.0, player_pitch - e.dy * czulosc))

viz.callback(viz.MOUSE_MOVE_EVENT, obsluga_myszy)
vizact.onkeydown('v', przelacz_kamere)
vizact.onkeydown('m', przelacz_dzwiek)
vizact.onkeydown('r', reset_start)
vizact.onkeydown(viz.KEY_TAB, przelacz_mysz)
odswiez_hud()

# 15. Glowna petla aktualizacji
def aktualizuj():
    global px, pz, py, player_yaw, faza_kroku, przesuniecie_wody
    dt = min(0.05, viz.elapsed())

    if ma_tex_wody:
        przesuniecie_wody = (przesuniecie_wody - 0.22 * dt) % 1.0
        mat = viz.Matrix()
        mat.postScale(2, 40, 1)
        mat.postTrans(0, przesuniecie_wody, 0)
        woda.texmat(mat)
    for fala, fx, fz, spd in fale_lista:
        pos = fala.getPosition()
        nz = pos[2] - spd * dt
        if nz < -30.0:
            nz = 30.0
        fala.setPosition([fx, -0.025, nz])

    if viz.key.isDown('q'):
        player_yaw = (player_yaw - 70.0 * dt) % 360.0
    if viz.key.isDown('e'):
        player_yaw = (player_yaw + 70.0 * dt) % 360.0

    przod = (1.0 if (viz.key.isDown('w') or viz.key.isDown(viz.KEY_UP)) else 0.0) - (1.0 if (viz.key.isDown('s') or viz.key.isDown(viz.KEY_DOWN)) else 0.0)
    bok = (1.0 if (viz.key.isDown('d') or viz.key.isDown(viz.KEY_RIGHT)) else 0.0) - (1.0 if (viz.key.isDown('a') or viz.key.isDown(viz.KEY_LEFT)) else 0.0)

    predkosc = 5.4 if viz.key.isDown(viz.KEY_SHIFT_L) else 3.2
    ruch_aktywny = (przod != 0.0 or bok != 0.0)
    if ruch_aktywny:
        dl = math.hypot(przod, bok)
        przod /= dl
        bok /= dl
        rad = math.radians(player_yaw)
        vx = (math.sin(rad) * przod + math.cos(rad) * bok) * predkosc * dt
        vz = (math.cos(rad) * przod - math.sin(rad) * bok) * predkosc * dt

        nx = px + vx
        if not kolizja_w_punkcie(nx, pz)[0]:
            px = nx
        nz = pz + vz
        if not kolizja_w_punkcie(px, nz)[0]:
            pz = nz

        faza_kroku += dt * (11.5 if viz.key.isDown(viz.KEY_SHIFT_L) else 8.0)

    py += (wysokosc_terenu(px, pz) - py) * min(1.0, 12.0 * dt)

    postac_root.setPosition([px, py, pz])
    postac_root.setEuler([player_yaw, 0, 0])
    wychyl = math.sin(faza_kroku) * 26.0 if ruch_aktywny else 0.0
    noga_l_pivot.setEuler([0, wychyl, 0])
    noga_p_pivot.setEuler([0, -wychyl, 0])
    reka_l_pivot.setEuler([0, -wychyl * 0.7, 0])
    reka_p_pivot.setEuler([0, wychyl * 0.7, 0])

    if tryb_fpp:
        bob = abs(math.sin(faza_kroku)) * 0.025 if ruch_aktywny else 0.0
        viz.MainView.setPosition([px, py + EYE_HEIGHT + bob, pz])
        viz.MainView.setEuler([player_yaw, player_pitch, 0])
    else:
        rad = math.radians(player_yaw)
        pr = math.radians(max(-20.0, min(40.0, player_pitch)))
        dyst = 3.4
        cam_x = px - math.sin(rad) * math.cos(pr) * dyst
        cam_z = pz - math.cos(rad) * math.cos(pr) * dyst
        cam_y = max(py + 0.85, py + 1.9 + math.sin(pr) * dyst)
        viz.MainView.setPosition([cam_x, cam_y, cam_z])
        viz.MainView.lookAt([px, py + 1.35, pz])

vizact.ontimer(0, aktualizuj)

# --- KONIEC PLIKU main.py ---