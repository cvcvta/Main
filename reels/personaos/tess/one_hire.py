#!/usr/bin/env python3
"""One hire, built natively in Tesseract. The picture is a mostly still frame held by hand; the things in it do the moving.
    python3 one_hire.py            writes out/one-hire.tsrct (and out/cues.json for the sound)"""
from kit import *

DUR = 32.3
f, R, cam = start(DUR, 30.9)
import kit
SWAY = kit.SWAY

# ================= 1 · the invoice ==========================================================
A_END = 3.92
A = f.group('1 Invoice', cam, on=(0, A_END))
aB, aC = plane('Card plane', A, .5), plane('Words plane', A, 1.6)
BANG = 3.42                                                          # Mo arrives and knocks all of it off the page
l1 = line(aC, ['Stop', 'wasting', 'your', 'money'], [0, 1, 2, 3], 0, A_END, {0: 'slam', 3: 'slam'}, .12)
l2 = line(aC, ['on', 'overseas', 'agencies.'], [4, 5, 6], 1, A_END, {1: 'shove', 2: 'shove'}, .07)
t = fr(.29)
inv = card('Invoice', aB, 540, 970, 860, 820)
base_y = [(0, 2560), (t, 2560, 'hold'), (t + 5 * F, 944, (.1, .7, .4, 1)), (t + 8 * F, 978, 'soft'), (t + 11 * F, 970, 'soft')]
inv_rot = [(t, 11), (t + 5 * F, -2.6, 'out'), (t + 9 * F, .5, 'soft'), (t + 12 * F, -.7, 'soft')]
f.cue(t + .02, 'swish', .3, .4), hit(t + 5 * F, 0, -13, -.3)
f.shape('Seal', inv, -326, -310, fill='#F1ECFD', ellipse=(88, 88)); f.image('Globe', inv, 'globe', -326, -310, 52, 52)
f.text('From', inv, 'Overseas agency', -258, -312, 44, INK, 'Bold', -.02), f.text('Number', inv, 'Invoice #2047 · monthly', -258, -274, 26, '#8E8D96', 'Medium')
for y in (-148, -48, 52): f.rect('Rule', inv, 0, y, 740, 2, '#EFEDE8')
for n, (a, b, tt) in enumerate((('Monthly retainer', '$3,500', .62), ('Ad management', '$1,000', .79), ('Rush revisions', '$350', .90))):
    row = f.group(a, inv, 0, -166 + n * 100, on=(tt, A_END))
    f.text(a, row, a, -370, 0, 38, INK, 'Medium', -.01), f.text(b, row, b, 370, 0, 38, INK, 'SemiBold', -.01, 'right')
    f.keys(row, x=[(tt, -70 if n % 2 else 60), (tt + 2 * F, 5, 'out'), (tt + 5 * F, 0, 'soft')])
    inv_rot += [(tt, -.7), (tt + F, -.7 + (.5, -.6, .4)[n], 'out'), (tt + 4 * F, -.7, 'soft')]
    f.cue(tt, 'tick', .4)
f.text('Due', inv, 'Total due', -370, 142, 32, '#5F5E68', 'SemiBold', on=(1.0, A_END))
COUNT = [(1.02, '$350'), (1.10, '$1,350'), (1.17, '$1,890'), (1.26, '$2,640'), (1.34, '$3,120'), (1.44, '$3,500'), (1.56, '$4,180'), (1.70, '$4,500'), (1.88, '$4,850')]
tot = f.text('Total', inv, '$350', -370, 296, 168, INK, 'Bold', -.05, on=(1.02, A_END))
f.keys(tot, txt=[(a, s, 'hold') for a, s in COUNT], y=sum(([(a, 288), (a + F, 299, 'out'), (a + 2 * F, 296)] for a, s in COUNT), []))
f.text('Per month', inv, '/mo', -370 + width('$4,850', 168, 'Bold', -.05) + 6, 296, 48, '#5F5E68', 'SemiBold', on=(1.93, A_END))
hit(1.88 + F, 0, 8, .2), f.cue(1.0, 'cash', .45)
STR = fr(T1(6) - .06)
st = f.rect('Strike', inv, -8, 243, 764, 15, INK, 7, on=(STR, A_END), anchor=(0, 7.5)); f.keys(st, x=[(STR, -390)], sx=[(STR, 4), (STR + 2 * F, 72, 'in'), (STR + 4 * F, 103, 'out'), (STR + 6 * F, 100, 'soft')], rot=[(STR, -3.4), (STR + 4 * F, -1.1, 'out')])
inv_rot += [(STR, -.7), (STR + 3 * F, 1.7, 'out'), (STR + 7 * F, -.2, 'soft'), (STR + 10 * F, .3, 'soft')]
hit(STR + 3 * F, 9, -3, .35), f.cue(STR + .04, 'stamp', .6)
for n, (x, tt, vx, vy, sp) in enumerate(((620, 1.12, 330, -2350, 210), (780, 1.36, 560, -2050, -260), (520, 1.60, -240, -2500, 160), (820, 1.86, 420, -2300, 300))):      # the money leaves
    b = f.group('Bill', aC, x, 1230, on=(tt, tt + 1.5)); f.rect('Note', b, 0, 0, 158, 88, '#F4F1E8', 10, stroke=('#DCD5C2', 2.5), shadow=(20, 22, .22)), f.text('$', b, '$', 0, 17, 48, '#6A6350', 'ExtraBold', align='center')
    toss([(b, x, 1230)], tt, vx, vy, sp, g=2900, dur=1.45)
    f.keys(b, s=[(tt, 60), (tt + 4 * F, 112, 'out'), (tt + 1.4, 150)], ry=[(tt, 0), (tt + .5, 70 * (-1) ** n), (tt + 1.0, -50 * (-1) ** n), (tt + 1.45, 60)])
# knocked away
hx = [(0, 540), (BANG, 540), (BANG + F, 430, 'out'), (BANG + 4 * F, -10), (BANG + 8 * F, -760, 'lin')]
inv_rot += [(BANG - F, .3), (BANG + 2 * F, -13, 'out'), (BANG + 8 * F, -52)]
base_y += [(BANG, 970), (BANG + 4 * F, 930, 'rise'), (BANG + 8 * F, 1080, 'fall')]
f.keys(inv, x=hx, y=base_y, rot=sorted({fr(k[0]): k for k in inv_rot}.values(), key=lambda k: k[0]))
toss(sorted(l1 + l2, key=lambda q: -q[1]), BANG + .02, -2300, -950, -330, dur=.5, spread=.012)
hit(BANG, -30, 6, -1.1, 3), f.cue(BANG, 'stamp', .7), f.cue(BANG - .1, 'whoosh', .35, .2)

# ================= 2 · Mo and the dial ======================================================
B0, B1 = 3.2, 7.60
B = f.group('2 Mo', cam, on=(B0, B1))
bD, bC = plane('Dial plane', B, .3), plane('Words plane', B, 1.6)
DIAL = 4.13
dial = f.group('Dial', bD, 540, 1060, on=(DIAL, B1))
for k in range(0, 55):
    a = math.radians(135 + k * 5); r0, r1 = 316, 332 if k % 5 else 344
    tk = f.shape('Tick', dial, 0, 0, path=[M(r0 * math.cos(a), r0 * math.sin(a)), L(r1 * math.cos(a), r1 * math.sin(a))], stroke='#BDBBC4', width=3.2, on=(DIAL + .012 * k, B1), mb=False)
f.shape('Track', dial, 0, 0, path=arc(366, 135, 405), stroke='#E6E0F6', width=15)
arcL = f.shape('Level', dial, 0, 0, path=arc(366, 135, 405), stroke=VIOLET, width=15, trim=0)
HOT = fr(T0(14) - .02)
f.keys(arcL, trim=[(DIAL, 0), (DIAL + 5 * F, 71, 'out'), (DIAL + 8 * F, 58.5, 'soft'), (DIAL + 11 * F, 62, 'soft'), (HOT, 62), (HOT + 3 * F, 76.5, 'out'), (HOT + 6 * F, 70.8, 'soft'), (HOT + 9 * F, 72, 'soft')])
f.keys(dial, s=[(DIAL, 74), (DIAL + 3 * F, 104, 'out'), (DIAL + 6 * F, 99, 'soft'), (DIAL + 8 * F, 100, 'soft')], rot=[(DIAL, -38), (DIAL + 4 * F, 5, 'out'), (DIAL + 8 * F, 0, 'soft'), (HOT, 0), (HOT + 2 * F, 3, 'out'), (HOT + 6 * F, 0, 'soft')])
deg = f.text('Temperature', bD, '62°', 540 + 4, 1060 + 352, 66, INK, 'Bold', -.03, 'center', on=(DIAL + .2, B1), center=True)
f.keys(deg, txt=[(DIAL + .2, '58°', 'hold'), (DIAL + .29, '61°', 'hold'), (DIAL + .42, '62°', 'hold')] + [(HOT + k * F, s, 'hold') for k, s in ((0, '64°'), (1, '67°'), (2, '70°'), (4, '71°'), (6, '72°'))], s=[(HOT, 100), (HOT + 2 * F, 122, 'out'), (HOT + 6 * F, 100, 'soft')])
f.cue(DIAL + .02, 'bloop', .5), f.cue(HOT, 'toggle', .45, 1)
mo = Mo('Mo', bD, 250, 1720, 1310, (B0, B1 + .1))
mo.at(BANG - 5 * F, 1720), mo.at(BANG, 880, None, (.4, .2, .8, .8)), mo.at(BANG + 5 * F, 452, None, (.1, .5, .4, 1)), mo.at(BANG + 9 * F, 566, None, 'io'), mo.at(BANG + 13 * F, 540, None, 'soft')
mo.lean((BANG - 5 * F, -16), (BANG, -20), (BANG + 2 * F, 12, 'out'), (BANG + 5 * F, 15, 'soft'), (BANG + 9 * F, -7, 'soft'), (BANG + 13 * F, 0, 'soft'))
mo.squash((BANG - F, -.06), (BANG, -.26, 'out'), (BANG + 2 * F, .07, 'soft'), (BANG + 5 * F, -.05, 'soft'), (BANG + 9 * F, 0, 'soft'))
mo.gaze((3.3, -.9, 0), (3.72, 0, 0), (4.02, .1, -.75), (4.38, 0, 0), (4.74, 0, -.9), (5.35, 0, -.55), (6.0, .15, 0), (HOT - .05, .85, -.35), (6.95, 0, 0)), mo.blink(3.86, 4.45, 6.62), mo.happy(6.9, 7.28)
# "Mo." comes down letter by letter
MO = fr(T0(8) - .1)
xs = 540 - width('Mo.', 250, 'Bold', -.055) / 2; let = []
for n, (ch, d, tilt) in enumerate((('M', 0, -7), ('o', 2, 9), ('.', 5, 40))):
    w = width(ch, 250, 'Bold', -.055); a = MO + d * F
    i = f.text(ch, bC, ch, xs, 372, 250, INK, 'Bold', -.055, on=(a, B1), anchor=None, center=True); Y = 372 - 90; X = xs + w / 2
    k = [(a, Y - 520), (a + 3 * F, Y + 6, 'fall'), (a + 5 * F, Y - (22, 34, 60)[n], 'rise'), (a + 7 * F, Y, 'fall'), (a + 8 * F, Y - (0, 4, 14)[n], 'rise'), (a + 10 * F, Y, 'fall')]
    f.keys(i, y=k, sy=[(a + 2 * F, 112), (a + 3 * F, 74, 'out'), (a + 5 * F, 104, 'soft'), (a + 7 * F, 95, 'soft'), (a + 9 * F, 100, 'soft')], sx=[(a + 2 * F, 95), (a + 3 * F, 116, 'out'), (a + 5 * F, 98, 'soft'), (a + 7 * F, 100, 'soft')], rot=[(a, tilt * 2), (a + 3 * F, tilt * .4, 'lin'), (a + 7 * F, 0, 'soft')])
    let.append((i, X, Y)); hit(a + 3 * F, 0, (15, 9, 4)[n], (.2, -.2, 0)[n]); f.cue(a + 3 * F, 'stamp' if n == 0 else 'pop', (.45, .3, .2)[n], 1)
    xs += w
# he jumps and heads the word off the page
HEAD = fr(4.90)
mo.squash((HEAD - 8 * F, 0), (HEAD - 4 * F, .20, 'soft'), (HEAD - 2 * F, .23), (HEAD - F, -.22, 'out'), (HEAD + 2 * F, -.10), (HEAD + 3 * F, .16, 'out'), (HEAD + 5 * F, 0, 'soft'), (HEAD + 8 * F, -.16, 'in'), (HEAD + 9 * F, .20, 'out'), (HEAD + 12 * F, -.09, 'soft'), (HEAD + 15 * F, .03, 'soft'), (HEAD + 18 * F, 0, 'soft'))
mo.at(HEAD - 2 * F, None, 1310), mo.at(HEAD + 3 * F, None, 830, (.1, .6, .6, 1)), mo.at(HEAD + 9 * F, None, 1310, (.4, 0, .9, .6))
for n, (i, X, Y) in enumerate(let): toss([(i, X, Y)], HEAD + 3 * F + n * .01, (-820, 160, 900)[n], (-3500, -3900, -3300)[n], (-430, 260, 700)[n], g=5200, dur=.7)
hit(HEAD + 3 * F, 0, -20, .3, 1.5), hit(HEAD + 9 * F, 0, 18, -.2), f.cue(HEAD + 3 * F, 'pop', .5, .8), f.cue(HEAD + 9 * F, 'chip', .4, 0)
line(bC, ['The', 'AI', 'growth', 'agent'], [9, 10, 11, 12], 0, B1, {2: 'slam'}, .02)
line(bC, ['for', 'HVAC', 'companies.'], [13, 14, 15], 1, B1, {1: 'slam'})
UP = fr(7.40)                                                        # out through the top
mo.squash((UP - 5 * F, 0), (UP - 2 * F, .23, 'soft'), (UP, .25), (UP + F, -.34, 'out')), mo.at(UP, None, 1310), mo.at(UP + 5 * F, None, -420, (.2, .4, .7, .9))
f.keys(deg, y=[(UP, 1412 - 24), (UP + F, 1412 - 12, 'out'), (UP + 5 * F, 1412 - 24, 'soft')]); f.cue(UP, 'swish', .4, .2)
mo.done()

# ================= 3 · the ad ===============================================================
C0, DROP = 7.60, 10.10
C = f.group('3 Ad', cam, on=(C0, 10.75))
cB, cC = plane('Card plane', C, .5), plane('Words plane', C, 1.6)
ad = card('Ad', cB, 540, 1300, 860, 740, anchor=(0, 370)); L2 = lambda x, y: (x - 430, y - 370)
ld = fr(7.83)                                                        # he lands on the card's corner and it tips under him
tip = [(0, -.8), (ld, -.8), (ld + 2 * F, 4.6, 'out'), (ld + 5 * F, -1.9, 'soft'), (ld + 8 * F, 1.2, 'soft'), (ld + 12 * F, .5, 'soft')]
dyc = [(ld, 1300), (ld + 2 * F, 1328, 'out'), (ld + 5 * F, 1292, 'soft'), (ld + 9 * F, 1300, 'soft')]
f.shape('Avatar', ad, -358, -308, fill='#1D2B45', ellipse=(64, 64)), f.image('Snow', ad, 'snow', -358, -308, 40, 40)
f.text('Advertiser', ad, 'Your HVAC Co.', -308, -310, 34, INK, 'Bold', -.015), f.text('Sponsored', ad, 'Sponsored', -308, -280, 24, '#8E8D96', 'Medium')
f.rect('Art', ad, 0, -90, 860, 320, '#EAF2FF', grad=([0, 0], [600, 320], [(0, '#D9E8FF'), (.75, '#F3F7FF'), (1, '#F3F7FF')]))
f.shape('Dial track', ad, 0, -78, path=arc(112, 135, 405), stroke='#DCD3F6', width=9), f.shape('Dial level', ad, 0, -78, path=arc(112, 135, 329), stroke=VIOLET, width=9), f.text('72', ad, '72°', 2, -62, 46, INK, 'Bold', -.03, 'center')


def typed(g, s, x, y, size, weight, color, t0, bursts, end, caret_end, track=-.03):
    """typed by a person: bursts, a stumble, a rest. bursts: (letters, seconds a letter, rest after)"""
    keys, t, n, times = [], t0, 0, []
    for cnt, dt, rest in bursts:
        for _ in range(cnt):
            if n >= len(s): break
            n += 1; keys.append((t, s[:n])); times.append(t); t += dt * R.uniform(.7, 1.35)
        t += rest
    dedup = {}
    for a, b in keys: dedup[fr(a)] = b
    i = f.text(s, g, ' ', x, y, size, color, weight, track, on=(t0, end), mb=False)
    f.keys(i, txt=[(a, b, 'hold') for a, b in sorted(dedup.items())])
    c = f.rect('Caret', g, x, y - .36 * size, max(4, size * .09), size * 1.06, VIOLET, 2, on=(t0 - .15, caret_end), mb=False)
    f.keys(c, x=[(t0 - .15, x + 3, 'hold')] + [(a, x + width(b, size, weight, track) + size * .1, 'hold') for a, b in sorted(dedup.items())])
    return i, c, times


_, _, k1 = typed(ad, 'AC not keeping up?', *L2(44, 552), 56, 'Bold', INK, 8.36, ((3, .035, .06), (4, .04, .07), (8, .026, .04), (3, .045, 0)), 11, 9.0)
_, _, k2 = typed(ad, 'Same-day repair from local pros.', *L2(46, 598), 32, 'Medium', '#5F5E68', 9.06, ((9, .015, .03), (12, .012, .02), (11, .014, 0)), 11, 9.75, 0)
for n, q in enumerate(k1): f.cue(q, 'key', .22, n)
for n, q in enumerate(k2[::3]): f.cue(q, 'key', .14, n)
for n, (ic, q) in enumerate((('g', 9.20), ('f', 9.29), ('i', 9.47))):
    x, y = L2(66 + n * 150, 670); q = fr(q)
    i = f.image(ic, ad, ic, x, y, 48, 48); f.keys(i, a=[(0, 26), (q, 100, 'hold')], s=[(q, 100), (q + F, 132, 'out'), (q + 5 * F, 100, 'soft')])
    b = f.group('Live', ad, x + 68, y, on=(q + F, 11)); f.rect('Tag', b, 0, 0, 78, 40, LIME, 20), f.text('Live', b, 'Live', 0, 8, 22, LIME_INK, 'Bold', 0, 'center'); slap(b, q + F, 0, 0, (-24, 18, -15)[n], 210, rest=(-4, 3, -2)[n]); f.cue(q + 2 * F, 'toggle', .4, n)
    tip += [(q + 2 * F, .5), (q + 3 * F, .5 + (.5, -.4, .6)[n], 'out'), (q + 6 * F, .5, 'soft')]
PR = fr(9.98); bx, by = L2(721, 670)
line(cC, ['He', 'writes', 'your', 'ads,'], [16, 17, 18, 19], 0, 10.7, {1: 'shove', 3: 'slam'})
line(cC, ['runs', 'them,'], [20, 21], 1, 10.7, {0: 'shove'})
tip += [(PR, .5), (PR + F, 1.4, 'out'), (PR + 4 * F, .2, 'soft')]
f.keys(ad, rot=sorted({fr(k[0]): k for k in tip}.values(), key=lambda k: k[0]), y=[(0, 1300)] + dyc)
mo = Mo('Mo', cB, 78, 846, 562, (C0, 10.75), ground=False)
mo.py = [(0, -80)]; mo.at(ld - 5 * F, None, -80), mo.at(ld, None, 556, (.5, .2, .9, .8)), mo.at(ld + 2 * F, None, 606, 'out'), mo.at(ld + 5 * F, None, 545, 'soft'), mo.at(ld + 9 * F, None, 566, 'soft')
mo.squash((ld - F, -.26), (ld, .34, 'out'), (ld + 3 * F, -.14, 'soft'), (ld + 6 * F, .06, 'soft'), (ld + 9 * F, 0, 'soft')), mo.lean((ld, 0), (ld + 3 * F, 15, 'out'), (ld + 7 * F, -7, 'soft'), (ld + 12 * F, 0, 'soft'))
mo.gaze((7.7, 0, .6), (8.1, 0, 0), (8.34, -.8, .7), (8.75, -.3, .75), (9.12, -.8, .8), (9.6, .3, .8), (10.12, 0, .9)), mo.blink(8.2, 8.98), mo.happy(9.52, 9.8), mo.done()
hit(ld, 3, 17, .4), f.cue(ld, 'chip', .45, 0)
bk = f.group('Book now', cB, 540 + bx, 1300 - 370 + by + 370 - 370, on=(C0, DROP)); f.rect('Edge', bk, 0, 6, 212, 80, '#34323E', 40), f.rect('Pill', bk, 0, 0, 212, 80, INK, 40), f.text('Book now', bk, 'Book now', 0, 11, 30, '#FFFFFF', 'Bold', 0, 'center')
BX, BY = 540 + bx, 930 + by
f.keys(bk, x=[(0, BX)], y=[(0, BY), (ld, BY), (ld + 2 * F, BY + 44, 'out'), (ld + 5 * F, BY - 14, 'soft'), (ld + 9 * F, BY + 3, 'soft')], s=[(PR - F, 100), (PR, 88, 'out'), (PR + 2 * F, 108, 'out'), (PR + 3 * F, 104, 'soft')], rot=[(0, 0)])
cursor(cC, [(9.36, 1180, 1660, 'lin'), (9.62, BX + 60, BY - 22, 'out'), (9.80, BX + 26, BY + 22, 'soft'), (PR - F, BX + 22, BY + 14, 'soft'), (PR + 5 * F, BX + 40, BY + 30, 'soft'), (PR + 12 * F, 1300, BY + 420, 'in')], PR, 10.6)
# the button breaks off, the frame drops after it and overshoots
TI = [(0, 0), (DROP + F, 0), (DROP + 6 * F, -1980, (.55, 0, .75, .8))]
f.keys(C, y=TI)

# ================= 4 · the week =============================================================
W0, FLIP = 10.1, 13.04
W = f.group('4 Week', cam, on=(W0, FLIP + 2 * F))
f.keys(W, y=[(0, 1900), (DROP + F, 1900), (DROP + 6 * F, 70, (.5, .1, .7, .85)), (DROP + 9 * F, -34, 'out'), (DROP + 12 * F, 9, 'soft'), (DROP + 15 * F, 0, 'soft')])
wB, wC = plane('Card plane', W, .5), plane('Words plane', W, 1.6)
cal = card('Week', wB, 540, 1020, 1000, 1000)
f.text('This week', cal, 'This week', -450, -394, 52, INK, 'Bold', -.03)
for n, d in enumerate(('MON', 'TUE', 'WED', 'THU', 'FRI')): f.text(d, cal, d, -290 + n * 172 + 1, -316, 24, '#8E8D96', 'Bold', .12, 'center')
for n, d in enumerate(('8a', '10a', '1p', '3p')): f.text(d, cal, d, -470, -250 + n * 190, 24, '#8E8D96', 'SemiBold')
for c in range(5):
    for r in range(4): f.rect('Slot', cal, -290 + c * 172, -202 + r * 190, 160, 176, '#F1F0EC', 20)
SPL = fr(DROP + 9 * F)                                               # the button lands in Monday, 8 a.m. and is the first job
JOBS = [(0, 0, 'AC tune-up'), (2, 1, 'Furnace repair'), (4, 0, 'Heat pump install'), (1, 2, 'Duct cleaning'), (3, 3, 'Thermostat install'), (0, 2, 'AC repair'), (2, 3, 'Mini-split install'), (4, 2, 'Boiler service'), (1, 0, 'Filter change'), (3, 1, 'Emergency heat'), (0, 3, 'Maintenance plan'), (2, 0, 'AC install'), (4, 3, 'Air quality check'), (1, 1, 'Vent cleaning'), (3, 0, 'AC tune-up'), (0, 1, 'Furnace tune-up')]
JT = [SPL] + [fr(q) for q in (10.71, 10.80, 10.96, 11.04, 11.09, 11.25, 11.43, 11.48, 11.54, 11.62, 11.66, 11.75, 11.80, 11.84, 11.92)]
shake_x, shake_y, wr = [(0, 540)], [(0, 1020)], [(0, .4)]
for n, ((c, r, s), q) in enumerate(zip(JOBS, JT)):
    x, y = -290 + c * 172, -202 + r * 190; g = f.group(s, cal, x, y, on=(q - 2 * F if n else q, 13.3))
    f.rect('Edge', g, 0, 7, 160, 176, LIME_E, 20), f.rect('Note', g, 0, 0, 160, 176, LIME, 20)
    sz = 22 if 'Maint' in s else 25; row, y0 = '', -49
    for w in s.split(' '):
        if row and width(row + ' ' + w, sz, 'Bold', -.01) > 132: f.text(row, g, row, -64, y0, sz, LIME_INK, 'Bold', -.01); y0 += 28; row = w
        else: row = (row + ' ' + w).strip()
    f.text(row, g, row, -64, y0, sz, LIME_INK, 'Bold', -.01), f.text('Booked', g, 'BOOKED', -64, 70, 18, LIME_INK, 'ExtraBold', .1)
    if n:
        d = R.choice((-1, 1)); slap(g, q - 2 * F, x, y, d * R.uniform(14, 30), R.uniform(190, 250), rest=R.uniform(-2.2, 2.2))
        f.keys(g, x=[(q - 2 * F, x + d * R.uniform(30, 110)), (q, x, 'fall')], y=[(q - 2 * F, y + R.uniform(40, 170)), (q, y, 'fall')])
    else: f.keys(g, sx=[(q, 130), (q + 2 * F, 88, 'out'), (q + 4 * F, 106, 'soft'), (q + 6 * F, 100, 'soft')], sy=[(q, 48), (q + 2 * F, 118, 'out'), (q + 4 * F, 94, 'soft'), (q + 6 * F, 100, 'soft')])
    k = 1 if n else 2.4
    if n in (0, 1, 3, 6, 7, 10, 12, 15): shake_y += [(q, 1020), (q + F, 1020 + 6 * k, 'out'), (q + 3 * F, 1020, 'soft')]; wr += [(q, .4), (q + F, .4 + .22 * k * (-1) ** n, 'out'), (q + 3 * F, .4, 'soft')]
    f.cue(q, 'chip', .3 if n else .5, n)
pill = f.group('Counter', cal, 268, -424, on=(SPL + 2 * F, 13.3)); f.rect('Edge', pill, 0, 7, 420, 84, LIME_E, 42), f.rect('Pill', pill, 0, 0, 420, 84, LIME, 42), f.image('Check', pill, 'check', -160, 0, 40, 40)
cnt = f.text('Count', pill, '1 job booked', -128, 16, 44, LIME_INK, 'Bold', -.02); f.keys(cnt, txt=[(q, f'{n + 1} job{"s" if n else ""} booked', 'hold') for n, q in enumerate(JT)])
slap(pill, SPL + 2 * F, 0, 0, 14, 180); DING = fr(12.06); f.key(pill, 'positionY', [(DING, -424), (DING + 2 * F, -452, 'out'), (DING + 4 * F, -420, 'fall'), (DING + 6 * F, -424, 'soft')]); f.cue(DING, 'ding', .55)
line(wC, ['and', 'fills', 'your', 'calendar'], [22, 23, 24, 25], 0, FLIP, {1: 'shove', 3: 'slam'})
line(wC, ['with', 'booked', 'jobs.'], [26, 27, 28], 1, FLIP, {1: 'slam', 2: 'slam'})
fb = f.group('Falling button', cam, BX, BY, on=(DROP, SPL)); f.rect('Edge', fb, 0, 6, 212, 80, '#34323E', 40); fp = f.rect('Pill', fb, 0, 0, 212, 80, INK, 40); f.text('Book now', fb, 'Book now', 0, 11, 30, '#FFFFFF', 'Bold', 0, 'center', on=(DROP, SPL - 2 * F))
TX, TY = 250, 818
f.keys(fb, x=[(DROP, BX), (SPL, TX, (.3, .1, .8, .9))], y=[(DROP, BY), (DROP + 3 * F, BY - 90, 'rise'), (SPL - 3 * F, 470, 'soft'), (SPL, TY, (.5, 0, 1, .6))], rot=[(DROP, 0), (DROP + 3 * F, -24, 'out'), (SPL, -360, 'lin')], s=[(DROP, 104), (DROP + 4 * F, 150, 'out'), (SPL, 90, 'in')])
f.keys(fp, color=[(SPL - 3 * F, rgb(INK)), (SPL - F, rgb(LIME))])
hit(SPL, 0, 20, -.4), f.cue(DROP, 'whoosh', .4, .3)
MD = fr(10.62)                                                       # he follows the button down
mo = Mo('Mo', wB, 66, 800, 522, (MD - 6 * F, FLIP + 2 * F), ground=False)
mo.py = [(0, -1100)]; mo.at(MD - 6 * F, None, -200), mo.at(MD, None, 522, (.4, .2, .9, .8)), mo.squash((MD - F, -.25), (MD, .32, 'out'), (MD + 3 * F, -.1, 'soft')), hit(MD, 3, 9, .25), f.cue(MD, 'chip', .35, 3)
for q, h in ((10.90, 26), (11.40, 20), (11.70, 34)): mo.hop(q, 800 + R.uniform(-12, 12), 522, h, .22, .16, .16)
mo.gaze((10.1, -.9, .4), (10.55, -.7, .9), (10.92, 0, .9), (11.2, -.7, .8), (11.45, .4, .9), (11.8, -.4, .8), (12.1, 0, 0), (12.72, .8, .2), (12.9, 0, .8)), mo.blink(10.75, 12.6), mo.happy(12.12, 12.66)
mo.at(12.96, None, 522), mo.at(FLIP + 2 * F, None, 330, 'rise'), mo.done()
# the card is flipped over by its top edge
f.keys(cal, x=shake_x, y=sorted({fr(k[0]): k for k in shake_y}.values(), key=lambda k: k[0]), rot=sorted({fr(k[0]): k for k in wr}.values(), key=lambda k: k[0]), rx=[(0, 0), (FLIP - 4 * F, 0), (FLIP - 2 * F, -9, 'soft'), (FLIP + 2 * F, 90, 'in')])
f.cue(FLIP, 'swish', .5, .1)

# ================= 5 · Saturday night =======================================================
N0 = fr(FLIP + 2 * F); CUT6 = fr(14.80)
N = f.group('5 Night', cam, on=(N0, CUT6))
nB, nC = plane('Card plane', N, .5), plane('Words plane', N, 1.6)
nt = card('Night', nB, 540, 1030, 840, 1020)
f.keys(nt, rx=[(N0, -90), (N0 + 3 * F, 17, 'out'), (N0 + 6 * F, -6, 'soft'), (N0 + 9 * F, 0, 'soft')], rot=[(N0, 0), (N0 + 9 * F, -.9, 'soft')])
hit(N0 + 3 * F, 0, 14, .3)
LATE = fr(T0(31) + .03)
H = ['6 PM', '7 PM', '8 PM', '9 PM', '10 PM', '11 PM', '12 AM', '1 AM', '2 AM', '3 AM', '4 AM']
clip = f.group('Window', nt, 0, 0)
strip = f.group('Hours', clip, 0, -360)
for n, h in enumerate(H): f.rect('Rule', strip, 0, n * 200, 838, 2, '#EFEDE8'), f.text(h, strip, h, -366, n * 200 + 59, 40, '#8E8D96', 'SemiBold')
late = f.group('2:14 AM', strip, 90, 1700, on=(LATE - 2 * F, CUT6 + .2)); f.rect('Edge', late, 0, 9, 560, 176, LIME_E, 24), f.rect('Note', late, 0, 0, 560, 176, LIME, 24)
f.text('Time', late, '2:14 AM', -250, -7, 66, LIME_INK, 'ExtraBold', -.035), f.text('Job', late, 'Emergency heat', -250, 43, 32, LIME_INK, 'SemiBold'), f.text('Booked', late, 'BOOKED', 252, -40, 22, LIME_INK, 'ExtraBold', .12, 'right')
slap(late, LATE - 2 * F, 0, 0, 13, 200, rest=-1.4)
top = lambda k: -360 - (k - 1) * 200 + 60
ys, q = [(0, top(1)), (13.32, top(1))], 13.32
for k, dt in ((2, 3), (3, 3), (4, 2), (5, 2), (6, 2), (7, 2), (7.7, 3)):      # the wheel clicks round, hour by hour
    q += dt * F; ys += [(q - F, top(k) - 26, 'out'), (q, top(k), 'soft')] if dt > 2 else [(q, top(k), 'lin')]; f.cue(q - F, 'tick', .3)
ys += [(LATE, top(7.7)), (LATE + F, top(7.7) + 16, 'out'), (LATE + 4 * F, top(7.7), 'soft')]
f.keys(strip, y=ys)
f.rect('Head', nt, 0, -434, 836, 148, '#FFFFFF', 34), f.rect('Head square', nt, 0, -392, 838, 64, '#FFFFFF'), f.text('Saturday', nt, 'Saturday', -366, -414, 52, INK, 'Bold', -.03), f.text('Shift', nt, 'Night shift', 366, -420, 32, '#8E8D96', 'SemiBold', 0, 'right')
matte = f.rect('Window shape', nt, 0, 62, 838, 892, '#FFFFFF', 34)
f.acts.append({'type': 'setFxLayerTrackMatte', 'compositionId': 'main', 'layerId': clip, 'matteLayerId': matte, 'mode': 'alpha'})
hit(LATE, 5, 15, .4), f.cue(LATE, 'check', .55, 1)
sp = width(' ', 70, 'SemiBold', -.03); w1, w2 = width('Works', 70, 'SemiBold', -.03), width('24/7,', 70, 'SemiBold', -.03); x = 540 - (w1 + sp + w2) / 2
word(nC, 'Works', x, 262, T0(29) - .05, CUT6, 'set'), word(nC, '24/7,', x + w1 + sp, 262, T0(30) - .06, CUT6, 'slam', push=True)
mo = Mo('Mo', nB, 74, 790, 330, (N0, CUT6), ground=False)
mo.at(N0, None, 330), mo.at(N0 + 2 * F, None, 300, 'rise'), mo.at(N0 + 6 * F, None, 524, 'fall'), mo.squash((N0 + 5 * F, -.2), (N0 + 6 * F, .3, 'out'), (N0 + 9 * F, -.1, 'soft'), (N0 + 12 * F, 0, 'soft'))
mo.gaze((13.1, 0, .5), (13.4, -.5, .9), (13.9, -.2, .9), (14.3, 0, 0), (14.55, -.6, 0)), mo.blink(13.52, 14.42), mo.done(), hit(N0 + 6 * F, 2, 7, .2)

# ================= 6 · the joke, 7 · the ideas ==============================================
IDEA = fr(T0(42) - .04); OUT7 = 18.46
G = f.group('6 Mo close', cam, on=(CUT6, OUT7))
gF, gM, gC = plane('Ideas plane', G, 2.0), plane('Mo plane', G, .4), plane('Words plane', G, 1.6)
CUT7 = fr(16.42)
line(gC, ['never', 'asks', 'for', 'a', 'raise,'], [33, 34, 35, 36, 37], 0, CUT7, {0: 'slam', 4: 'slam'})
line(gC, ['never', 'runs', 'out', 'of', 'ideas.'], [38, 39, 40, 41, 42], 0, OUT7, {0: 'slam', 4: 'slam'})
CHIPS = [('Summer tune-up promo', 262, 822, -6), ('5 signs your AC is failing', 800, 780, 5), ('Before & after: new furnace', 792, 918, -4), ('Review reel', 905, 1238, 8), ('Filter reminder email', 772, 1604, 4), ('Holiday heating check', 262, 1580, -5), ('Thermostat meme', 184, 1400, 6), ('Heat pump rebate explainer', 278, 958, 3)]
CT = [0, 1, 1, 2, 4, 3, 5, 7]
for n, ((s, x, y, r), d) in enumerate(zip(CHIPS, CT)):
    q = IDEA + d * F; w = width(s, 28, 'SemiBold') + 92
    g = f.group(s, gF, 540, 1210, on=(q, OUT7)); f.rect('Edge', g, 0, 6, w, 64, '#D2CEDF', 32, shadow=(14, 22, .18)), f.rect('Pill', g, 0, 0, w, 64, '#FFFFFF', 32), f.image('Bulb', g, 'bulb', -w / 2 + 38, 0, 30, 30), f.text(s, g, s, -w / 2 + 64, 10, 28, INK, 'SemiBold')
    ox, oy = x + (x - 540) * .20, y + (y - 1210) * .20; fall = fr(18.06 + R.uniform(0, .10))
    f.keys(g, x=[(q, 540), (q + 3 * F, ox, 'out'), (q + 6 * F, x - (x - 540) * .05, 'soft'), (q + 9 * F, x, 'soft'), (fall, x), (fall + 9 * F, x + (x - 540) * .3)],
           y=[(q, 1210), (q + 3 * F, oy, 'out'), (q + 6 * F, y - (y - 1210) * .05, 'soft'), (q + 9 * F, y, 'soft'), (fall, y), (fall + 2 * F, y - 24, 'rise'), (fall + 9 * F, 2200, 'fall')],
           rot=[(q, r * 5), (q + 3 * F, -r * 1.5, 'out'), (q + 7 * F, r * 1.2, 'soft'), (q + 10 * F, r, 'soft'), (fall, r), (fall + 9 * F, r * 6)], s=[(q, 30), (q + 3 * F, 113, 'out'), (q + 6 * F, 97, 'soft'), (q + 8 * F, 100, 'soft')])
    f.cue(q + F, 'pop', .24, .9 + n * .07)
mo = Mo('Mo', gM, 215, 540, 1425, (CUT6, OUT7))
mo.gaze((14.8, 0, 0), (15.02, .8, 0), (15.17, -.85, .05), (15.31, .8, 0), (15.45, -.6, 0), (15.6, 0, 0), (16.5, -.7, -.6), (16.78, .6, -.7), (17.02, 0, -.1), (IDEA + .3, 0, 0))
mo.lean((14.98, 0), (15.06, 5, 'out'), (15.21, -6, 'soft'), (15.35, 5, 'soft'), (15.49, -3, 'soft'), (15.62, 0, 'soft'), (16.46, 0), (16.6, -5, 'out'), (16.76, -4), (16.88, 5, 'out'), (17.02, 0, 'soft'))
mo.blink(14.86, 16.1, 16.72), mo.happy(15.78, 16.3), mo.happy(IDEA + 2 * F, 18.0)
mo.squash((IDEA - 5 * F, 0), (IDEA - 2 * F, .21, 'soft'), (IDEA, .23), (IDEA + F, -.22, 'out'), (IDEA + 4 * F, 0, 'soft'), (IDEA + 7 * F, -.12, 'in'), (IDEA + 8 * F, .24, 'out'), (IDEA + 11 * F, -.08, 'soft'), (IDEA + 14 * F, 0, 'soft'))
mo.at(IDEA, None, 1425), mo.at(IDEA + 4 * F, None, 1290, 'rise'), mo.at(IDEA + 8 * F, None, 1425, 'fall')
JUMP = fr(18.28); mo.squash((JUMP - 5 * F, 0), (JUMP - 2 * F, .23, 'soft'), (JUMP, .25), (JUMP + F, -.32, 'out')), mo.at(JUMP, None, 1425), mo.at(JUMP + 4 * F, None, -300, (.2, .4, .7, .9)), mo.gaze((18.05, 0, -.8)), mo.done()
hit(IDEA + F, 0, -16, .3, 2), hit(IDEA + 8 * F, 0, 14), f.cue(JUMP, 'swish', .4, .2)
BUB = fr(15.74); bub = f.group('Bubble', gC, 648, 1012, on=(BUB, CUT7))
f.shape('Tail', bub, 0, 0, path=[M(34, -34), L(26, 16), L(92, -28), {'type': 'close'}], fill='#FFFFFF'), f.rect('Bubble', bub, 186, -84, 384, 118, '#FFFFFF', 44, shadow=(18, 30, .2)), f.text('Raise? Nah.', bub, 'Raise? Nah.', 186, -66, 52, INK, 'Bold', -.02, 'center')
f.keys(bub, s=[(BUB, 20), (BUB + 2 * F, 116, 'out'), (BUB + 4 * F, 95, 'soft'), (BUB + 6 * F, 100, 'soft')], rot=[(BUB, -26), (BUB + 2 * F, 6, 'out'), (BUB + 5 * F, -3, 'soft')], x=[(0, 552)]), f.cue(BUB, 'pop', .4, 1.1)
cut(CUT6, 100), cut(fr(T0(37) - .02), 114, 0, 84, -.8), cut(CUT7, 100)     # jump in on "raise", back out after the joke

# ================= 8 · the badge ============================================================
E0 = OUT7; DROP2 = fr(24.58)
E = f.group('8 Badge', cam, on=(E0, DROP2 + 14 * F))
eB, eC = plane('Badge plane', E, .7), plane('Words plane', E, 1.7)
IN = fr(19.02); HI = fr(T0(53) - .08); PR2 = fr(T1(57) + .06)
hang = f.group('Badge on its lanyard', eB, 540, -300)
# a real pendulum: it drops, the lanyard snaps tight, and each push adds to the swing
f.script(hang, 'rotation', f'''{SWAY} function s(a,t0,w,k){{var u=t-t0; return u>0?a*Math.exp(-k*u)*Math.sin(w*u):0;}}
return s(7.5,{E0},4.6,.95)+s(-3.2,{IN},6.1,1.5)+s(1.9,{HI},6.4,1.7)+s(-1.3,{PR2},6.6,1.8)+.35*Math.sin(t*1.7)+.2*Math.sin(t*2.9);''')
f.script(hang, 'rotationY', f'''{SWAY} function s(a,t0,w,k){{var u=t-t0; return u>0?a*Math.exp(-k*u)*Math.cos(w*u):0;}}
return s(52,{E0},5.2,1.5)+s(-15,{IN},7,2.2)+s(9,{HI},7,2.2)+2.2*Math.sin(t*1.25);''')
hy = [(0, -1900), (E0, -1900), (E0 + 6 * F, -262, (.4, .1, .85, .8)), (E0 + 8 * F, -334, 'out'), (E0 + 11 * F, -292, 'soft'), (E0 + 14 * F, -300, 'soft'), (IN, -300), (IN + 2 * F, -274, 'out'), (IN + 5 * F, -309, 'soft'), (IN + 8 * F, -300, 'soft'), (HI + 2 * F, -300), (HI + 3 * F, -286, 'out'), (HI + 7 * F, -300, 'soft'), (PR2, -300), (PR2 + F, -291, 'out'), (PR2 + 4 * F, -300, 'soft'),
      (DROP2, -300), (DROP2 + 2 * F, -326, 'out'), (DROP2 + 9 * F, 1500, (.5, 0, .95, .7))]
f.keys(hang, y=hy)
f.rect('Lanyard', hang, 0, 735, 56, 150, VIOLET, grad=([0, 0], [0, 150], [(0, '#5C38E4', 0), (.25, '#5C38E4', 0), (.75, '#5C38E4'), (1, '#4A2BC8')]))
bd = f.group('Badge', hang, 0, 1300)
f.rect('Edge', bd, 0, 12, 700, 1000, '#CFCBDB', 44, shadow=(40, 60, .24)), f.rect('Face', bd, 0, 0, 700, 1000, '#FFFFFF', 44), f.rect('Slot', bd, 0, -455, 120, 22, '#E4E1EC', 11)
f.rect('Clip', bd, 0, -497, 100, 66, '#CFCCD8', 16, grad=([0, 0], [0, 66], [(0, '#EDEBF2'), (1, '#B0ACBD')]))
f.shape('Socket', bd, 0, -254, fill='#E7E1F7', ellipse=(300, 300)), f.shape('Ring', bd, 0, -254, stroke='#F1EDFC', width=12, ellipse=(312, 312))
f.text('Name', bd, 'Mo', -4, 64, 150, INK, 'ExtraBold', -.055, 'center'), f.text('Role', bd, 'AI growth agent', 0, 146, 44, '#5F5E68', 'SemiBold', -.015, 'center')
AST = lambda r, p=3: [M(r, 0)] + [L(r * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), r * math.copysign(abs(math.sin(a)) ** p, math.sin(a))) for a in [math.radians(3 * k) for k in range(1, 120)]] + [{'type': 'close'}]
pw = width('personaos', 44, 'Bold', -.035); f.shape('Sparkle', bd, -(54 + pw) / 2 + 20, 407, path=AST(20), fill=VIOLET), f.text('personaos', bd, 'personaos', -(54 + pw) / 2 + 54, 422, 44, INK, 'Bold', -.035)
mo = Mo('Mo', bd, 137, 0, -117, (IN - 5 * F, DROP2 + 14 * F), ground=False)
mo.py = [(0, -1500)]; mo.at(IN - 5 * F, None, -1300), mo.at(IN, None, -117, (.4, .2, .9, .8)), mo.squash((IN - F, -.25), (IN, .32, 'out'), (IN + 3 * F, -.13, 'soft'), (IN + 6 * F, .05, 'soft'), (IN + 9 * F, 0, 'soft'))
mo.gaze((18.8, 0, .5), (19.3, 0, 0), (20.0, .5, 0), (20.4, 0, 0), (21.3, -.4, -.3), (21.7, 0, 0), (HI + .1, .1, .9), (22.4, 0, 0), (23.3, .7, .8), (23.8, .3, .9), (24.3, .1, .9)), mo.blink(19.36, 20.5, 21.62, 23.05), mo.happy(20.62, 21.25), mo.happy(22.55, 23.2), mo.done()
hit(E0 + 6 * F, 0, 16, -.3), hit(IN, 0, 15, .25), f.cue(E0 + .05, 'swish', .45, .3), f.cue(E0 + 6 * F, 'chip', .4, 2), f.cue(IN, 'bloop', .5)
SW1, SW2 = fr(21.42), fr(23.56)
a_ = line(eC, ['He’s', 'the', 'best', 'team', 'member'], [43, 44, 45, 46, 47], 0, SW1 + .6, {2: 'slam', 4: 'shove'}) + line(eC, ['you’ll', 'ever', 'find.'], [48, 49, 50], 1, SW1 + .6, {2: 'slam'})
b_ = line(eC, ['The', 'best', 'hire'], [51, 52, 53], 0, SW2 + .6, {1: 'slam', 2: 'slam'}) + line(eC, ['you’ll', 'ever', 'make.'], [54, 55, 56], 1, SW2 + .6, {2: 'slam'})
toss(a_, SW1, 260, -2100, 60, g=3000, dur=.5, spread=.012), toss(b_, SW2, -260, -2100, -60, g=3000, dur=.5, spread=.012), f.cue(SW1, 'swish', .25, .5), f.cue(SW2, 'swish', .25, .5)


def hire(g, x, y, on):
    b = f.group('Hire Mo', g, x, y, on=on); f.rect('Edge', b, 0, 10, 520, 124, '#34323E', 62, shadow=(16, 24, .22)), f.rect('Pill', b, 0, 0, 520, 124, INK, 62)
    w = width('Hire Mo', 52, 'Bold', -.025); q = -(w + 90) / 2; f.text('Hire Mo', b, 'Hire Mo', q, 19, 52, '#FFFFFF', 'Bold', -.025), f.shape('Dot', b, q + w + 54, 0, fill=LIME, ellipse=(72, 72)), f.image('Arrow', b, 'arrow', q + w + 54, 0, 38, 38)
    return b


HX, HY = 540, 1272
hb = hire(bd, 0, 272, (HI, DROP2)); slap(hb, HI, 0, 0, -9, 210, 3, rest=-1.2)
f.keys(hb, y=[(PR2 - F, 272), (PR2, 283, 'out'), (PR2 + 3 * F, 268, 'soft'), (PR2 + 5 * F, 272, 'soft')]), f.key(hb, 'rotation', [(PR2 + 6 * F, -1.2), (DROP2 - 5 * F, -1.2), (DROP2 - 2 * F, 7, 'soft'), (DROP2, 9, 'soft')])     # it works loose before it falls
f.cue(HI + 3 * F, 'stamp', .4), hit(HI + 3 * F, 4, 13, .3), hit(PR2, 0, 7)
cursor(eC, [(23.02, 1200, 1820, 'lin'), (23.42, HX + 205, HY - 34, 'out'), (23.66, HX + 150, HY + 44, 'soft'), (PR2 - 2 * F, HX + 138, HY + 26, 'soft'), (24.40, HX + 146, HY + 40, 'soft'), (24.74, 1260, 1700, 'in')], PR2, 24.8, 1.15)

# ================= 9 · the address, 10 · the logo ===========================================
Z = f.group('9 Address', cam, on=(DROP2, DUR))
zB, zC = plane('Bar plane', Z, .4), plane('Cursor plane', Z, 1.6); zW = plane('Words plane', cam, 1.6)
LAND = fr(DROP2 + 9 * F); CY = 960; bar_t = LAND
line(zW, ['Click', 'the', 'link', 'below'], [57, 58, 59, 60], 0, 26.02, {0: 'slam', 3: 'slam'})
line(zW, ['to', 'get', 'started', 'today.'], [61, 62, 63, 64], 1, 26.02, {3: 'slam'})
KEYS0 = 25.62; ADDR = 'www.personaos.com'; GF = 50
wA = width(ADDR, GF, 'Bold', -.01); X0 = 568 - wA / 2
fh = hire(zB, HX, HY, (DROP2, LAND - F))
f.keys(fh, y=[(DROP2, HY), (DROP2 + 4 * F, 760, 'rise'), (LAND, CY, 'fall')], rot=[(DROP2, 9), (LAND, 180 - 2)], s=[(DROP2, 100), (DROP2 + 4 * F, 116, 'out'), (LAND, 100, 'soft')])
bar = f.group('Address bar', zB, 540, CY, on=(LAND - F, DUR)); a = LAND - F
be, bf = f.rect('Edge', bar, 0, 9, 760, 124, '#D2CEDF', 40, shadow=(20, 34, .2)), f.rect('Bar', bar, 0, 0, 760, 124, '#FFFFFF', 40)
f.keys(bf, color=[(a, rgb(INK)), (a + F, rgb('#8A8894')), (a + 2 * F, rgb('#FFFFFF'))]), f.keys(be, color=[(a, rgb('#34323E')), (a + 2 * F, rgb('#D2CEDF'))])
bsx = [(a, 68), (a + F, 82, 'out'), (a + 3 * F, 108, 'out'), (a + 6 * F, 97, 'soft'), (a + 9 * F, 100, 'soft')]; bsy = [(a, 100), (a + F, 58, 'out'), (a + 3 * F, 112, 'soft'), (a + 6 * F, 97, 'soft'), (a + 9 * F, 100, 'soft')]
hit(LAND, 0, 22, .4), f.cue(DROP2, 'whoosh', .4, .4), f.cue(LAND, 'stamp', .5)
lens = f.group('Magnifier', bar, 244 - 540, -4, on=(a + 3 * F, DUR), mb=False); f.shape('Handle', lens, 0, 0, path=[M(11, 11), L(21, 21)], stroke=INK, width=5.5, mb=False), f.shape('Lens', lens, 0, 0, stroke=INK, width=5.5, ellipse=(27, 27), mb=False)
slap(lens, a + 3 * F, 0, 0, -60, 30, 2)
# typed by hand in four seconds
seq, q = [], KEYS0
for ch, dt in zip(ADDR, (.17, .13, .22, .52, .20, .15, .27, .16, .14, .30, .19, .46, .24, .33, .20, .17, 0)): seq.append(q); q += dt * 4 / 3.85
LASTK = seq[-1]; CLICK = fr(LASTK + .92)
parts = [('www.', 0, INK), ('persona', 4, INK), ('os', 11, VIOLET), ('.com', 13, INK)]; ids = {}
for s, k0, col in parts:
    x = X0 + width(ADDR[:k0], GF, 'Bold', -.01); i = f.text(s, bar, ' ', x - 540, .36 * GF, GF, col, 'Bold', -.01, on=(seq[k0], CLICK + 5 * F if k0 in (0, 13) else CLICK + F), mb=False); ids[s] = (i, x)
    f.keys(i, txt=[(seq[k0 + n], s[:n + 1], 'hold') for n in range(len(s))])
car = f.rect('Caret', bar, X0 - 540, 0, 4.5, 58, VIOLET, 2, on=(a + 5 * F, CLICK), mb=False)
f.keys(car, x=[(a + 5 * F, X0 - 537, 'hold')] + [(t_, X0 - 540 + width(ADDR[:n + 1], GF, 'Bold', -.01) + 4, 'hold') for n, t_ in enumerate(seq)], a=[(25.2, 100), (25.36, 0, 'hold'), (25.52, 100, 'hold'), (LASTK + .3, 0, 'hold'), (LASTK + .62, 100, 'hold')])
bdip = [(LAND - F, CY)]
for n, t_ in enumerate(seq): f.cue(t_, 'key', .32, n); bdip += [(t_, CY), (t_ + F, CY + 2.2, 'out'), (t_ + 2 * F, CY, 'soft')]
cut(24.58, 100), cut(fr(26.02), 128, 0, 0, -.5), cut(fr(seq[4] - .02), 150, 96, 0, .7), cut(fr(seq[11] - .02), 150, -64, 0, -.6), cut(fr(LASTK + .22), 118, 0, 0, 0)     # the frame jumps closer as it is typed, and back
cursor(zC, [(LASTK + .26, 1050, 1420, 'lin'), (LASTK + .52, 700, 962, 'out'), (LASTK + .70, 636, 1012, 'soft'), (CLICK - 2 * F, 644, 996, 'soft'), (CLICK + F, 648, 1004, 'soft'), (CLICK + 6 * F, 1180, 1560, 'in')], CLICK, CLICK + .3, 1.05)
# the click: the bar is squeezed, lets go, and only the name and the mark are left
MO2 = CLICK + 2 * F
bsx += [(CLICK - F, 100), (CLICK, 97, 'out'), (CLICK + 2 * F, 104, 'out'), (CLICK + 6 * F, 8, 'in')]; bsy += [(CLICK - F, 100), (CLICK, 90, 'out'), (CLICK + 2 * F, 106, 'out'), (CLICK + 6 * F, 60, 'in')]
for r_ in (be, bf): f.keys(r_, sx=bsx, sy=bsy, a=[(CLICK + 4 * F, 100), (CLICK + 6 * F, 0, 'lin')])
f.keys(bar, y=sorted({fr(k[0]): k for k in bdip}.values(), key=lambda k: k[0]))
wl = width('personaos', 100, 'SemiBold', -.035) / 100; FS = 700 / (1.24 + wl); LX = 190 + 1.24 * FS; R1 = .405 * FS; k0 = GF / FS * 100
wp = width('persona', FS, 'SemiBold', -.035); x1 = X0 + width('www.', GF, 'Bold', -.01)
name = f.group('personaos', zB, 0, 0, on=(CLICK + F, DUR), anchor=(0, 0)); tx = f.text('persona', name, 'persona', 0, .36 * FS, FS, INK, 'SemiBold', -.035), f.text('os', name, 'os', wp, .36 * FS, FS, VIOLET, 'SemiBold', -.035)
f.keys(name, s=[(CLICK + F, k0), (MO2, k0 * .92, 'soft'), (MO2 + 6 * F, 104.5, (.3, .1, .2, 1)), (MO2 + 9 * F, 99, 'soft'), (MO2 + 12 * F, 100, 'soft')], x=[(CLICK + F, x1), (MO2, x1, 'soft'), (MO2 + 6 * F, LX - 10, (.3, .1, .2, 1)), (MO2 + 9 * F, LX + 2, 'soft'), (MO2 + 12 * F, LX, 'soft')], y=[(0, CY)])
f.keys(tx[1], color=[(MO2 + 4 * F, rgb(VIOLET)), (MO2 + 10 * F, rgb(INK), 'lin')])
for s, d in (('www.', -1), ('.com', 1)):                              # the ends are pinched off
    i, x = ids[s]; f.keys(i, x=[(CLICK + F, x - 540), (CLICK + 5 * F, x - 540 - 170 * d, 'in')], a=[(CLICK + F, 100), (CLICK + 4 * F, 0)])
SX, SY = 190 + R1, CY - .08 * FS
f.keys(lens, x=[(CLICK + F, 244 - 540), (MO2 + 3 * F, SX - 540, 'in')], y=[(CLICK + F, -4), (MO2 + 3 * F, SY - CY, 'in')]), f.key(lens, 'opacity', [(MO2 + 3 * F, 0, 'hold')]), f.key(lens, 'rotation', [(CLICK + F, 0), (MO2 + 3 * F, 200, 'in')]), f.key(lens, 'scaleX', [(CLICK + F, 100), (MO2 + 3 * F, 190, 'in')]), f.key(lens, 'scaleY', [(CLICK + F, 100), (MO2 + 3 * F, 190, 'in')])
sk = f.shape('Sparkle', zB, SX, SY, path=AST(R1), fill=VIOLET, on=(MO2 + 3 * F, DUR)); q = MO2 + 3 * F
f.keys(sk, s=[(q, 42), (q + 3 * F, 122, 'out'), (q + 6 * F, 94, 'soft'), (q + 9 * F, 100, 'soft')], rot=[(q, -110), (q + 4 * F, 12, 'out'), (q + 8 * F, -3, 'soft'), (q + 11 * F, 0, 'soft')])
cut(CLICK + 2 * F, 100), hit(CLICK, 0, 8, 0), hit(q + 2 * F, 0, -9, 0, 1), f.cue(MO2, 'whoosh', .28, .5), f.cue(q + F, 'shimmer', .6)

finish()

if __name__ == '__main__':
    main(f, 'one-hire')
