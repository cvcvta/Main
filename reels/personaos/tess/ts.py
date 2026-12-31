"""A small writer for Tesseract projects: layers, hand-placed keys and a few physical moves. All times are film seconds."""
import json, math, os, random, re, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

FPS = 24
F = 1 / FPS
INK, LIME, LIME_INK, LIME_E, VIOLET, PAPER = '#111115', '#E9FC9A', '#2A3410', '#C9DE6E', '#623AEC', '#F8F8F4'
FONTS = '/usr/share/fonts/opentype/inter/'
TS = shutil.which('tsrct') or os.path.expanduser('~/.local/share/Tesseract/bin/tsrct')
EASE = {'lin': None, 'hold': 'hold',
        'out': (.12, .8, .25, 1), 'soft': (.3, 0, .3, 1), 'in': (.6, 0, .95, .5), 'io': (.7, 0, .2, 1),
        'fall': (.45, 0, .9, .75), 'rise': (.1, .45, .4, 1), 'over': (.2, 1.5, .4, 1)}


def rgb(h, a=1):
    h = h.lstrip('#')
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)] + [a]


def fr(t):
    """to the nearest frame"""
    return round(t * FPS) / FPS


def ms(t):
    """to whole milliseconds, never past the frame it belongs to"""
    return math.floor(t * 1000 + 1e-6)


class Film:
    def __init__(self, dur):
        self.dur, self.acts, self.n, self.kid, self.fx, self.cues, self.blur = dur, [], 0, 0, 5000, [], []
        self.rnd = random.Random(7)
        self.start, self.kf = {}, {}

    # ---- layers
    def _add(self, kind, name, parent, on, x, y, anchor, o, body):
        self.n += 1
        i = self.n
        a, b = on or (0, self.dur)
        a, b = max(0, fr(a)), min(self.dur, fr(b))
        self.start[i] = a
        pos = [x, y] + ([o['z']] if 'z' in o else [])
        s = o.get('s', 100)
        self.acts.append({'type': f'createFx{kind}Layer', 'compositionId': 'main', 'layerId': i, 'name': name, 'insertIndex': 0, **({'parentLayerId': parent} if parent else {}),
                          'activeRange': {'start': ms(a), 'duration': max(1, ms(b) - ms(a))},
                          'transform': {'anchorPoint': list(anchor), 'position': pos, 'scale': [o.get('sx', s), o.get('sy', s)], 'rotation': o.get('rot', 0),
                                        'rotationX': o.get('rx', 0), 'rotationY': o.get('ry', 0), 'opacity': o.get('a', 100)}, **body})
        if o.get('mb', True):
            self.blur.append(i)
        if 'shadow' in o:
            dy, r, a_ = o['shadow']
            self.effect(i, {'type': 'dropShadow', 'enabled': True, 'blendMode': 'normal', 'color': rgb('#2B2350', a_), 'offset': [0, dy], 'blurRadius': r, 'spreadRadius': 0})
        return i

    def effect(self, i, e):
        self.fx += 1
        self.acts.append({'type': 'addFxLayerEffect', 'compositionId': 'main', 'layerId': i, 'effectId': self.fx, 'effect': e})
        return self.fx

    def group(self, name, parent=None, x=0, y=0, on=None, anchor=(0, 0), **o):
        g = self._add('Group', name, parent, None, x, y, anchor, o, {})
        if on:   # groups keep the film's clock; a group is switched on and off with its opacity
            a = o.get('a', 100)
            self.key(g, 'opacity', [(0, 0 if on[0] > 0 else a), (on[0], a, 'hold'), (on[1], 0, 'hold')])
        return g

    def rect(self, name, parent, x, y, w, h, color, r=0, on=None, anchor=None, stroke=None, alpha=1, grad=None, **o):
        """x, y is the centre"""
        b = {'size': [w, h], 'fillColor': rgb(color, alpha), 'roundness': r}
        if stroke:
            b.update(strokeEnabled=True, strokeColor=rgb(stroke[0]), strokeWidth=stroke[1])
        if grad:
            b['fillPaint'] = {'type': 'gradient', 'gradientType': 'linear', 'start': grad[0], 'end': grad[1], 'stops': [{'offset': k, 'color': rgb(*c)} for k, *c in grad[2]]}
        return self._add('Rect', name, parent, on, x, y, anchor or (w / 2, h / 2), o, {'rect': b})

    def text(self, name, parent, s, x, y, size, color=INK, weight='SemiBold', track=0, align='left', on=None, center=False, **o):
        """x is the left edge / centre / right edge, y the baseline; center=True puts the pivot in the middle of the word"""
        w = width(s, size, weight, track)
        x0 = x - {'left': 0, 'center': w / 2, 'right': w}[align]
        anchor = (0, 0)
        if center:
            anchor = (w / 2, -.36 * size)
            x0, y = x0 + w / 2, y - .36 * size
        return self._add('Text', name, parent, on, x0, y, anchor, o, {'sourceText': {'text': s, 'fontFamily': 'Inter', 'fontStyle': STYLE[weight], 'fontSize': size, 'fillColor': rgb(color),
                         'justification': 'left', 'tracking': track * 1000, 'strokeWidth': 0, 'disableAutoWrap': True}})

    def shape(self, name, parent, x, y, path=None, fill=None, stroke=None, width=0, on=None, anchor=(0, 0), trim=None, ellipse=None, alpha=1, **o):
        b = {'path': {'commands': path or []}, 'fills': [], 'strokes': []}
        if fill:
            b['fills'] = [{'paint': {'type': 'solid', 'color': rgb(fill, alpha)}}]
        if stroke:
            b['strokes'] = [{'paint': {'type': 'solid', 'color': rgb(stroke, alpha)}, 'width': width, 'cap': 'round', 'join': 'round'}]
        if trim is not None:
            b['trim'] = {'start': 0, 'end': trim}
        if ellipse:
            b['ellipse'] = {'position': [0, 0], 'size': list(ellipse)}
        return self._add('Shape', name, parent, on, x, y, anchor, o, {'shape': b})

    def image(self, name, parent, asset, x, y, w, h, on=None, **o):
        return self._add('Image', name, parent, on, x, y, (w / 2, h / 2), o, {'source': {'assetId': asset, 'fit': 'stretch', 'sourceRect': {'x': 0, 'y': 0, 'width': w, 'height': h}}})

    # ---- keys: [(time, value, ease into this key), ...]
    def key(self, i, prop, keys):
        out, last = [], None
        for k in keys:
            t, v, e = (*k, 'lin')[:3]
            at = max(0, ms(fr(t)) - ms(self.start[i]))
            if last is not None and at <= last:
                if at < last or e != 'hold':
                    at = last + 1
                else:
                    out.pop()
            last = at
            c = EASE.get(e, e) if isinstance(e, str) else e
            ease = {'type': 'hold'} if c == 'hold' else {'type': 'linear'} if c is None else dict(zip(('type', 'x1', 'y1', 'x2', 'y2'), ('cubicBezier', *c)))
            val = {'type': 'string', 'value': v} if isinstance(v, str) else {'type': 'vector2', 'value': v} if isinstance(v, (list, tuple)) and len(v) == 2 else \
                {'type': 'color', 'value': v} if isinstance(v, (list, tuple)) else {'type': 'path', 'value': v} if isinstance(v, dict) else {'type': 'float', 'value': round(v, 3)}
            out.append({'layerTime': at, 'value': val, 'easing': ease})
        self.kf.setdefault((i, prop), {}).update({k['layerTime']: k for k in out})       # a later call adds to an earlier one; at the same instant it wins

    def keys(self, i, **props):
        names = {'x': 'positionX', 'y': 'positionY', 'rot': 'rotation', 'rx': 'rotationX', 'ry': 'rotationY', 'a': 'opacity', 'sx': 'scaleX', 'sy': 'scaleY', 'txt': 'textContent', 'trim': 'trimEnd', 'size': 'rectSize', 'color': 'fillColor'}
        for p, k in props.items():
            if p == 's':
                self.key(i, 'scaleX', k), self.key(i, 'scaleY', k)
            else:
                self.key(i, names.get(p, p), k)

    def script(self, i, prop, code):
        self.acts.append({'type': 'setFxScriptAnimator', 'compositionId': 'main', 'layerId': i, 'target': {'kind': 'layerProperty', 'property': prop}, 'code': code})

    def cue(self, t, kind, g=1, p=0):
        self.cues.append({'t': round(max(0, t), 3), 'kind': kind, 'g': g, 'p': p})

    # ---- write the project
    def save(self, path, assets, audio=(), mix='', work='out'):
        os.makedirs(work, exist_ok=True)
        D = round(self.dur * 1000)
        head = [{'type': 'updateFxComposition', 'compositionId': 'main', 'startTimeMs': 0, 'durationMs': D},
                {'type': 'setFxCompositionMotionBlur', 'compositionId': 'main', 'settings': {'enabled': True, 'shutterAngle': 200, 'shutterPhase': -100, 'samplesPerFrame': 16, 'adaptiveSampleLimit': 64}}]
        tail = [{'type': 'setFxLayerMotionBlur', 'compositionId': 'main', 'layerId': i, 'enabled': True} for i in self.blur]
        for a, name, kind in audio:
            self.n += 1
            span = {'start': 0, 'duration': D}
            tail.append({'type': 'createFxAudioLayer', 'compositionId': 'main', 'layerId': self.n, 'name': name, 'activeRange': span, 'sourceRange': span, 'sourceIntrinsicDuration': D,
                         'source': {'assetId': a}, 'volume': 1.0, 'metadata': {'modality': kind, 'source': 'uploaded'}})
        if audio:   # master limiter: about -13.8 LUFS, peaks under -1 dBTP
            log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', mix, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
            gain = round(-13.6 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]), 2)
            tail.append({'type': 'addFxMixerEffect', 'compositionId': 'main', 'layerId': None, 'effect': {'id': 900, 'enabled': True, 'effect':
                         {'type': 'limiter', 'ceilingDb': -1.6, 'releaseMs': 80, 'lookaheadMs': 5, 'inputDb': gain, 'stereoLink': 1, 'truePeak': True}}})
        keys = []
        for (i, prop), ks in self.kf.items():
            keys.append({'type': 'setFxPropertyKeyframes', 'compositionId': 'main', 'property': {'layerId': i, 'propertyType': prop}, 'keyframes': [{'id': f'k{i}{prop}{n}', **ks[a]} for n, a in enumerate(sorted(ks))]})
        json.dump(head + self.acts + keys + tail, open(path[:-6] + '.actions.json', 'w'))
        if os.path.exists(path):
            os.remove(path)
        sh('project', 'create', '--project', path)
        for w in STYLE:
            sh('project', 'import-font', '--project', path, '--file', f'{FONTS}Inter-{w}.otf')
        for a, (f, kind) in assets.items():
            sh('project', 'import-asset', '--project', path, '--file', f, '--asset-id', a, '--kind', kind)
        sh('project', 'apply', '--project', path, '--actions', path[:-6] + '.actions.json')


STYLE = {'Medium': 'Medium', 'SemiBold': 'SemiBold', 'Bold': 'Bold', 'ExtraBold': 'ExtraBold'}
_f = {}


def sh(*a):
    r = subprocess.run([TS, *a], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f'tsrct {" ".join(a[:2])} failed:\n' + (r.stderr + r.stdout)[-3000:])
    return r.stdout


def width(s, size, weight='SemiBold', track=0):
    f = _f.setdefault(weight, ImageFont.truetype(f'{FONTS}Inter-{weight}.otf', 1000))
    return f.getlength(s) * size / 1000 + track * size * len(s)


def M(x, y): return {'type': 'moveTo', 'x': x, 'y': y}
def L(x, y): return {'type': 'lineTo', 'x': x, 'y': y}


def arc(r, a0, a1, cx=0, cy=0, n=None):
    """circle arc in degrees as cubic pieces"""
    n = n or max(1, math.ceil(abs(a1 - a0) / 45))
    st = math.radians((a1 - a0) / n)
    k = 4 / 3 * math.tan(st / 4) * r
    p = lambda a: (cx + r * math.cos(a), cy + r * math.sin(a))
    a = math.radians(a0)
    out = [M(*p(a))]
    for _ in range(n):
        b = a + st
        (x0, y0), (x1, y1) = p(a), p(b)
        out.append({'type': 'cubicTo', 'c1x': x0 - k * math.sin(a), 'c1y': y0 + k * math.cos(a), 'c2x': x1 + k * math.sin(b), 'c2y': y1 - k * math.cos(b), 'x': x1, 'y': y1})
        a = b
    return out


def main(f, film):
    """write the cue list, mix the sound, build the project (--silent: picture only)"""
    import sys
    os.makedirs('out', exist_ok=True)
    json.dump(f.cues, open(f'out/{film}.cues.json', 'w'))
    A = {a[:-4]: (f'assets/{a}', 'image') for a in sorted(os.listdir('assets')) if a.endswith('.png')}
    A['mo'] = A.pop('mo-body')
    au = []
    if '--silent' not in sys.argv:
        subprocess.run([sys.executable, '../cam/audio.py', os.path.abspath(f'out/{film}.cues.json'), str(f.dur), os.path.abspath(f'out/{film}')], check=True)
        A.update(voice=(f'out/{film}.voice.wav', 'audio'), cues=(f'out/{film}.cues.wav', 'audio'))
        au = [('voice', 'Voiceover', 'voiceover'), ('cues', 'Sound cues', 'soundEffect')]
    f.save(f'out/{film}.tsrct', A, au, f'out/{film}.wav')
    print(film, 'layers', f.n, 'actions', len(f.acts), 'cues', len(f.cues))
