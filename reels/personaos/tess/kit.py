"""What both films share: the hand-held frame, knocks, words that land as they are heard, thrown things, Mo, cards and the cursor."""
import json, math, re
from ts import *

VO = json.loads(re.search(r'\[\[.*\]\]', open('../mm/vo-words.js').read()).group(0))
T0, T1 = (lambda i: VO[i][1]), (lambda i: VO[i][2])
hits, frames = [], []
f = R = hand = frame = cam = None
NX = '(Math.sin(t*1.13+.4)*.9+Math.sin(t*2.71+2.1)*.55+Math.sin(t*5.9+.7)*.22+Math.sin(t*11.3)*.07)'
NY = '(Math.sin(t*.93+1.9)*.8+Math.sin(t*3.17+.3)*.5+Math.sin(t*6.7+2.6)*.24+Math.sin(t*12.7+1)*.08)'


def start(dur, settle):
    """the paper and the frame everything hangs in; settle: when the hand comes to rest"""
    global f, R, hand, frame, cam, SWAY
    f = Film(dur); R = f.rnd
    # paper, then a hand-held frame, then reframing (hard, like a cut), then knocks
    f.rect('Paper', None, 540, 960, 1400, 2300, PAPER, mb=False, grad=([540, 0], [860, 2300], [(0, '#FBFBF8'), (.55, '#F7F7F3'), (1, '#EFEFEB')]))
    hand = f.group('Hand-held', None, 540, 960, anchor=(540, 960))
    frame = f.group('Framing', hand, 540, 960, anchor=(540, 960), mb=False)
    cam = f.group('Knocks', frame, 540, 960, anchor=(540, 960))
    SWAY = 'var t=input.time.seconds, k=1-.75*Math.min(1,Math.max(0,(t-' + str(settle) + ')/.9));'       # the hand settles on the logo
    f.script(hand, 'positionX', f'{SWAY} return 540+k*4.5*{NX};')
    f.script(hand, 'positionY', f'{SWAY} return 960+k*5*{NY};')
    f.script(hand, 'rotation', f'{SWAY} return k*.16*(Math.sin(t*.83+2)+.6*Math.sin(t*2.3+1)+.25*Math.sin(t*6.1));')

    return f, R, cam


def plane(name, parent, depth, on=None):
    """a sheet of the scene at its own distance: nearer sheets sway more"""
    g = f.group(name, parent, 0, 0, on=on)
    f.script(g, 'positionX', f'{SWAY} return k*{depth * 5}*{NX};')
    f.script(g, 'positionY', f'{SWAY} return k*{depth * 5}*{NY};')
    return g


def hit(t, dx=0, dy=10, rot=0, zoom=0): hits.append((fr(t), dx, dy, rot, zoom))
def cut(t, s=100, x=0, y=0, rot=0): frames.append((t, s, x, y, rot))       # a new framing, in one frame


# ---------- words
S70 = dict(size=70, weight='SemiBold', track=-.03)


def word(g, s, x, base, t, end, kind='set', size=70, weight='SemiBold', track=-.03, color=INK, push=False, **o):
    t = fr(t)
    w = f.text(s, g, s, x, base, size, color, weight, track, on=(t, end), center=True, **o)
    X, Y = x + width(s, size, weight, track) / 2, base - .36 * size
    r = R.uniform(-1, 1)
    if kind == 'set':        # small words just click into place
        f.keys(w, y=[(t, Y + 16), (t + 2 * F, Y - 3, 'out'), (t + 4 * F, Y, 'soft')], rot=[(t, 2.5 * r), (t + 3 * F, 0, 'out')])
    elif kind == 'slam':     # words with weight come at the lens and hit the page
        push = .27 * width(s, size, weight, track) if push else 0     # keeps clear of the word before it
        f.keys(w, x=[(t, X + push), (t + 2 * F, X, 'fall')], s=[(t, 152), (t + 2 * F, 94, 'fall'), (t + 4 * F, 103, 'out'), (t + 6 * F, 100, 'soft')], rot=[(t, 9 * r), (t + 2 * F, -1.6 * r, 'fall'), (t + 5 * F, 0, 'soft')])
        hit(t + 2 * F, 3 * r, 11, .25 * r)
    elif kind == 'shove':    # slides in from the side and brakes
        d = 1
        f.keys(w, x=[(t, X + 210 * d), (t + 3 * F, X - 9 * d, 'out'), (t + 6 * F, X, 'soft')], rot=[(t, 5 * d), (t + 3 * F, -2 * d, 'out'), (t + 6 * F, 0, 'soft')])
    return w, X, Y


def line(g, words, idx, row, end, kinds={}, lead=.05, size=70):
    """one caption line, centred; the words land as they are heard. row 0 or 1, or a baseline"""
    base = (262, 348)[row] if row < 2 else row
    sp = width(' ', size, 'SemiBold', -.03)
    ws = [width(w, size, 'SemiBold', -.03) for w in words]
    x = 540 - (sum(ws) + sp * (len(ws) - 1)) / 2
    out = []
    for k, (s, wd, i) in enumerate(zip(words, ws, idx)):
        out.append(word(g, s, x, base, T0(i) - lead, end[k] if isinstance(end, list) else end, kinds.get(k, 'set'), size, push=k > 0))
        x += wd + sp
    return out


def toss(items, t, vx, vy, spin, g=5200, spread=.035, dur=.8):
    """knocked loose: each piece flies on its own arc and falls"""
    for n, (i, X, Y) in enumerate(items):
        a = t + spread * n * R.uniform(.6, 1.4)
        ux, uy, w = vx * R.uniform(.7, 1.25), vy * R.uniform(.7, 1.3), spin * R.uniform(.5, 1.5)
        ks = [fr(a) + q * 2 * F for q in range(int(dur / F / 2) + 1)]
        f.keys(i, x=[(q, X + ux * (q - ks[0])) for q in ks], rot=[(q, w * (q - ks[0])) for q in ks])
        f.keys(i, y=[(q, Y + uy * (q - ks[0]) + g / 2 * (q - ks[0]) ** 2) for q in ks])


# ---------- Mo: a ball that squashes from where he stands. (x, y) is the point he stands on.
class Mo:
    def __init__(self, name, parent, r, x, y, on, ground=True):
        self.r, self.x, self.y, k = r, x, y, r / 250 * 100
        self.shade = f.image('Mo shadow', parent, 'shadow', x, y + 4, 600 * r / 250, 160 * r / 250, on=on) if ground else None
        self.g = f.group(name, parent, x, y, on=on, anchor=(0, 0))
        self.body = f.group('Squash', self.g, 0, 0)
        self.k = k
        f.image('Glass', self.body, 'mo', 0, -r, 2 * r * 1.0175, 2 * r * 1.0175)
        self.eyes = f.group('Eyes', self.body, 0, -r, mb=False)
        self.open, self.smile = f.group('Open', self.eyes, mb=False), f.group('Smile', self.eyes, a=0, mb=False)
        u = r / 250
        for sx in (-1, 1):
            f.shape('Eye', self.open, sx * 62 * u, 4 * u, fill='#2E2A31', ellipse=(46 * u, 80 * u), mb=False)
            f.shape('Glint', self.open, sx * 62 * u + 7 * u, -20 * u, fill='#FFFFFF', ellipse=(11 * u, 13 * u), mb=False)
            f.shape('Smile', self.smile, sx * 62 * u, 18 * u, path=arc(30 * u, 205, 335), stroke='#2E2A31', width=13 * u, mb=False)
        self.look, self.lids, self.mood = [(0, 0, 0)], [], []
        self.px, self.py, self.sq, self.ln = [(0, x)], [(0, y)], [(0, 0)], [(0, 0)]

    def at(self, t, x=None, y=None, e='lin'):
        if x is not None: self.px.append((t, x, e))
        if y is not None: self.py.append((t, y, e))
    def squash(self, *ks): self.sq += ks            # (t, amount, ease): + is flat and wide, - is long and thin
    def lean(self, *ks): self.ln += ks
    def gaze(self, *ks): self.look += ks            # (t, x, y), stepped: eyes dart, they do not glide
    def blink(self, *ts): self.lids += ts
    def happy(self, a, b): self.mood.append((a, b))

    def hop(self, t, x, y, h, dur, crouch=.3, land=.24):
        """crouch, leave stretched, hang at the top, come down hard, squash, recover"""
        x0, y0 = self.px[-1][1], self.py[-1][1]
        a, m, b = t, t + dur * .46, t + dur
        self.squash((a - 5 * F, 0), (a - 2 * F, crouch, 'soft'), (a, crouch * .9, 'lin'), (a + 1 * F, -.24, 'out'), (m, 0, 'soft'), (b - 1 * F, -.17, 'in'), (b, land, 'out'), (b + 3 * F, -.09, 'soft'), (b + 6 * F, .035, 'soft'), (b + 9 * F, 0, 'soft'))
        self.at(a, x0, y0), self.at(b, x, None, 'lin')
        self.at(m, None, min(y0, y) - h, (.1, .5, .5, 1)), self.at(b, None, y, (.5, 0, .9, .5))
        d = max(-1, min(1, (x - x0) / 300))
        self.lean((a - 2 * F, -5 * d, 'soft'), (a + 2 * F, 13 * d, 'out'), (b, -4 * d, 'soft'), (b + 4 * F, 3 * d, 'soft'), (b + 8 * F, 0, 'soft'))

    def done(self):
        srt = lambda q: sorted({fr(k[0]): k for k in q}.values(), key=lambda k: k[0])
        f.keys(self.g, x=srt(self.px), y=srt(self.py), rot=srt(self.ln))
        sq = srt(self.sq)
        f.keys(self.body, sx=[(k[0], 100 * (1 + k[1] * .8), *k[2:]) for k in sq], sy=[(k[0], 100 * (1 - k[1] * .85), *k[2:]) for k in sq])
        r, look = self.r, srt(self.look)
        ex, ey, ew = [], [], []
        for n, (t, gx, gy) in enumerate(look):
            px, py = (look[n - 1][1:] if n else (gx, gy))
            for q, m in ((0, .55), (2, 1.06), (4, 1)):       # three drawings, held
                ex.append((t + q * F, r * .56 * (px + (gx - px) * m), 'hold')), ey.append((t + q * F, -r + r * .32 * (py + (gy - py) * m), 'hold')), ew.append((t + q * F, 100 - 24 * abs(px + (gx - px) * m), 'hold'))
        f.keys(self.eyes, x=ex, y=ey, sx=ew)
        lid = [(0, 100)]
        for t in sorted(self.lids): lid += [(t, 100, 'hold'), (t + F, 34, 'hold'), (t + 2 * F, 6, 'hold'), (t + 4 * F, 62, 'hold'), (t + 5 * F, 100, 'hold')]
        f.keys(self.open, sy=lid)
        if self.mood:
            o, s = [(0, 100)], [(0, 0)]
            for a, b in self.mood: o += [(a, 0, 'hold'), (b, 100, 'hold')]; s += [(a, 100, 'hold'), (b, 0, 'hold')]
            f.keys(self.open, a=o), f.keys(self.smile, a=s)
        if self.shade:                                    # the shadow stays on the ground under him, small when he is high
            gy = max(k[1] for k in self.py if k[1] < 1900)
            f.keys(self.shade, x=srt(self.px), s=[(k[0], max(30, 100 - (gy - k[1]) * .11), *k[2:]) for k in srt(self.py)], a=[(k[0], max(0, 100 - (gy - k[1]) * .16), *k[2:]) for k in srt(self.py)])


def card(name, parent, x, y, w, h, r=36, on=None, **o):
    """a sheet of card with an edge: origin at its centre"""
    g = f.group(name, parent, x, y, on=on, **o)
    f.rect('Edge', g, 0, 9, w, h, '#DAD6E2', r, shadow=(26, 46, .20))
    f.rect('Face', g, 0, 0, w, h, '#FFFFFF', r)
    return g


def slap(i, t, x, y, rot=0, big=175, n=2, rest=0):
    """something put down by hand"""
    f.keys(i, s=[(t, big), (t + n * F, 94, 'fall'), (t + (n + 2) * F, 102.5, 'out'), (t + (n + 4) * F, 100, 'soft')], rot=[(t, rot), (t + n * F, rest - rot * .18, 'fall'), (t + (n + 3) * F, rest, 'soft')])


def cursor(parent, path, press, end, s=1):
    """path: [(t, x, y, ease)] of the tip, with a small overshoot and correction like a real hand"""
    g = f.group('Cursor', parent, path[0][1], path[0][2], on=(path[0][0], end))
    f.image('Arrow', g, 'cursor', 29 * s, 40 * s, 72 * s, 96 * s, shadow=(10, 12, .28))
    f.keys(g, x=[(p[0], p[1], p[3]) for p in path], y=[(p[0], p[2], p[3]) for p in path], s=[(press - 3 * F, 100), (press - F, 86, 'out'), (press + F, 86), (press + 3 * F, 104, 'out'), (press + 5 * F, 100, 'soft')],
           rot=[(press - 3 * F, 0), (press, -7, 'out'), (press + 4 * F, 0, 'soft')])
    f.cue(press, 'click', .55)
    return g


def finish():
    """the knocks and the framings, as keys"""
    global hits, frames
    hits.sort(); K = {}
    for n, (t, dx, dy, r, z) in enumerate(hits):
        nxt = hits[n + 1][0] if n + 1 < len(hits) else 1e9
        for q, m in ((-1, 0), (0, 1), (1, -.55), (3, .30), (5, -.12), (8, 0)):
            a = fr(t + q * F)
            if q < 0 and a in K or a >= nxt - F / 2 and q > 0: continue
            K[a] = (dx * m, dy * m, r * m, z * max(0, m))
    K = sorted(K.items())
    f.keys(cam, x=[(t, 540 + v[0], 'soft') for t, v in K], y=[(t, 960 + v[1], 'soft') for t, v in K], rot=[(t, v[2], 'soft') for t, v in K], s=[(t, 100 + v[3], 'soft') for t, v in K])
    frames.sort(); frames.insert(0, (0, 100, 0, 0, 0))
    f.keys(frame, x=[(t, 540 + x, 'hold') for t, s, x, y, r in frames], y=[(t, 960 + y, 'hold') for t, s, x, y, r in frames], s=[(t, s, 'hold') for t, s, x, y, r in frames], rot=[(t, r, 'hold') for t, s, x, y, r in frames])
