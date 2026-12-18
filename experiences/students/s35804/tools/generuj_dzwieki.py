# Copyright (c) 2026 Jakub Bar
# SPDX-License-Identifier: GPL-3.0-only
# Project: Leśna galeria
# Skrypt napisany z pomocą asystenta AI (Claude, Anthropic). Nie jest potrzebny do uruchomienia main.py.
# Uruchomienie (poza Vizardem): python generuj_dzwieki.py ../audio
# Wymagane biblioteki: numpy
# Generator dźwięków do projektu "Leśna galeria" (s35804).
# Oba dźwięki są syntezowane matematycznie (bez nagrań i cudzych próbek).
import sys, wave
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
rng = np.random.default_rng(7)

def save(name, x, sr):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype('<i2').tobytes()
    with wave.open(f'{OUT}/{name}', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(data)
    print('zapisano', name, len(x)/sr, 's')

def lowpass(x, cutoff, sr):
    a = np.exp(-2*np.pi*cutoff/sr)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1-a)*x[i] + a*acc; y[i] = acc
    return y

# ------------------------------------------------ dzwonek: miękki, medytacyjny
def dzwonek():
    sr = 44100; t = np.arange(int(sr*4.5))/sr
    f0 = 528.0
    x = np.zeros_like(t)
    for ratio, amp, decay in ((1.0, 1.0, 1.6), (2.0, .35, 1.1), (2.76, .28, .9), (5.40, .12, .45), (8.93, .05, .25)):
        beat = 1 + 0.12*np.sin(2*np.pi*1.3*t*ratio**0.5)   # lekkie dudnienie jak w prawdziwym dzwonku
        x += amp*np.sin(2*np.pi*f0*ratio*t) * beat * np.exp(-t/decay)
    attack = np.minimum(1, t/0.004)
    x *= attack
    x = x / np.abs(x).max() * 0.6
    fade = np.ones_like(t); n = int(sr*0.3); fade[-n:] = np.linspace(1, 0, n)
    save('dzwonek.wav', x*fade, sr)

# ------------------------------------------------ las: szum strumienia + ptaki (pętla 45 s)
def chirp(sr, dur, f_start, f_end, vib=0.0, vib_rate=0.0, harm=0.15):
    n = int(sr*dur); t = np.arange(n)/sr
    f = np.linspace(f_start, f_end, n) * (1 + vib*np.sin(2*np.pi*vib_rate*t))
    ph = 2*np.pi*np.cumsum(f)/sr
    env = np.sin(np.pi*np.linspace(0, 1, n))**1.5
    return (np.sin(ph) + harm*np.sin(2*ph)) * env

def kos(sr):          # fletowa, opadająca fraza (jak kos)
    parts = []
    for k in range(rng.integers(4, 7)):
        f1 = rng.uniform(1700, 2600); f2 = f1*rng.uniform(0.75, 1.25)
        parts += [chirp(sr, rng.uniform(.12, .28), f1, f2, vib=.02, vib_rate=28), np.zeros(int(sr*rng.uniform(.04, .12)))]
    return np.concatenate(parts)*0.9

def sikora(sr):       # dwutonowe "ci-tu ci-tu" (jak sikora)
    hi, lo = rng.uniform(4800, 5600), rng.uniform(3300, 3900)
    parts = []
    for k in range(rng.integers(3, 6)):
        parts += [chirp(sr, .09, hi, hi*0.97), np.zeros(int(sr*.05)), chirp(sr, .11, lo, lo*1.02), np.zeros(int(sr*.12))]
    return np.concatenate(parts)*0.55

def trel(sr):         # szybki tryl (jak zięba/strzyżyk)
    parts = []; f = rng.uniform(4000, 6000)
    for k in range(rng.integers(10, 18)):
        parts += [chirp(sr, .035, f*1.15, f*0.9, harm=.05), np.zeros(int(sr*.03))]
        f *= rng.uniform(0.98, 1.01)
    parts += [chirp(sr, .25, f*1.2, f*0.7)]
    return np.concatenate(parts)*0.45

def las():
    sr = 22050; L = 45.0; n = int(sr*L)
    # strumień: szum różowy, przyciemniony, z wolną falą głośności
    white = rng.normal(0, 1, n + sr*2)
    pink = lowpass(lowpass(white, 700, sr), 1400, sr) * 0.8 + lowpass(lowpass(white, 2200, sr), 3000, sr) * 0.12
    pink = pink - lowpass(pink, 90, sr)
    t = np.arange(len(pink))/sr
    pink *= 1 + 0.25*np.sin(2*np.pi*t/7.3) + 0.15*np.sin(2*np.pi*t/3.1)
    # pętla bez szwu: koniec płynnie przechodzi w początek
    cf = sr*2
    stream = pink[:n].copy()
    w = np.linspace(0, 1, cf)
    stream[:cf] = pink[n:n+cf]*(1-w) + pink[:cf]*w
    stream = stream/np.abs(stream).max()*0.22
    # bulgotanie wody
    for k in range(260):
        pos = rng.integers(0, n - sr); d = rng.uniform(.03, .09); m = int(sr*d)
        tt = np.arange(m)/sr; f = rng.uniform(300, 900)*(1 + tt*6)
        stream[pos:pos+m] += 0.03*np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-tt/(d/3))
    # ptaki w losowych chwilach (z dala od końca pętli)
    birds = np.zeros(n); tpos = 1.0
    while tpos < L - 5:
        song = [kos, sikora, trel][rng.integers(0, 3)](sr)
        p = int(tpos*sr); m = min(len(song), n - p)
        birds[p:p+m] += song[:m]*rng.uniform(0.35, 0.8)
        tpos += len(song)/sr + rng.uniform(1.5, 5.0)
    mix = stream + birds*0.6
    mix = mix/np.abs(mix).max()*0.7
    save('las_i_ptaki.wav', mix, sr)

dzwonek(); las()
