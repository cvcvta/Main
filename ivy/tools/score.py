"""Score, sound design and the final mix for the voice-led film (film/index.html).

    node tools/film_cues.mjs > film/cues.json     (picture cue times, from the page)
    python3 tools/vo.py && python3 tools/vo_words.py   (the voice-over edit and its word times)
    python3 tools/score.py                         -> build/film_mix.wav (48 kHz stereo, -14 LUFS, true peak <= -1 dBTP)

The arc (motionmaxxing sound-sync.md: sections, few hand-placed hits, silence before the turn):
  the night   B minor bed, a haptic buzz for every notification (the phone on a duvet), a swish on the scroll
  the turn    the sound clears for a breath before "Ivy replaces all of it"; a warm bloom as her icon lands
  Ivy         a soft D major groove whose first downbeat is "Ivy does the work"; keys under the typing,
              a send pop, a small bell when she answers; ONE hit on Approve (Ivy's two notes, D then A)
  11:48 again the room goes quiet when the screen sleeps; a calm pad; one gentle chime for Ivy's note
  the name    a riser into her icon, a bloom at the swap, her two notes on "Ivy"; it resolves on the URL
Music ducks 9 dB under the voice (80 ms in, 300 ms out). Every SFX sits on a picture event from film/cues.json.
"""
import json
import os
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy import signal

sys.path.insert(0, os.path.dirname(__file__))
from synth import (SR, Bus, bass, bell, biquad, blip, bp, clap, crash, epiano, fades, hat, hp, impact, kick, lp, make_ir, midi, over,  # noqa: E402
                   pad, pan2, pan_move, pluck, rng, saw, shaker, shimmer, sine, sweep, thock, tick, tt, whoosh)

CUES = json.load(open('film/cues.json'))
C = CUES['cues']
DUR = CUES['duration']
N = int(round(DUR * SR))
VO, vsr = sf.read('build/vo/vo_edit.wav')
assert vsr == SR
REGIONS = json.load(open('build/vo/regions.json'))  # speech regions on the film clock
ev = {}
for e in CUES['events']:
    ev.setdefault(e['type'], []).append(e)

music, sfx, verb = Bus(N), Bus(N), Bus(N)
groove = Bus(N)  # Ivy's groove: its own bus so it can stop dead when the screen sleeps
BPM = 96.0
BEAT = 60 / BPM
BAR = 4 * BEAT


# ------------------------------------------------------------------ a few sounds of this film
def buzz(d=0.22, f=172.0, amp=1.0, seed=0):
    """A phone vibrating on a duvet: a motor tone with a little rattle, muffled by the fabric."""
    r = np.random.default_rng(seed)
    t = tt(d)
    ff = f * (1 + 0.02 * np.sin(2 * np.pi * 9 * t))
    tone = sine(ff, d) + 0.45 * sine(ff * 2.01, d, 0.3) + 0.2 * sine(ff * 3.02, d, 0.9)
    rattle = bp(r.standard_normal(len(t)), 300, 1400) * 0.25
    env = np.minimum(1, t / 0.012) * np.minimum(1, (d - t) / 0.03).clip(0, 1)
    env *= 0.85 + 0.15 * np.sign(np.sin(2 * np.pi * 26 * t))  # the motor's pulse
    return fades(lp((tone + rattle) * env, 1600, 2) * 0.5 * amp, 0.002, 0.02)


def glass_tap(amp=1.0):
    """A fingertip on glass: a short dull knock with a tiny high edge."""
    t = tt(0.08)
    body = sine(240 * (1 + 0.5 * np.exp(-t * 80)), 0.08) * np.exp(-t * 55)
    edge = hp(rng.standard_normal(len(t)), 3500) * np.exp(-t * 500) * 0.25
    return fades((body + edge) * 0.55 * amp, 0.0003, 0.01)


def chime(m=86, amp=0.25):
    """A gentle notification: two soft FM bells a fifth apart."""
    a = bell(m, 1.6, 1.2, 2.0, 3.0, amp)
    b = bell(m + 7, 1.6, 1.2, 2.0, 3.2, amp * 0.8)
    out = np.zeros(len(a) + int(0.11 * SR))
    out[:len(a)] += a
    out[int(0.11 * SR):int(0.11 * SR) + len(b)] += b
    return out


def keys_tap(seed):
    r = np.random.default_rng(seed)
    return tick(2600 + 900 * r.random(), 0.018, 0.5 + 0.3 * r.random())


def side_click():
    t = tt(0.05)
    return fades(bp(rng.standard_normal(len(t)), 1200, 6000) * np.exp(-t * 300) * 0.6 + sine(900, 0.05) * np.exp(-t * 120) * 0.2, 0.0003, 0.005)


# ------------------------------------------------------------------ act 1: the night (B minor)
t_turn = C['ivy1']
# room tone: a little filtered air for the whole film (never digital silence)
air = lp(hp(rng.standard_normal(N), 120), 2400) * 0.012
music.add(0, np.stack([air, np.roll(air, 2400)], 1), 1.0)
# the bed: B minor, dark, opening slowly; it thins out just before the turn
d1 = t_turn + 0.4
t1 = tt(d1)
bed = np.sin(2 * np.pi * float(midi(35)) * t1) * 0.32
bed += sweep(saw(float(midi(47)), d1) + saw(float(midi(47.07)), d1, 0.4) + 0.55 * saw(float(midi(54)), d1, 0.2) + 0.4 * saw(float(midi(62)), d1, 0.7),
             240, 1300, 0.7, 'lp', curve=lambda p: p ** 1.6) * 0.26
env = np.minimum(1, t1 / 1.2) * (0.65 + 0.35 * t1 / d1)
env *= 1 - 0.85 * np.clip((t1 - (t_turn - 0.55)) / 0.4, 0, 1)  # clear the room before "Ivy"
bed *= env
music.add(0, fades(np.stack([bed, bed * 0.97], 1), 0.05, 0.1), 0.5)
# an uneasy pulse under the notifications (a soft low thump on each beat, act 1 only)
for k, tb in enumerate(np.arange(1.2, C['cutNotes'], BEAT * 2)):
    music.add(tb, kick(0.55, 0.35, 41), 0.16 * min(1, 0.4 + k * 0.12))

# the phone: a buzz for every notification; the bank one is the longest
notifs = [e for e in ev.get('enter', []) if e['label'].startswith('notification')]
for i, e in enumerate(notifs):
    long = i == 6
    sfx.add(e['t'] - 0.01, pan2(buzz(0.34 if long else 0.2, 168 + 6 * (i % 3), 1.1 if long else 0.85, seed=i), 0.06), 0.55)
# camera moves: the push onto the bank amount, the snap back, the cut into the note
sfx.add(C['price'] - 0.06, whoosh(0.5, 400, 2600, 1.1, 'late'), 0.12)
sfx.add(C['overpaying'] - 0.38, whoosh(0.4, 3400, 380, 0.9, 'fall'), 0.2)
sfx.add(C['cutNotes'] - 0.004, over(tick(5200, 0.02, 0.9), whoosh(0.25, 5000, 2000, 1.4, 'fall') * 0.4), 0.3)  # the cut
sfx.add(C['cutNotes'] - 0.004, thock(170, 0.16), 0.34)  # ... with a soft thud on the cut frame, after a breath in the bed (mix)
# the note scrolls: paper-soft swishes, then it lands on Sarah
for k in range(5):
    tk = C['cutNotes'] + 0.35 + k * 0.42
    sfx.add(tk, whoosh(0.32, 2500 + 400 * k, 5200, 1.6, 'bell'), 0.035 + 0.006 * k)
sfx.add(C['memory'] + 0.33, tick(3600, 0.02, 0.6), 0.1)
# Notes closes into its icon
sfx.add(C['home'], whoosh(0.42, 2400, 700, 1.2, 'fall'), 0.14)

# ------------------------------------------------------------------ the turn: Ivy's icon lands and takes their place
Dmaj9, Bm9, Gmaj9, A6, Em9 = [62, 66, 69, 73, 76], [59, 62, 66, 69, 73], [55, 59, 62, 66, 69], [57, 61, 64, 66, 71], [52, 55, 59, 62, 66]
music.add(t_turn, pad(Dmaj9, 3.0, cutoff=2600, attack=0.35, release=1.2, seed=7), 0.42)
music.add(t_turn, bass(38, 2.2, 0.8), 0.32)
sfx.add(t_turn, over(thock(150, 0.18), blip(float(midi(74)), 0.2, 18, fm=0.3) * 0.5), 0.3)
verb.add(t_turn, blip(float(midi(86)), 0.3, 12, fm=0.2), 0.12)
sfx.add(C['replaces'], whoosh(0.85, 4500, 500, 1.0, 'rise'), 0.16)
for j in (0, 3, 6):  # a few of the seven, as they vanish (not one per icon)
    sfx.add(C['replaces'] + 0.36 + j * 0.055, tick(4400 + 300 * j, 0.015, 0.7), 0.07, pan=-0.2 + 0.1 * j)
music.add(t_turn + 2.6, pad(Gmaj9, 2.4, cutoff=2400, attack=0.6, release=1.0, seed=8), 0.3)
# the tap and the launch
sfx.add(C['launch'], glass_tap(), 0.45)
sfx.add(C['launch'] + 0.02, whoosh(0.5, 600, 3800, 1.0, 'late'), 0.16)
for j, m in enumerate([74, 78, 81]):
    music.add(C['launch'] + 0.25 + j * 0.03, epiano(m, 1.2, 0.6), 0.14, pan=-0.2 + 0.2 * j)
# "nobody else has it": a small lift into the downbeat
rd = C['ivy2'] - C['nobody']
tr_ = tt(rd)
riser = sweep(rng.standard_normal(len(tr_)), 500, 5200, 1.2) * (tr_ / rd) ** 2.6
sfx.add(C['nobody'], fades(riser, 0.05, 0.01), 0.1)

# ------------------------------------------------------------------ Ivy: a soft groove from "Ivy does the work"
g0 = C['ivy2'] - 0.02
g1 = C['offA']
CH = [(g0, g0 + BAR, Dmaj9, 38), (g0 + BAR, g0 + 2 * BAR, Bm9, 35), (g0 + 2 * BAR, g0 + 3 * BAR, Gmaj9, 31), (g0 + 3 * BAR, g0 + 4 * BAR, A6, 33),
      (g0 + 4 * BAR, C['press'] - 0.3, Bm9, 35), (C['press'] - 0.3, g1 + 0.3, Dmaj9, 38)]
chord_at = lambda t: next(((n, r) for a, b, n, r in CH if a - 1e-6 <= t < b), (Dmaj9, 38))
for a, b, n, _ in CH:
    groove.add(a, pad(n, b - a + 0.3, cutoff=2000, attack=0.08, release=0.3, seed=int(a * 10)), 0.24)
kick_times = []
press_dip = (C['press'] - 0.3, C['press'])  # the groove holds its breath before the tap
for step, ts in enumerate(np.arange(g0, g1 - 1e-6, BEAT / 4)):
    if press_dip[0] <= ts < press_dip[1]:
        continue
    s16 = step % 16
    if s16 in (0, 10):
        groove.add(ts, kick(0.8 if s16 == 0 else 0.65), 0.42)
        kick_times.append(ts)
    if s16 in (4, 12):
        groove.add(ts, clap(0.25, 0.8), 0.12)
    if s16 % 2 == 1:
        groove.add(ts + 0.012, shaker(), 0.07, pan=-0.3)
    if s16 in (2, 6, 10, 14):
        groove.add(ts, hat(False, 0.35), 0.06, pan=0.25)
    n, r = chord_at(ts)
    if s16 == 0:
        groove.add(ts, bass(r, BEAT * 1.5, 0.8), 0.26)
    if s16 == 10:
        groove.add(ts, bass(r + 7, BEAT * 0.6, 0.6), 0.18)
    if s16 in (2, 10):
        for j, m in enumerate(n[1:4]):
            groove.add(ts + 0.004 * j, epiano(m + 12, 0.45, 0.7), 0.09, pan=-0.25 + 0.25 * j)
# typing: a soft key every couple of letters, only while a question is being typed
for k, words in enumerate(('ask1', 'ask2', 'ask3')):
    for w in C[words]:
        n = max(1, round((w['end'] - w['start']) / 0.09))
        for j in range(n):
            sfx.add(w['start'] - 0.03 + j * (w['end'] - w['start']) / n, keys_tap(int(w['start'] * 100) + j), 0.05, pan=0.05)
# send, Ivy at work, Ivy answers
for k, s in enumerate((C['cuts'][0], C['cuts'][2], C['cuts'][4])):  # each send is also a cut: the tap sits on the cut frame
    sfx.add(s - 0.004, glass_tap(0.8), 0.32, pan=0.25)
    sfx.add(s, whoosh(0.28, 900, 4600, 1.3, 'late'), 0.12, pan=0.25)
for k, s in enumerate((C['send1'] + 0.2, C['send2'] + 0.2, C['send3'] + 0.25)):  # the status shimmer
    sh = shimmer(0.7, (93, 97, 100, 105), seed=30 + k, amp=0.06)
    sfx.add(s + 0.1, sh, 0.35, pan=-0.2)
for k, r in enumerate((C['reply1'], C['reply2'])):
    sfx.add(r, pluck(81 + 12, 0.5, 4200, 9), 0.18, pan=-0.2)
    verb.add(r, pluck(81 + 12, 0.5, 4200, 9), 0.1)
# the card builds, row by row
for j, (tr0, m) in enumerate(zip(C['rows'] + [C['appr']], [74, 78, 81, 86, 90])):
    sfx.add(tr0, pluck(m + 12, 0.45, 4200, 10), 0.13, pan=0.1)
# THE TAP: Approve. Ivy's two notes, a soft crash, the room lights green
tp = C['press']
sfx.add(tp - 0.01, glass_tap(1.0), 0.5)
for j, m in enumerate([86, 93]):
    sfx.add(tp + 0.03 + j * 0.13, bell(m, 1.8, 1.8, 3.5, 2.4, 0.3), 0.42, pan=0.1)
    verb.add(tp + 0.03 + j * 0.13, bell(m, 1.8, 1.8, 3.5, 2.4, 0.3), 0.38)
groove.add(tp, crash(2.2, 0.16), 0.32)
groove.add(tp, kick(0.9, 0.5, 44), 0.35)
for j in range(2):
    sfx.add(C['done'] + j * 0.12, tick(4800 + 400 * j, 0.012, 0.9), 0.12, pan=0.15)

# ------------------------------------------------------------------ 11:48 again: the room goes quiet
sfx.add(C['offA'] - 0.004, over(side_click(), thock(520, 0.06) * 0.7), 0.34)  # the side button; the groove stops on it (mix)
calm = pad([50, 57, 62, 66, 69, 76], C['dive'] - C['lockB'] + 0.8, cutoff=1500, attack=0.9, release=0.8, seed=51)
music.add(C['lockB'], calm, 0.3)
music.add(C['lockB'] + 0.1, bass(38, C['dive'] - C['lockB'], 0.6), 0.16)
nt = C['ivyNote']
sfx.add(nt, chime(86, 0.22), 0.5, pan=-0.1)
verb.add(nt, chime(86, 0.22), 0.4)

# ------------------------------------------------------------------ the name: into the icon, Ivy, the line, the offer
dv, sw = C['dive'], C['swap']
dd = sw - dv - 0.1  # the riser stops 3 frames before the swap: silence before the hit
td = tt(dd)
rise = sweep(rng.standard_normal(len(td)), 350, 7500, 0.9, 'lp', curve=lambda p: p ** 2) * (td / dd) ** 2.2
tone = sine(float(midi(62)) * 2 ** (td / dd), dd) * (td / dd) ** 2 * 0.2
sfx.add(dv, fades(np.stack([rise + tone, rise * 0.95 + tone], 1), 0.05, 0.012), 0.32)
sfx.add(sw - 0.004, impact(1.8, 38), 0.32)
iv = C['ivy3']
for j, m in enumerate([86, 93]):
    sfx.add(iv - 0.02 + j * 0.14, bell(m, 2.2, 1.6, 3.5, 2.0, 0.3), 0.36)
    verb.add(iv - 0.02 + j * 0.14, bell(m, 2.2, 1.6, 3.5, 2.0, 0.3), 0.4)
caps = C['caps']
music.add(sw, pad([55, 59, 62, 66, 69, 74], caps[0] - sw + 0.4, cutoff=2400, attack=0.4, release=0.4, seed=61), 0.36)
music.add(sw, bass(31, caps[0] - sw, 0.7), 0.24)
end_len = DUR - caps[0] + 0.6
music.add(caps[0], pad([62, 66, 69, 73, 76, 81], end_len, cutoff=2600, attack=0.15, release=1.0, seed=62), 0.38)
music.add(caps[0], bass(38, end_len - 0.4, 0.7), 0.24)
for j, c in enumerate(caps):
    sfx.add(c, pluck([74, 78, 81][j] + 12, 0.6, 3800, 7), 0.12, pan=-0.15 + 0.15 * j)
    verb.add(c, pluck([74, 78, 81][j] + 12, 0.6, 3800, 7), 0.08)

# ------------------------------------------------------------------ mix
L = len(music.x)
tv = np.arange(L) / SR
# duck: music down 9 dB while the voice speaks (80 ms in before each onset, 300 ms out)
duck = np.ones(L)
g = 10 ** (-9 / 20)
for a, b, _ in REGIONS:
    i0, i1 = int((a - 0.08) * SR), int((b + 0.3) * SR)
    seg = np.ones(i1 - i0)
    na, nr = int(0.08 * SR), int(0.3 * SR)
    seg[:na] = np.linspace(1, g, na)
    seg[na:len(seg) - nr] = g
    seg[len(seg) - nr:] = np.linspace(g, 1, nr)
    duck[max(0, i0):i1] = np.minimum(duck[max(0, i0):i1], seg[:len(duck[max(0, i0):i1])])
# silence before the hit (sound-sync.md 6a): the music breathes out for ~4 frames before the three structural cuts
def breath(env, t, pre=0.12, depth_db=-15.0, back=0.25, out=False):
    g = 10 ** (depth_db / 20)
    a, h, f = int((t - pre) * SR), int(t * SR), int(0.04 * SR)
    env[a:a + f] = np.minimum(env[a:a + f], np.linspace(1, g, f))
    env[a + f:h] = np.minimum(env[a + f:h], g)
    if out:  # the music ends on the hit
        r = int(0.006 * SR)
        env[h:h + r] = np.minimum(env[h:h + r], np.linspace(g, 0, r))
        env[h + r:] = 0
    else:
        r = max(1, int(back * SR))
        env[h:h + r] = np.minimum(env[h:h + r], np.linspace(g, 1, r))


clear, g_env = np.ones(L), np.ones(L)
breath(clear, C['cutNotes'])               # the night -> the note
breath(clear, C['swap'], back=0.015)       # the dive -> the name
breath(g_env, C['offA'], out=True)         # the screen sleeps: the groove stops on the click
mus = (music.x * clear[:, None] + groove.x * g_env[:, None]) * duck[:, None]
ir = make_ir(1.7)
wet = np.stack([signal.fftconvolve(verb.x[:, c], ir[:, c])[:L] for c in range(2)], 1)
vo = np.zeros((L, 2))
v = VO[:L] if VO.ndim == 1 else VO[:L].mean(1)
vo[:len(v)] = np.stack([v, v], 1)
mix = vo * 1.0 + mus * 1.6 + sfx.x * 0.9 + wet * 0.28
mix = mix[:N]
mix = hp(mix, 28, 2)
# end: the last chord rings into the final frame (a short fade over the last 0.25 s, no silent tail)
mix *= np.clip((DUR - np.arange(N) / SR) / 0.25, 0, 1)[:, None]
# loudness: -14 LUFS integrated through a soft ceiling (true peak checked on the AAC by look.py)
meter = pyln.Meter(SR)
lufs0 = meter.integrated_loudness(mix)
ceil = 10 ** (-1.6 / 20)
gain = 10 ** ((-14.0 - lufs0) / 20)
for _ in range(5):
    out = np.tanh(mix * gain / ceil) * ceil
    gain *= 10 ** ((-14.0 - meter.integrated_loudness(out)) / 20)
out = np.tanh(mix * gain / ceil) * ceil
sf.write('build/film_mix.wav', out.astype(np.float32), SR, subtype='PCM_24')
if '--stems' in sys.argv:  # for checking the balance by measurement
    for name, x in (('vo', vo), ('music', mus * 0.8), ('sfx', sfx.x * 0.9 + wet * 0.28)):
        sf.write(f'build/stem_{name}.wav', (x[:N] * gain).astype(np.float32), SR, subtype='PCM_24')
print(f"mix {N / SR:.2f} s  {lufs0:.1f} -> {meter.integrated_loudness(out):.2f} LUFS  peak {20 * np.log10(np.abs(out).max()):.2f} dBFS")
