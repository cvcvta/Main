#!/usr/bin/env python3
"""Mo is the o, built natively in Tesseract. The words are things standing on the page; Mo knocks, stamps, squashes and becomes them.
    python3 mo_is_the_o.py         writes out/mo-is-the-o.tsrct (and out/mo-is-the-o.cues.json for the sound)"""
from kit import *

DUR = 27.6
f, R, cam = start(DUR, 26.7)
CAP = 64


def big(g, s, top, size, end, skip=()):
    """a big word as separate letters: [(id, X, Y, width, letter)], pivots on the baseline so letters can squash where they stand"""
    base = top + .864 * size; x0 = 540 - width(s, size, 'ExtraBold', -.05) / 2; out = []
    for n, ch in enumerate(s):
        x, w = x0 + width(s[:n], size, 'ExtraBold', -.05), width(ch, size, 'ExtraBold', -.05)
        i = None
        if n not in skip:
            i = f.text(ch, g, ch, x, base, size, INK, 'ExtraBold', -.05, on=(0, end))
            f.acts[-1]['transform'].update(anchorPoint=[w / 2, 0], position=[x + w / 2, base])
        out.append((i, x + w / 2, base, w, ch))
    return out


def show(i, t):                                                       # a letter exists from here on
    f.key(i, 'opacity', [(0, 0), (t, 100, 'hold')])


def land(L, t, spread=1, h=620, order=None, tilt=9, g=.45):
    """letters dropped on the page: each hits, flattens, stretches, stands"""
    for k, n in enumerate(order or range(len(L))):
        i, X, Y, w, ch = L[n]
        if i is None: continue
        a = fr(t + k * spread * F); r = R.uniform(-1, 1); show(i, a)
        f.keys(i, y=[(a, Y - h), (a + 3 * F, Y + 3, 'fall'), (a + 5 * F, Y - h * .045, 'rise'), (a + 7 * F, Y, 'fall')], rot=[(a, tilt * r), (a + 3 * F, -tilt * .3 * r, 'lin'), (a + 7 * F, 0, 'soft')],
               sy=[(a, 112), (a + 2 * F, 112), (a + 3 * F, 74, 'out'), (a + 5 * F, 106, 'soft'), (a + 7 * F, 97, 'soft'), (a + 9 * F, 100, 'soft')], sx=[(a, 95), (a + 2 * F, 95), (a + 3 * F, 113, 'out'), (a + 5 * F, 97, 'soft'), (a + 8 * F, 100, 'soft')])
        if k % 2 == 0: hit(a + 3 * F, 2 * r, 9, .15 * r); f.cue(a + 3 * F, 'stamp', .26, 1)


def pop_up(L, t, spread=1, order=None):
    """letters shoved up out of the page from below their line"""
    for k, n in enumerate(order or range(len(L))):
        i, X, Y, w, ch = L[n]
        if i is None: continue
        a = fr(t + k * spread * F); show(i, a)
        f.keys(i, sy=[(a, 5), (a + 2 * F, 124, 'out'), (a + 4 * F, 90, 'soft'), (a + 6 * F, 104, 'soft'), (a + 8 * F, 100, 'soft')], sx=[(a, 120), (a + 2 * F, 90, 'out'), (a + 4 * F, 106, 'soft'), (a + 7 * F, 100, 'soft')])


def jolt(L, t, x, push=26, up=0):
    """something lands at x: letters are shoved away from it, lean, and rock back; the near ones most"""
    for i, X, Y, w, ch in L:
        if i is None: continue
        d = 1 if X > x else -1; k = max(.12, 1 - abs(X - x) / 520); a = fr(t + (1 - k) * 2 * F)
        f.keys(i, x=[(a, X), (a + 2 * F, X + d * push * k, 'out'), (a + 5 * F, X - d * push * .25 * k, 'soft'), (a + 8 * F, X, 'soft')], rot=[(a, 0), (a + 2 * F, d * 9 * k, 'out'), (a + 5 * F, -d * 3.5 * k, 'soft'), (a + 8 * F, d * 1.2 * k, 'soft'), (a + 11 * F, 0, 'soft')])


loose = lambda L: [(i, X, Y) for i, X, Y, *_ in L if i]


def enter(mo, t, x, y, h=1500, n=6, land_=.3):
    """falls in from above and squashes"""
    mo.at(t - n * F, x, y - h), mo.at(t, x, None), mo.at(t, None, y, (.4, .2, .9, .8))
    mo.squash((t - F, -.24), (t, land_, 'out'), (t + 3 * F, -.13, 'soft'), (t + 6 * F, .05, 'soft'), (t + 9 * F, 0, 'soft'))


def leave(mo, t, x, y, dx=0, n=5):
    """crouches and shoots out through the top"""
    mo.squash((t - 6 * F, 0), (t - 2 * F, .24, 'soft'), (t, .26), (t + F, -.32, 'out')), mo.at(t, x, y), mo.at(t + n * F, x + dx, -420, (.2, .4, .7, .9)); f.cue(t, 'swish', .34, .2)


def scene(name, a, b, *depths):
    g = f.group(name, cam, on=(a, b)); return (g, *[plane(f'{name} {k + 1}', g, d) for k, d in enumerate(depths)])


# ================= A · money leaves ========================================================
A1 = 3.50; A, aM, aC = scene('A Money', 0, A1, .5, 1.5)
c1 = line(aC, ['Stop', 'wasting', 'your'], [0, 1, 2], 700, A1, {0: 'slam', 1: 'shove'}, .12, CAP)
c2 = line(aC, ['on', 'overseas', 'agencies.'], [4, 5, 6], 1070, A1, {1: 'shove', 2: 'shove'}, .05, CAP)
mon = big(aM, 'money', 720, 260, A1); land(mon, T0(3) - .13, 1, 700); f.cue(1.05, 'cash', .4)
for n, t, vx, sp in ((4, 1.40, 520, 260), (3, 1.55, 260, -190), (2, 1.73, 420, 310), (0, 1.92, -330, -280)):      # y, e, n, m: snatched away one at a time
    i, X, Y, w, ch = mon[n]; t = fr(t)
    f.keys(i, y=[(t - 3 * F, Y), (t - F, Y + 5, 'out')], sy=[(t - 3 * F, 100), (t - F, 84, 'soft'), (t + F, 116, 'out'), (t + 4 * F, 100, 'soft')]); toss([(i, X, Y)], t, vx, -2500, sp, g=900, dur=.95)
    f.keys(i, s=[(t + 4 * F, 100), (t + .9, 165, 'in')]); f.cue(t, 'whoosh', .24, .25); hit(t, 5, -6, .15)
o = mon[1]; OX, OY = o[1] + .008 * 260, 720 + .591 * 260
for t, a in ((1.92, 11), (2.25, -5), (2.62, 7)): f.keys(o[0], rot=[(t, 0), (t + 3 * F, a, 'out'), (t + 7 * F, -a * .5, 'soft'), (t + 11 * F, 0, 'soft')])       # what is left wobbles; someone is in there
WAKE = fr(2.88); f.keys(o[0], s=[(WAKE - 4 * F, 100), (WAKE - F, 80, 'soft'), (WAKE + F, 128, 'out')]); f.key(o[0], 'opacity', [(WAKE + F, 0, 'hold')])
mr = 84; mo = Mo('Mo', aM, mr, OX, OY + mr, (WAKE, A1), ground=False)
mo.squash((WAKE, -.1), (WAKE + 2 * F, .12, 'out'), (WAKE + 5 * F, -.06, 'soft'), (WAKE + 7 * F, 0, 'soft')); f.keys(mo.g, s=[(WAKE, 55), (WAKE + 2 * F, 124, 'out'), (WAKE + 5 * F, 94, 'soft'), (WAKE + 7 * F, 100, 'soft')])
mo.gaze((2.9, 0, 0), (3.04, -.8, 0), (3.2, .8, 0), (3.32, 0, -.8)), mo.blink(2.96); leave(mo, 3.38, OX, OY + mr); mo.done(); hit(WAKE + F, 0, -12, .2, 1.5), f.cue(WAKE, 'bloop', .55)
toss([q for q in c1 + c2], 3.40, 200, -900, 160, g=6000, dur=.3, spread=.004)

# ================= B1 · Mo ==================================================================
B0 = A1; B, bM, bC = scene('B Mo', B0, 5.04, .5, 1.5)
M_ = big(bM, 'Mo', 612, 560, 5.04, (1,)); ML = fr(3.80); land(M_, ML - 3 * F, 1, 1300, tilt=6); hit(ML, 0, 24, -.4), f.cue(ML, 'stamp', .5, 0)
r = 174; ox, oy = M_[1][1], 612 + .591 * 560 + r; HIT = fr(T0(8) + .02)
word(bC, 'Meet', 540 - width('Meet', CAP, 'SemiBold', -.03) / 2, 560, T0(7) - .06, 5.04, 'set', CAP)
mo = Mo('Mo', bM, r, ox, oy, (B0, 5.04), ground=False); mo.py = [(0, -900)]; enter(mo, HIT, ox, oy); jolt(M_, HIT, ox, 34); hit(HIT, 6, 22, .5), f.cue(HIT, 'chip', .5, 0)
mo.lean((HIT, 0), (HIT + 3 * F, 13, 'out'), (HIT + 7 * F, -6, 'soft'), (HIT + 11 * F, 0, 'soft')); mo.gaze((3.6, 0, .6), (4.24, -.7, 0), (4.5, 0, 0), (4.74, 0, -.7)), mo.blink(4.34), mo.happy(4.5, 4.72)
leave(mo, 4.88, ox, oy); mo.done()
i, X, Y, *_ = M_[0]; f.keys(i, rot=[(4.84, 0), (4.92, 5, 'soft'), (5.0, -16, 'in'), (5.08, -44, 'lin')], y=[(4.92, Y), (5.08, Y + 260, 'in')])       # pushed off from: it topples

# ================= B2 · growth ==============================================================
C1 = 8.12; C, cM, cC = scene('B Growth', 5.04, C1, .5, 1.5)
line(cC, ['The', 'AI'], [9, 10], 730, C1, {}, .06, CAP)
gr = big(cM, 'growth', 770, 230, C1, (2,)); pop_up(gr, T0(11) - .22, 1); f.cue(T0(11) - .2, 'swish', .25, .6)
r = 72; gx, gy = gr[2][1], 770 + .591 * 230 + r; G_ = fr(T0(11) + .08); jolt(gr, G_, gx, 34); hit(G_, 0, 16, -.3), f.cue(G_, 'chip', .45, 0)
line(cC, ['agent', 'for', 'HVAC', 'companies.'], [12, 13, 14, 15], 1092, C1, {2: 'slam', 3: 'shove'}, .04, CAP)
mo = Mo('Mo', cM, r, gx, gy, (5.04, C1), ground=False); mo.py = [(0, -900)]; enter(mo, G_, gx, gy)
mo.gaze((5.1, 0, .6), (5.72, 0, .8), (6.2, .5, .8), (6.66, .8, .7), (6.95, 0, 0), (7.5, -.6, 0), (7.76, .7, 0), (7.92, 0, -.7)), mo.blink(5.62, 6.86), mo.happy(7.0, 7.32), mo.blink(7.7); mo.hop(7.02, gx, gy, 46, .24, .14, .16)
leave(mo, 8.0, gx, gy); mo.done(); jolt(gr, 7.98, gx, 14)

# ================= C1 · he stamps the ad out, then it runs everywhere =======================
D1 = 9.98; D, dM, dC = scene('C Ads', C1, D1, .5, 1.5)
line(dC, ['He', 'writes', 'your', 'ads,'], [16, 17, 18, 19], 660, D1, {1: 'shove', 3: 'slam'}, .05, CAP), line(dC, ['runs', 'them,'], [20, 21], 734, D1, {0: 'slam'}, .05, CAP)
ad = ['AC', 'not', 'keeping', 'up?']; sz, by = 84, 893; sp = width(' ', sz, 'Bold', -.035); ws = [width(w, sz, 'Bold', -.035) for w in ad]; x = 540 - (sum(ws) + sp * 3) / 2
r = 50; top = by - .73 * sz; mo = Mo('Mo', dM, r, 200, top, (C1, D1), ground=False); mo.px, mo.py = [(0, x + ws[0] / 2)], [(0, -500)]
STAMP = [fr(q) for q in (8.42, 8.60, 8.80, 9.00)]; prev = None
for n, (w, wd, q) in enumerate(zip(ad, ws, STAMP)):
    cx = x + wd / 2; i = f.text(w, dM, w, x, by, sz, INK, 'Bold', -.035, on=(q, D1)); f.acts[-1]['transform'].update(anchorPoint=[wd / 2, 0], position=[cx, by])
    f.keys(i, sy=[(q, 38), (q + 2 * F, 116, 'out'), (q + 4 * F, 95, 'soft'), (q + 6 * F, 100, 'soft')], sx=[(q, 118), (q + 2 * F, 95, 'out'), (q + 5 * F, 100, 'soft')], rot=[(q, R.uniform(-3, 3)), (q + 4 * F, 0, 'soft')])
    if n == 0: mo.at(q - 7 * F, cx, -200)
    else: mo.at(q - (q - prev) / 2 + .01, None, top - 62 + 16 * (n % 2), (.1, .5, .5, 1))
    mo.at(q, cx, None), mo.at(q, None, top + 26, (.5, 0, .9, .6)), mo.at(q + F, None, top, 'out'); mo.squash((q - F, -.2), (q, .34, 'out'), (q + 2 * F, -.16, 'soft'), *(((q + 6 * F, .04, 'soft'), (q + 9 * F, 0, 'soft')) if n == 3 else ()))
    if n < 3: mo.at(q + 1.5 * F, cx, None)
    hit(q, (-3, 3)[n % 2], 11, (.2, -.2)[n % 2]), f.cue(q, 'stamp', .34, n); x += wd + sp; prev = q
lx = x - sp - ws[3] / 2
s2 = 'Same-day repair from local pros.'; w2 = width(s2, 44, 'SemiBold', -.015); i = f.text(s2, dM, ' ', 540 - w2 / 2, 968, 44, '#4A4952', 'SemiBold', -.015, on=(9.0, D1), mb=False); q, ks = 9.02, {}
for n in range(1, len(s2) + 1): ks[fr(q)] = s2[:n]; q += (.009, .006, .013)[n % 3] + (.03 if s2[n - 1] == ' ' else 0)
f.keys(i, txt=[(a, b, 'hold') for a, b in sorted(ks.items())]); [f.cue(a, 'key', .18, n) for n, a in enumerate(sorted(ks)) if n % 2 == 0]
for n, ic in enumerate('gfi'):
    t = fr(T0(20) + .02 + (0, .10, .24)[n]); y = 1128 + n * 108; row = f.group('Row ' + ic, dM, 0, y, on=(t, D1))
    clip = f.group('Clip', row, 0, 0); s_ = 'AC not keeping up?  Same-day repair from local pros.   ·   ' * 2; run = f.text('Running ad', clip, s_, 170, 15, 44, '#2B2A33', 'SemiBold', -.02); f.keys(run, x=[(t, 170 - n * 140), (D1, 170 - n * 140 - 330 * (D1 - t))])
    m = f.rect('Clip shape', row, 600, 0, 860, 96, '#FFFFFF', 20, grad=([0, 0], [860, 0], [(0, '#FFFFFF'), (.8, '#FFFFFF'), (1, '#FFFFFF', 0)])); f.acts.append({'type': 'setFxLayerTrackMatte', 'compositionId': 'main', 'layerId': clip, 'matteLayerId': m, 'mode': 'alpha'})
    b = f.group('Badge', row, 106, 0); f.shape('Edge', b, 0, 5, fill='#D5D2DE', ellipse=(72, 72)), f.shape('Disc', b, 0, 0, fill='#FFFFFF', ellipse=(72, 72), shadow=(8, 14, .2)), f.image(ic, b, ic, 0, 0, 44, 44); slap(b, t, 0, 0, (-40, 30, -20)[n], 190)
    f.keys(row, x=[(t, 620), (t + 3 * F, -22, 'out'), (t + 6 * F, 6, 'soft'), (t + 8 * F, 0, 'soft')]); hit(t + 3 * F, -8, 3, -.15), f.cue(t + F, 'toggle', .35, n)
mo.gaze((8.1, 0, .7), (8.42, .6, .6), (9.04, -.8, .8), (9.2, -.2, .9), (9.42, .2, .9), (9.62, 0, 0)), mo.blink(9.56), mo.happy(9.66, 9.86); leave(mo, 9.88, lx, top); mo.done()

# ================= C2 · the calendar is a grid of o's =======================================
E1_ = 12.62; E, eM, eC = scene('C Calendar', D1, E1_, .5, 1.5)
line(eC, ['and', 'fills', 'your', 'calendar'], [22, 23, 24, 25], 580, 12.36, {1: 'shove', 3: 'slam'}, .05, CAP), line(eC, ['with', 'booked', 'jobs.'], [26, 27, 28], 1480, 12.36, {1: 'slam', 2: 'slam'}, .05, CAP)
SX, SY = (lambda c: 540 + (c - 2) * 180), (lambda r_: 830 + r_ * 165); FALL = 12.24; bits = []
for n, d in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri')): f.text(d, eM, d, SX(n), 746, 30, '#85858A', 'SemiBold', -.02, 'center', on=(D1, 12.3))
for r_ in range(4):
    for c in range(5):
        q = fr(D1 + (c + r_) * .014); s_ = f.shape('Slot', eM, SX(c), SY(r_), stroke='#D9D8DC', width=8, ellipse=(124, 124), on=(q, E1_)); f.keys(s_, s=[(q, 60), (q + 2 * F, 110, 'out'), (q + 5 * F, 100, 'soft')]); bits.append((s_, SX(c), SY(r_)))
HOPS = [(0, 0, 10.46), (1, 1, 10.66), (2, 0, 10.83), (3, 1, 11.05), (4, 0, 11.22), (2, 2, 11.44)]; r = 60
FILLS = [(c, r_, q, 1) for c, r_, q in HOPS] + [(c, r_, q, 0) for (c, r_), q in zip(((0, 1), (1, 0), (3, 2), (4, 1), (0, 2), (2, 1), (4, 2), (1, 3), (2, 3), (3, 3)), (11.49, 11.54, 11.63, 11.67, 11.71, 11.80, 11.84, 11.92, 11.96, 12.03))]
for n, (c, r_, q, by_mo) in enumerate(FILLS):
    q = fr(q); a = q if by_mo else q - 2 * F; g = f.group('Booked', eM, SX(c), SY(r_), on=(a, E1_)); f.shape('Edge', g, 0, 7, fill=LIME_E, ellipse=(132, 132)), f.shape('Disc', g, 0, 0, fill=LIME, ellipse=(132, 132)), f.image('Check', g, 'check', 0, 0, 58, 58); bits.append((g, SX(c), SY(r_)))
    if by_mo: f.keys(g, sx=[(q, 134), (q + 2 * F, 90, 'out'), (q + 4 * F, 105, 'soft'), (q + 6 * F, 100, 'soft')], sy=[(q, 62), (q + 2 * F, 116, 'out'), (q + 4 * F, 95, 'soft'), (q + 6 * F, 100, 'soft')]); hit(q, 0, 10, .15 * (-1) ** n)
    else: slap(g, a, 0, 0, R.uniform(-40, 40), R.uniform(200, 260)); f.keys(g, y=[(a, SY(r_) - 120), (q, SY(r_), 'fall')]); n % 3 or hit(q, 0, 5)
    f.cue(q, 'chip', .28, n)
pill = f.group('Counter', eM, 540, 1585, on=(HOPS[0][2] + .04, E1_)); f.rect('Edge', pill, 0, 7, 372, 80, LIME_E, 40), f.rect('Pill', pill, 0, 0, 372, 80, LIME, 40), f.image('Check', pill, 'check', -140, 0, 38, 38)
cnt = f.text('Count', pill, '1 job booked', -108, 14, 40, LIME_INK, 'Bold', -.02); srt = sorted(q[2] for q in FILLS); f.keys(cnt, txt=[(fr(q), f'{n + 1} job{"s" if n else ""} booked', 'hold') for n, q in enumerate(srt)]); slap(pill, HOPS[0][2] + .04, 0, 0, 10, 180); bits.append((pill, 540, 1585))
DING = fr(12.06); f.keys(pill, y=[(DING, 1585), (DING + 2 * F, 1553, 'out'), (DING + 4 * F, 1590, 'fall'), (DING + 6 * F, 1585, 'soft')]); f.cue(DING, 'ding', .5)
mo = Mo('Mo', eM, r, SX(0), SY(0) + r, (D1, E1_), ground=False); mo.py = [(0, -300)]; mo.px = [(0, SX(0))]
for n, (c, r_, q) in enumerate(HOPS):
    q = fr(q); y = SY(r_) + r - 6
    if n == 0: mo.at(q - 6 * F, SX(c), -200)
    else: mo.at(p + F, SX(pc), py - 4), mo.at((p + q) / 2, None, min(y, py) - (120, 95, 140, 105, 210)[n - 1], (.1, .5, .5, 1)), mo.lean((p + 2 * F, 12 * (1 if c > pc else -1), 'out'), (q, 0, 'soft'))
    mo.at(q, SX(c), None), mo.at(q, None, y, (.5, 0, .9, .6)); mo.squash((q - F, -.18), (q, .34, 'out'), (q + 2 * F, -.17, 'soft'), *(((q + 6 * F, .04, 'soft'), (q + 9 * F, 0, 'soft')) if n == 5 else ())); p, pc, py = q, c, y
mo.gaze((10.0, 0, .7), (10.5, .6, .7), (10.7, .6, -.5), (10.87, .6, .7), (11.08, .6, -.5), (11.26, -.8, .8), (11.5, -.6, -.3), (11.68, .7, -.2), (11.86, 0, .8), (12.04, 0, 0)), mo.blink(11.58), mo.happy(12.08, 12.2)
leave(mo, FALL, SX(2), SY(2) + r - 6); mo.done(); hit(FALL, 0, 14, .3)
R.shuffle(bits); toss(bits, FALL + .02, 60, -500, 90, g=8200, spread=.003, dur=.42)       # he kicks off and the whole month drops

# ================= D1 · around the clock ====================================================
F1_ = 14.70; G, gM, gC = scene('D Clock', E1_, F1_, .5, 1.5); f.cue(12.7, 'swish', .25, .4)
word(gC, 'Works', 540 - width('Works', CAP, 'SemiBold', -.03) / 2, 620, T0(29) - .05, F1_, 'slam', CAP)
for k in range(24):
    a = math.radians(-90 + 15 * k); x, y = 540 + 232 * math.cos(a), 900 + 232 * math.sin(a); q = fr(12.72 + .012 * ((k * 7) % 24)); s_ = f.shape('Hour', gM, x, y, stroke='#CFCED4', width=5, ellipse=(33, 33), on=(q, F1_)); f.keys(s_, s=[(q, 30), (q + 2 * F, 125, 'out'), (q + 5 * F, 100, 'soft')])
    q = fr(13.52 + .80 * (k / 23) ** .9); g = f.group('Lit', gM, x, y, on=(q, F1_)); f.shape('Edge', g, 0, 4, fill=LIME_E, ellipse=(40, 40)), f.shape('Dot', g, 0, 0, fill=LIME, ellipse=(40, 40)); f.keys(g, s=[(q, 175), (q + 2 * F, 88, 'fall'), (q + 4 * F, 100, 'soft')]); k % 3 or f.cue(q, 'tick', .28)
n24 = big(gM, '24/7,', 1200, 230, F1_); q = T0(30) - .10; land(n24[:3], q, 1, 700); land(n24[3:], T0(32) - .10, 1, 700)
r = 140; ML = fr(13.12); mo = Mo('Mo', gM, r, 540, 900 + r, (E1_, F1_), ground=False); mo.py = [(0, -600)]; enter(mo, ML, 540, 900 + r); hit(ML, 0, 15, -.25), f.cue(ML, 'chip', .4, 0)
mo.gaze((12.7, 0, .7), (13.3, 0, -.8), (13.56, .45, -.7), (13.72, .85, 0), (13.88, .5, .7), (14.02, -.4, .8), (14.16, -.85, 0), (14.3, -.4, -.7), (14.44, 0, 0)), mo.blink(13.2, 14.4)
for q, a in ((13.68, 4), (13.95, -5), (14.2, 3)): mo.lean((q, 0), (q + 3 * F, a, 'out'), (q + 7 * F, 0, 'soft'))
leave(mo, 14.58, 540, 900 + r); mo.done()

# ================= D2 · raise? he sits on it ================================================
H1 = 16.42; H, hM, hC = scene('D Raise', F1_, H1, .5, 1.5)
line(hC, ['never', 'asks', 'for', 'a'], [33, 34, 35, 36], 580, H1, {0: 'slam', 1: 'shove'}, .05, CAP)
base = 860 + .864 * 260; SIT = fr(15.94); ra = big(hM, 'raise', 860, 260, H1); pop_up(ra, T0(37) - .10, 1); f.cue(T0(37) - .06, 'swish', .3, .7), hit(T0(37), 0, -10)
for k, (i, X, Y, w, ch) in enumerate(ra):                             # flattened, springs half way back under him, and gives up
    c_ = 1 - abs(X - 540) / 520; f.keys(i, sy=[(SIT - F, 100), (SIT, 44 + 14 * (1 - c_), 'in'), (SIT + 2 * F, 74, 'out'), (SIT + 4 * F, 56, 'soft'), (SIT + 7 * F, 63, 'soft'), (SIT + 10 * F, 60, 'soft')], sx=[(SIT - F, 100), (SIT, 113, 'in'), (SIT + 2 * F, 103, 'out'), (SIT + 5 * F, 108, 'soft')],
        x=[(SIT - F, X), (SIT, X + (X - 540) * .16, 'in'), (SIT + 5 * F, X + (X - 540) * .09, 'soft')], rot=[(SIT - F, 0), (SIT, (X - 540) * .02, 'in'), (SIT + 5 * F, (X - 540) * .008, 'soft')])
r = 118; xh = .546 * 260; st = lambda s_: base - xh * s_ + 8; mo = Mo('Mo', hM, r, 540, st(1), (F1_, H1), ground=False); mo.py = [(0, -700)]
mo.at(SIT - 7 * F, 540, -260), mo.at(SIT - F, None, st(1), (.4, .2, .9, .8)), mo.at(SIT, None, st(.44)), mo.at(SIT + 2 * F, None, st(.74), 'out'), mo.at(SIT + 4 * F, None, st(.56), 'soft'), mo.at(SIT + 7 * F, None, st(.63), 'soft'), mo.at(SIT + 10 * F, None, st(.60), 'soft')
mo.squash((SIT - 2 * F, -.22), (SIT, .36, 'out'), (SIT + 2 * F, -.10, 'soft'), (SIT + 5 * F, .08, 'soft'), (SIT + 9 * F, .02, 'soft')); mo.gaze((14.8, 0, .7), (SIT + 3 * F, 0, 0), (16.12, -.8, 0), (16.26, .8, 0), (16.36, 0, 0)); mo.blink(16.02); mo.done(); hit(SIT, 0, 26, .5, 1), f.cue(SIT, 'stamp', .6, 0)

# ================= D3 · ideas come out like popcorn =========================================
J1 = 18.50; J, jB, jM, jC = scene('D Ideas', H1, J1, 1.6, .5, 1.5)
line(jC, ['never', 'runs', 'out', 'of'], [38, 39, 40, 41], 620, J1, {0: 'slam', 1: 'shove'}, .05, CAP)
ide = big(jM, 'ideas.', 690, 240, J1); land(ide, T0(42) - .13, 1, 620)
IDEAS = ['Summer tune-up promo', '5 signs your AC is failing', 'Before & after: new furnace', 'Heat pump rebate explainer', 'Thermostat meme', 'Holiday heating check', 'Filter reminder email', 'Review reel', 'Duct cleaning myths', 'Winter prep checklist', 'Tech spotlight: Ray', 'AC vs heat pump', 'First cold snap post', 'Maintenance plan promo', 'Smart thermostat tips', 'Emergency line reminder']
r = 130; MY = 1390; mo = Mo('Mo', jM, r, 540, MY, (H1, J1)); mo.squash((H1, 0)); IT = [16.80, 16.93, 17.02, 17.13, 17.19, 17.27, 17.38, 17.42, 17.50, 17.55, 17.63, 17.69, 17.74, 17.83, 17.90, 17.98]
for k, (s_, q) in enumerate(zip(IDEAS, IT)):
    q = fr(q); w = width(s_, 30, 'SemiBold') + 94; g = f.group(s_, jB, 540, MY - r, on=(q, J1)); f.rect('Edge', g, 0, 6, w, 62, '#D2CEDF', 31, shadow=(14, 22, .18)), f.rect('Pill', g, 0, 0, w, 62, '#FFFFFF', 31), f.image('Bulb', g, 'bulb', -w / 2 + 40, 0, 32, 32), f.text(s_, g, s_, -w / 2 + 68, 11, 30, INK, 'SemiBold')
    d = 1 if k % 2 else -1; vx = d * (470, 760, 320, 610, 860, 540, 400, 700)[k % 8]; vy = -(1150, 820, 1330, 980, 1240, 700, 1060, 1290)[(k * 3) % 8]
    ts_ = [q + 2 * F * j for j in range(17)]; f.keys(g, x=[(t, 540 + vx * (t - q) * 1.15) for t in ts_], y=[(t, MY - r + vy * (t - q) + 1500 * (t - q) ** 2) for t in ts_], rot=[(q, -d * 26), (q + .3, d * 3, 'out'), (q + 1.33, d * 30)], s=[(q, 30), (q + 3 * F, 112, 'out'), (q + 6 * F, 98, 'soft'), (q + 1.3, 128)])
    if k % 2 == 0: f.cue(q, 'pop', .2, .9 + (k % 5) * .08)
for q in IT[::2]: mo.squash((q - 2 * F, .13, 'soft'), (q, -.15, 'out'))
mo.squash((IT[-1] + 5 * F, 0, 'soft')); mo.gaze((16.5, 0, 0), (16.7, -.6, -.3), (16.9, -.8, -.2), (17.1, .8, -.3), (17.3, 0, -.7), (18.08, 0, 0)); mo.blink(16.58, 18.06), mo.happy(17.4, 18.04); leave(mo, 18.36, 540, MY); mo.done()
toss(loose(ide), 18.36, 120, -300, 90, g=7000, dur=.14, spread=.004)

# ================= E1 · a team of o's =======================================================
K1 = 21.24; K, kM, kC = scene('E Team', J1, K1, .5, 1.5)
line(kC, ['He’s', 'the', 'best', 'team', 'member'], [43, 44, 45, 46, 47], 820, K1, {2: 'slam', 4: 'shove'}, .05, CAP), line(kC, ['you’ll', 'ever', 'find.'], [48, 49, 50], 894, K1, {2: 'slam'}, .05, CAP)
TX = lambda i: 540 + (i - 3) * 140
TY, IN = 1018, fr(19.16); team = []; f.cue(IN, 'chip', .45, 0)
for n, i in enumerate((2, 5, 0, 6, 1, 4)):                            # they bounce in, not in step
    q = fr(18.54 + n * .06 + R.uniform(0, .02)); g = f.shape('o', kM, TX(i), TY, stroke=INK, width=12, ellipse=(98, 98), on=(q, K1)); team.append((g, TX(i), TY, 98, 'o')); h = 190 - 20 * n
    f.keys(g, y=[(q, TY - 1050), (q + 4 * F, TY, 'fall'), (q + 7 * F, TY - h, 'rise'), (q + 10 * F, TY, 'fall'), (q + 12 * F, TY - h * .22, 'rise'), (q + 14 * F, TY, 'fall')], sy=[(q + 3 * F, 116), (q + 4 * F, 72, 'out'), (q + 6 * F, 106, 'soft'), (q + 9 * F, 106), (q + 10 * F, 84, 'out'), (q + 12 * F, 100, 'soft')], sx=[(q + 3 * F, 92), (q + 4 * F, 118, 'out'), (q + 6 * F, 97, 'soft'), (q + 9 * F, 97), (q + 10 * F, 110, 'out'), (q + 12 * F, 100, 'soft')])
    f.cue(q + 4 * F, 'pop', .22, .7 + i * .07); hit(q + 4 * F, 0, 5)
    d = 1 if i > 3 else -1; a = IN + (abs(i - 3) - 1) * F; f.keys(g, x=[(a, TX(i)), (a + 2 * F, TX(i) + d * 34, 'out'), (a + 5 * F, TX(i) - d * 9, 'soft'), (a + 8 * F, TX(i), 'soft')])       # he drops into the gap and they bump along
    q = fr(T0(45) + (abs(i - 3) - 1) * F); f.keys(g, y=[(q, TY), (q + 3 * F, TY + 26, 'out'), (q + 6 * F, TY + 20, 'soft')]); f.keys(g, s=[(q, 100), (q + 3 * F, 80, 'out'), (q + 6 * F, 86, 'soft')], a=[(q, 100), (q + 3 * F, 34)])        # on "best" they step back
    q = fr(20.62 + abs(i - 3) * 1.5 * F); f.keys(g, y=[(q, TY + 20), (q + 3 * F, TY - 44, 'rise'), (q + 6 * F, TY + 20, 'fall')])                                                  # and give him a wave
r = 58; mo = Mo('Mo', kM, r, 540, TY + 55, (18.9, K1), ground=False); mo.py = [(0, -500)]; enter(mo, IN, 540, TY + 55); hit(IN, 0, 14, .25)
q = fr(T0(45)); f.keys(mo.g, s=[(q, 100), (q + 2 * F, 142, 'out'), (q + 5 * F, 121, 'soft'), (q + 8 * F, 127, 'soft')]); hit(q + F, 0, -9, 0, 1.2)
mo.gaze((18.95, 0, .6), (19.34, -.8, 0), (19.48, .8, 0), (19.62, 0, 0), (20.06, -.7, .1), (20.3, .7, .1), (20.5, 0, 0)), mo.blink(19.72, 20.42), mo.happy(20.6, 21.02), mo.hop(20.66, 540, TY + 55, 38, .28, .16, .2); leave(mo, 21.12, 540, TY + 55); mo.done()

# ================= E2 · the best hire =======================================================
N1 = 23.24; N, nM, nC = scene('E Hire', K1, N1, .5, 1.5)
line(nC, ['The', 'best'], [51, 52], 620, N1, {1: 'slam'}, .05, CAP), line(nC, ['you’ll', 'ever', 'make.'], [54, 55, 56], 990, N1, {2: 'slam'}, .05, CAP)
hi = big(nM, 'hire', 640, 260, N1); land(hi, T0(53) - .14, 1, 700); HIRED = fr(T0(53) + .06)
disc = f.group('Lime disc', nM, 540, 1290, on=(21.36, N1)); f.shape('Edge', disc, 0, 12, fill=LIME_E, ellipse=(380, 380), shadow=(24, 36, .16)), f.shape('Face', disc, 0, 0, fill=LIME, ellipse=(380, 380))
f.keys(disc, y=[(21.36, 2200), (21.62, 1255, (.1, .6, .4, 1)), (21.75, 1290, 'fall'), (HIRED, 1290), (HIRED + 2 * F, 1318, 'out'), (HIRED + 5 * F, 1280, 'soft'), (HIRED + 8 * F, 1290, 'soft')], rx=[(21.36, 250), (21.75, 0, 'lin'), (HIRED, 0), (HIRED + 2 * F, 24, 'out'), (HIRED + 5 * F, -9, 'soft'), (HIRED + 9 * F, 0, 'soft')], rot=[(21.36, -30), (21.75, 0, 'out')])        # flipped up like a coin
f.cue(21.4, 'swish', .3, .5), f.cue(21.75, 'chip', .35, 1), hit(21.75, 0, 9), hit(HIRED, 0, 18, .3), f.cue(HIRED, 'check', .5, 1)
r = 120; mo = Mo('Mo', nM, r, 540, 1290 + r, (21.5, N1), ground=False); mo.py = [(0, -700)]; enter(mo, HIRED, 540, 1290 + r); mo.at(HIRED + 2 * F, None, 1290 + r + 20, 'out'), mo.at(HIRED + 5 * F, None, 1290 + r - 8, 'soft'), mo.at(HIRED + 8 * F, None, 1290 + r, 'soft')
mo.gaze((21.6, 0, .6), (22.12, 0, -.6), (22.36, 0, 0), (22.98, 0, .8)), mo.blink(22.3, 22.92), mo.happy(22.42, 22.88), mo.hop(22.50, 540, 1290 + r, 60, .26, .14, .18); leave(mo, 23.12, 540, 1290 + r); mo.done()

# ================= F · click the link below =================================================
Q1 = 25.78; Q, qM, qC = scene('F Today', N1, Q1, .5, 1.5)
line(qC, ['Click', 'the', 'link', 'below'], [57, 58, 59, 60], 620, Q1, {0: 'slam', 3: 'slam'}, .05, CAP), line(qC, ['to', 'get', 'started'], [61, 62, 63], 694, Q1, {2: 'shove'}, .05, CAP)
td = big(qM, 'today.', 760, 240, Q1, (1,)); TOD = fr(T0(64) + .06); land(td, T0(64) - .13, 1, 640); jolt(td, TOD + 3 * F, td[1][1], 34)
r = 76; tx, ty = td[1][1], 760 + .591 * 240 + r; mo = Mo('Mo', qM, r, 540, 1310, (N1, Q1)); mo.py = [(0, -500)]; enter(mo, fr(23.52), 540, 1310); hit(23.52, 0, 12, -.2), f.cue(23.52, 'chip', .4, 0)
mo.gaze((23.3, 0, .6), (23.66, 0, -.7), (24.06, 0, .9), (24.62, 0, .9), (24.72, -.3, -.9), (25.2, 0, 0)), mo.blink(23.7, 24.5), mo.happy(25.3, 25.56)
mo.hop(T0(60) + .02, 540, 1310, 120, .24, .2, .3)                     # stamps his foot: down there
f.cue(T0(60) + .26, 'chip', .35, 0), hit(T0(60) + .26, 0, 16, .3)
a = fr(24.80); mo.squash((a - 4 * F, 0), (a - F, .24, 'soft'), (a, .26), (a + F, -.28, 'out'), (TOD + 2 * F, -.1), (TOD + 3 * F, .3, 'out'), (TOD + 6 * F, -.1, 'soft'), (TOD + 9 * F, 0, 'soft'))
mo.at(a, 540, 1310), mo.at(a + 5 * F, None, 560, (.1, .5, .5, 1)), mo.at(TOD + 3 * F, tx, None, 'lin'), mo.at(TOD + 3 * F, None, ty, (.5, 0, .9, .6)); mo.lean((a, 0), (a + 4 * F, -14, 'out'), (TOD + 3 * F, 5, 'soft'), (TOD + 7 * F, 0, 'soft')); hit(TOD + 3 * F, 3, 18, .35), f.cue(TOD + 3 * F, 'chip', .45, 0)
leave(mo, 25.68, tx, ty); mo.done(); f.kf[(mo.shade, 'opacity')] = {}; f.key(mo.shade, 'opacity', [(23.3, 0), (23.52, 100), (24.30, 100), (24.40, 45), (24.50, 100), (a, 100), (a + 3 * F, 0)])       # no shadow once he is up in the word

# ================= G · the name =============================================================
U, uM = scene('G Logo', Q1, DUR, .5); WS = 128; ww = width('personaos', WS, 'Bold', -.045); wx = 540 - (104 + 55 + ww) / 2; wb = 884 + .864 * WS; LANDS = fr(26.22); L = []
for n, ch in enumerate('personaos'):
    x, w = wx + 159 + width('personaos'[:n], WS, 'Bold', -.045), width(ch, WS, 'Bold', -.045); i = f.text(ch, uM, ch, x, wb, WS, INK, 'Bold', -.045, on=(0, DUR)); f.acts[-1]['transform'].update(anchorPoint=[w / 2, 0], position=[x + w / 2, wb]); L.append((i, x + w / 2, wb, w, ch))
pop_up(L, 25.79, 1, [4, 3, 5, 2, 6, 1, 7, 0, 8]); f.cue(25.81, 'swish', .25, .6)
AST = lambda r_, p=3: [M(r_, 0)] + [L_(r_ * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), r_ * math.copysign(abs(math.sin(a)) ** p, math.sin(a))) for a in [math.radians(3 * k) for k in range(1, 120)]] + [{'type': 'close'}]
from ts import L as L_
sk = f.shape('Sparkle', uM, wx + 52, 943, path=AST(52), fill=VIOLET, on=(LANDS + 2 * F, DUR)); q = LANDS + 2 * F       # his landing knocks the spark out of it
f.keys(sk, s=[(q, 30), (q + 3 * F, 128, 'out'), (q + 6 * F, 92, 'soft'), (q + 9 * F, 100, 'soft')], rot=[(q, -120), (q + 4 * F, 14, 'out'), (q + 8 * F, -4, 'soft'), (q + 11 * F, 0, 'soft')]); f.cue(q, 'shimmer', .55)
r = 75; mt = wb - .546 * WS + 4; mx = L[5][1]
for i, X, Y, w, ch in L:                                              # the word gives under him, letter by letter
    k = max(0, 1 - abs(X - mx) / 330); a = LANDS + abs(X - mx) / 130 * F
    f.keys(i, sy=[(LANDS - F, 100), (a, 100), (a + F, 100 - 42 * k, 'out'), (a + 4 * F, 100 + 12 * k, 'soft'), (a + 7 * F, 100 - 4 * k, 'soft'), (a + 10 * F, 100, 'soft')], y=[(a, Y), (a + 2 * F, Y + 9 * k, 'out'), (a + 5 * F, Y - 5 * k, 'soft'), (a + 9 * F, Y, 'soft')])
mo = Mo('Mo', uM, r, mx, mt, (Q1, DUR), ground=False); mo.py = [(0, -500)]; enter(mo, LANDS, mx, mt); mo.at(LANDS + F, None, mt + 26, 'out'), mo.at(LANDS + 4 * F, None, mt - 8, 'soft'), mo.at(LANDS + 7 * F, None, mt, 'soft'); hit(LANDS, 0, 16, .25), f.cue(LANDS, 'bloop', .45)
mo.gaze((25.8, 0, .7), (26.40, 0, 0), (26.56, .8, -.1)), mo.happy(26.38, 26.54); H_ = fr(26.67)
mo.squash((H_ - 4 * F, 0), (H_ - F, .22, 'soft'), (H_, .24), (H_ + F, -.24, 'out'), (H_ + 6 * F, 0, 'soft')), mo.at(H_, mx, mt), mo.at(H_ + 5 * F, None, mt - 260, (.1, .5, .5, 1)), mo.at(H_ + 11 * F, mx + 900, None), mo.at(H_ + 11 * F, None, mt + 60, (.5, 0, .9, .6)), mo.lean((H_, 0), (H_ + 4 * F, 16, 'out'), (H_ + 11 * F, 60)), mo.done(), f.cue(H_, 'swish', .3, .3)

finish()

if __name__ == '__main__':
    main(f, 'mo-is-the-o')
