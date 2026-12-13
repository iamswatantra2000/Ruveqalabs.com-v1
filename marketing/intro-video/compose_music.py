"""Original 60 s high-energy track for the Ruveqalabs intro, cut to the video's scene changes.
142.2 bpm in A minor (Am-F-C-G): 8 bars = 13.5 s, so the drop lands on the logo reveal.
  0-6.5    ticking 16th hats (the clock), pulsing filtered reese bass, half-time kick
  6.5      hit; build: four-on-the-floor, claps, filtered preview of the hook
  ~10-13.3 accelerating snare roll + riser, then a beat of silence
  13.5     DROP: punchy kick, wobble bass (LFO speed changes every bar), distorted supersaw
           hook, stabs, rolling hats; crash + glitch stutter into every scene change
  33-42    extra gear for the AI draft: 16th arp, ratchet hats
  49-55    breakdown: kick out, pads and filtered hook, roll + riser
  55       three hits and a held chord to the end
Usage: python3 compose_music.py out/music.wav"""
import sys

import numpy as np

from synth import (SR, adsr, boom, bus, clap, crash, hat, hp, hz, kick, lp, pad, pluck, put, reverb, riser, rng,
                   saw, snare, supersaw, tvec, write)

DUR = 60.0
BAR = 13.5 / 8
BEAT = BAR / 4
S16 = BEAT / 4
N = int(DUR * SR)
CUTS = [6.5, 13.5, 18.5, 25.5, 33.0, 42.0, 49.0, 55.0]  # scene changes in scenes.html
DROP, BREAK, FINAL = 13.5, 49.0, 55.0
M, D = bus(DUR), bus(DUR)  # melodic (pumped) and drum buses

CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
ROOT = [45, 41, 48, 43]
HOOK = [  # syncopated 3-3-2 hook: (16th step, midi, length in 16ths)
    [(0, 76, 2), (3, 81, 2), (6, 84, 2), (8, 83, 1), (10, 81, 2), (14, 79, 2)],
    [(0, 77, 2), (3, 81, 2), (6, 84, 2), (8, 86, 2), (11, 84, 2), (14, 81, 2)],
    [(0, 79, 2), (3, 84, 2), (6, 88, 3), (10, 86, 2), (12, 84, 2), (14, 83, 2)],
    [(0, 83, 2), (3, 86, 2), (6, 91, 2), (8, 88, 2), (10, 86, 2), (12, 83, 4)],
]
HOOK_LIFT = [(0, 83, 2), (3, 86, 2), (6, 88, 2), (8, 91, 3), (12, 93, 4)]
ARP = [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 2, 1]
LFO_RATES = [BEAT / 2, BEAT / 2, BEAT / 3, BEAT / 4]  # wobble period per bar: 8ths, 8ths, triplets, 16ths
K, C, HC, HO, SN = kick(), clap(), hat(), hat(True), snare()
pump_times = []


def wobble(m, dur, period, drive=2.2):
    t = tvec(dur)
    n = len(t)
    f = hz(m)
    raw = saw(f, n) + saw(f * 1.007, n, 0.3) + 0.6 * np.sin(2 * np.pi * f / 2 * t)
    raw = np.tanh(drive * raw)
    l = (1 - np.cos(2 * np.pi * t / period)) / 2
    out = lp(raw, 160) * (1 - l) ** 2 + lp(raw, 700) * 2 * l * (1 - l) + lp(raw, 3200) * l**2
    return out * adsr(n, 0.005, 0.05, 1.0, 0.02)


def lead(m, dur, bright):
    s = supersaw(m, dur + 0.15, spread=0.2, cut=(1300, 8000), fenv=0.16, bright=bright)
    s = np.tanh(2.0 * s) * adsr(s.shape[1], 0.004, 0.1, 0.7, 0.1)
    return s


bars = int(np.ceil(DUR / BAR))
for b in range(bars):
    t0 = b * BAR
    if t0 >= FINAL - 1e-6:
        break
    ci = b % 4
    chord = CH[ci]
    sec = "intro" if t0 < 6.5 - 1e-6 else "build" if t0 < DROP - 1e-6 else "drop" if t0 < BREAK - 1e-6 else "break"
    turbo = 33.0 - 1e-6 <= t0 < 42.0 - 1e-6
    bend = t0 + BAR  # bar end

    for m in chord:  # pads
        put(M, pad(m, BAR + 0.5), t0, 0.06 if sec == "drop" else 0.09, pan=(m % 3 - 1) * 0.5)

    if sec == "intro":
        for k in range(16):  # clock: ticking 16th hats with accents
            put(D, HC, t0 + k * S16, 0.11 if k % 4 == 0 else 0.05, pan=0.5 * (1 if k % 2 else -1))
        for k in range(16):  # pulsing reese 16ths, filter opening over the intro
            n = int(S16 * 0.8 * SR)
            r = np.tanh(2 * (saw(hz(ROOT[ci] - 12), n) + saw(hz(ROOT[ci] - 12) * 1.01, n, 0.5)))
            put(M, lp(r, 250 + 900 * (t0 + k * S16) / 6.5) * adsr(n, 0.002, 0.03, 0.6, 0.02), t0 + k * S16, 0.16)
        if b >= 1:
            for q in (0, 2.5):
                put(D, K, t0 + q * BEAT, 0.75)
            put(D, C, t0 + 3 * BEAT, 0.25)

    if sec in ("build", "drop", "break") or turbo:  # 16th arp
        notes = chord + [chord[0] + 12]
        for k in range(16):
            sig = pluck(notes[ARP[k]] + 12 + (12 if turbo and k % 2 else 0))
            if sec == "break":
                sig = lp(sig, 1500)
            put(M, sig, t0 + k * S16, (0.07 if turbo else 0.05) * (1.0 if k % 4 == 0 else 0.7), pan=0.4 * np.sin(k * 1.7))

    if sec in ("build", "drop"):
        roll_bars = sec == "build" and t0 >= DROP - 2 * BAR - 1e-6
        for q in range(4):
            if not roll_bars or t0 < DROP - BAR - 1e-6:
                put(D, K, t0 + q * BEAT, 1.0 if sec == "drop" else 0.85)
                pump_times.append(t0 + q * BEAT)
            if q in (1, 3) and not roll_bars:
                put(D, C, t0 + q * BEAT, 0.4)
                if sec == "drop":
                    put(D, SN, t0 + q * BEAT, 0.12)
            put(D, HO, t0 + q * BEAT + BEAT / 2, 0.07, pan=0.25)
        for k in range(16):
            put(D, HC, t0 + k * S16 + (0.006 if k % 2 else 0), 0.07 if k % 4 == 2 else 0.035, pan=-0.3 + 0.6 * (k % 2))
        if turbo or (sec == "drop" and b % 2 == 1):  # ratchet: 32nd hats on the last beat
            for k in range(8):
                put(D, HC, t0 + 3 * BEAT + k * S16 / 2, 0.03 + 0.005 * k, pan=0.3)

    if sec == "build":  # hook preview, filter opening
        prog = (t0 - 6.5) / (DROP - 6.5)
        if t0 < DROP - 2 * BAR - 1e-6:
            for st, m, ln in HOOK[ci]:
                put(M, lead(m, ln * S16 + 0.05, 0.12 + 0.3 * prog), t0 + st * S16, 0.09)

    if sec == "drop":
        period = LFO_RATES[b % 4]
        put(M, wobble(ROOT[ci] - 12, BAR, period), t0, 0.32)
        for st in (BEAT * 1.5, BEAT * 2.5, BEAT * 3.5):  # stabs
            for m in chord:
                s = supersaw(m + 12, 0.14, spread=0.25, cut=(1500, 6500), fenv=0.05) * adsr(int(0.14 * SR), 0.003, 0.04, 0.6, 0.04)
                put(M, s, t0 + st, 0.06)
        cycle = int(round((t0 - DROP) / BAR)) // 4
        phrase = HOOK_LIFT if (ci == 3 and cycle % 2 == 1) else HOOK[ci]
        for st, m, ln in phrase:
            s = lead(m, ln * S16 + 0.05, 1.0)
            put(M, s, t0 + st * S16, 0.12)
            put(M, lp(s, 3000)[::-1] * 0.3, t0 + st * S16 + BEAT * 0.75, 0.12)

    if sec == "break":
        for st, m, ln in HOOK[ci]:
            put(M, lp(lead(m, ln * S16 + 0.05, 0.3), 2200), t0 + st * S16, 0.08)
        n = int(BAR * SR)
        put(M, lp(np.sin(2 * np.pi * hz(ROOT[ci] - 12) * np.arange(n) / SR), 200) * adsr(n, 0.05, 0.2, 0.7, 0.2), t0, 0.15)

# crash + boom on every scene change; glitch stutters are added after the mix
for c in CUTS:
    if c in (DROP, FINAL):
        continue
    put(D, crash(2.5), c, 0.18 if c != 6.5 else 0.12)
    put(D, boom(1.2, 40), c, 0.35)

# build: accelerating snare roll, riser, a beat of silence, then the drop
t, roll0 = DROP - 2 * BAR, DROP - 2 * BAR
while t < DROP - BEAT * 0.6:
    frac = (t - roll0) / (2 * BAR - BEAT * 0.6)
    put(D, SN, t, 0.07 + 0.3 * frac, pan=0.1)
    t += S16 * 2 if frac < 0.4 else S16 if frac < 0.8 else S16 / 2
put(M, riser(2 * BAR, 2200), DROP - 2 * BAR - 0.1, 0.2)
put(D, boom(2.8), DROP, 0.8)
put(D, crash(3.5), DROP, 0.3)
# breakdown into the final hit
t, roll0 = FINAL - BAR, FINAL - BAR
while t < FINAL - 1e-3:
    frac = (t - roll0) / BAR
    put(D, SN, t, 0.06 + 0.25 * frac, pan=-0.1)
    t += S16 if frac < 0.6 else S16 / 2
put(M, riser(BAR * 2, 2000), FINAL - BAR * 2, 0.18)
# final: three hits, then a held chord
for i, h in enumerate([FINAL, FINAL + BEAT * 1.5, FINAL + BEAT * 3]):
    put(D, K, h, 1.0)
    put(D, boom(2.0 if i < 2 else 4.0, 34), h, 0.6)
    for m in CH[0]:
        dur = 0.3 if i < 2 else 4.0
        s = supersaw(m + 12, dur, spread=0.28, cut=(1600, 7000), fenv=0.3 if i == 2 else 0.06) * adsr(int(dur * SR), 0.004, 0.2 if i < 2 else 1.2, 0.5, 0.08 if i < 2 else 2.0)
        put(M, s, h, 0.1)
put(D, crash(4.5), FINAL + BEAT * 3, 0.3)
for m in CH[0]:
    put(M, pad(m, 4.0), FINAL + BEAT * 3, 0.1)

# sidechain pump
pump = np.ones(N)
for st in pump_times:
    s = int(st * SR)
    n = min(int(BEAT * SR), N - s)
    kk = np.arange(n) / SR
    pump[s : s + n] = np.minimum(pump[s : s + n], 1 - 0.6 * np.exp(-kk * 10))
M *= pump

mix = M + 0.9 * D + reverb(M + 0.15 * D, amount=0.25)

# glitch stutter into the scene changes inside the drop: repeat a 32nd slice over the last half-beat
for c in [18.5, 25.5, 33.0, 42.0, 49.0]:
    a = int((c - BEAT / 2) * SR)
    sl = int(S16 / 2 * SR)
    src = mix[:, a : a + sl].copy()
    fade = np.minimum(1, np.minimum(np.arange(sl), sl - np.arange(sl)) / (0.002 * SR))
    for k in range(int((BEAT / 2) / (S16 / 2))):
        s = a + k * sl
        mix[:, s : s + sl] = src * fade * (0.8 + 0.03 * k)
# silence for the beat before the drop (keeps the riser's tail out)
g0, g1 = int((DROP - 0.22) * SR), int(DROP * SR)
mix[:, g0 - 400 : g0] *= np.linspace(1, 0, 400)
mix[:, g0:g1] = 0
# fade in/out, glue
env = np.ones(N)
env[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
env[int(58.2 * SR) :] = np.linspace(1, 0, N - int(58.2 * SR))
mix *= env
mix /= np.max(np.abs(mix))
mix = np.tanh(mix * 1.8) / np.tanh(1.8)
write(sys.argv[1], mix)
print("wrote", sys.argv[1])
