import json, re, difflib, sys
def load(f): return [(re.sub(r"[^a-z']", '', w['text'].lower()), w['start'], w['end']) for w in json.load(open(f))['words'] if w.get('type','word')=='word']
v5 = load(sys.argv[1]); nw = load(sys.argv[2]); var = sys.argv[3]
# manual anchors for the topic-specific opening (v5 time -> new time)
OPEN = {
 'doc': [(0,0),(2.0,2.4),(3.44,4.0),(6.88,9.24),(7.12,9.52),(10.72,12.24),(11.6,13.84),(12.08,14.48),(13.4,15.68),(13.6,16.08),(15.04,21.12),(16.2,22.36),(16.32,22.48),(17.56,23.92),(17.76,24.4)],
 'bab': [(0,0),(2.0,2.24),(3.44,3.88),(6.88,7.28),(7.12,7.48),(10.72,10.6),(11.6,12.88),(12.08,13.76),(13.4,15.12),(13.6,15.36),(15.04,20.32),(16.2,21.84),(16.32,21.88),(17.56,24.32),(17.76,24.36)]}[var]
# match the shared middle (v5 'telling' onward up to the outcome line) word by word
def idx(ws, word, after=0):
    for i in range(after, len(ws)):
        if ws[i][0] == word: return i
a0 = idx(v5, 'telling'); b0 = idx(nw, 'telling')
a1 = idx(v5, 'week', a0); b1 = idx(nw, 'week', b0)
sm = difflib.SequenceMatcher(a=[w[0] for w in v5[a0:a1+1]], b=[w[0] for w in nw[b0:b1+1]], autojunk=False)
mid = []
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        x, y = v5[a0+blk.a+k], nw[b0+blk.b+k]
        mid.append((x[1], y[1]))
mid.append((v5[a1][2], nw[b1][2]))
# outcome line + ending
def find(ws, word, start): return idx(ws, word, start)
vw = idx(v5, 'week', a0); nwk = idx(nw, 'week', b0)
v_and = v5[vw+1]; n_and = nw[nwk+1]
vd = find(v5, "doesn't", vw); nd = find(nw, "doesn't", nwk)
tail = [(v_and[1], n_and[1]), (v5[vd-1][2], nw[nd-1][2])]
bv, bn = vd, nd
for w in ["doesn't",'replace','therapist','it','gives','words','before','needs','them','make','it','their','story']:
    x = find(v5, w, bv); y = find(nw, w, bn); tail.append((v5[x][1], nw[y][1])); bv, bn = x+1, y+1
tail.append((v5[bv-1][2], nw[bn-1][2]))
an = sorted(set(OPEN + mid + tail))
# keep strictly increasing in both coords
res = []
for p in an:
    if not res or (p[0] > res[-1][0] + 1e-6 and p[1] > res[-1][1] + 1e-6): res.append(p)
json.dump([[round(a,3), round(b,3)] for a,b in res], open(sys.argv[4],'w'))
print(var, len(res), 'anchors; first', res[:4], 'last', res[-4:])
