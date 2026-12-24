"""Build a time map from one voiceover to another, so an animation keyed to the old
voice re-times to the new one.

usage: timemap.py old_words.json new_words.json out.json [--anchors manual.json]

Both word files are word-timestamp transcripts: either {"words": [...]} or a list of
{"text", "start", "end"} items (ElevenLabs Scribe format). Matching words are aligned
with difflib; manual anchors ([[old_t, new_t], ...]) cover passages whose wording
changed (a new opening, a new outcome line). The output is a strictly increasing list
of [old_t, new_t] pairs. In the film:

  const NM = <out.json>;
  const G = t => { ...piecewise-linear over NM, constant offset past either end... };
  const F = t => Math.round((G(t) + OFF) * FPS);
"""
import difflib, json, re, sys

def load(path):
    d = json.load(open(path))
    ws = d['words'] if isinstance(d, dict) else d
    out = []
    for w in ws:
        if w.get('type', 'word') != 'word':
            continue
        t = re.sub(r"[^a-z0-9']", '', w['text'].lower().replace('\u2019', "'"))
        if t:
            out.append((t, float(w['start']), float(w['end'])))
    return out

def main():
    args = sys.argv[1:]
    manual = []
    if '--anchors' in args:
        i = args.index('--anchors'); manual = json.load(open(args[i + 1])); del args[i:i + 2]
    old, new, outp = args
    a, b = load(old), load(new)
    sm = difflib.SequenceMatcher(a=[w[0] for w in a], b=[w[0] for w in b], autojunk=False)
    pairs = []
    for blk in sm.get_matching_blocks():
        if blk.size < 2:          # single-word matches are often coincidences
            continue
        for k in range(blk.size):
            pairs.append((a[blk.a + k][1], b[blk.b + k][1]))
        pairs.append((a[blk.a + blk.size - 1][2], b[blk.b + blk.size - 1][2]))
    pairs += [tuple(p) for p in manual]
    pairs.sort()
    res = []
    for x, y in pairs:
        if not res or (x > res[-1][0] + 1e-6 and y > res[-1][1] + 1e-6):
            res.append((x, y))
    json.dump([[round(x, 3), round(y, 3)] for x, y in res], open(outp, 'w'))
    matched = sum(blk.size for blk in sm.get_matching_blocks())
    print(f'{len(res)} anchors, {matched}/{len(a)} old words matched; span old {res[0][0]}-{res[-1][0]} -> new {res[0][1]}-{res[-1][1]}')

if __name__ == '__main__':
    main()
