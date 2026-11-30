"""Build a topic variant (doc | bab) of the v5 film from the v5d source.
usage: make_variant.py src.html out.html anchors.json variant
"""
import json, re, sys

src, dst, anf, V = sys.argv[1:5]
s = open(src).read()
AN = json.load(open(anf))

def rep(a, b, count=1):
    global s
    assert a in s, ('MISSING', a[:90])
    s = s.replace(a, b, count)

def rex(p, b, flags=re.S):
    global s
    s2, n = re.subn(p, b, s, count=1, flags=flags)
    assert n == 1, ('REGEX MISS', p[:80])
    s = s2

D = {
 'doc': dict(
   title="Ryan's Doctor Visit", upper="RYAN'S DOCTOR<br>VISIT",
   l3=("I let him listen.", [4.0, 4.48, 4.72, 4.88]), icon3='heart', icon2='play',
   t2a=("The nurse called his name.", [10.52, 10.64, 10.96, 11.2, 11.36]),
   t2b=("He wouldn’t get up.", [12.24, 12.48, 12.8, 12.96], 3),
   chips=[("The crinkly paper", 16.08), ("the cold metal", 17.4), ("a stranger’s hands", 18.68)],
   t3b=("It’s not a checkup.", [21.12, 21.4, 21.6, 21.84], 3, 22.36),
   t3c=("It’s too much at once.", [22.48, 22.84, 23.04, 23.28, 23.44], 2, 96),
   t10a=("At his next appointment,", [108.12, 108.24, 108.48, 108.72]),
   t10b=("he climbed up on the table by himself.", [109.52, 109.72, 110.08, 110.2, 110.32, 110.6, 110.88, 111.04], (1, 7), 92),
   rdt="When the nurse calls my name, I climb up on the table.",
   bub="Doctor visits scare Ryan.\\nHe won't get up on\\nthe exam table.",
   end=dict(P=118.96, words=[120.2, 120.4, 120.56, 121.067, 121.16, 121.28, 121.56, 121.92], last=122.48)),
 'bab': dict(
   title="Ryan's Babysitter Night", upper="RYAN'S BABYSITTER<br>NIGHT",
   l3=("I had her over.", [3.88, 4.4, 4.56, 4.76]), icon3='lunch', icon2='photo',
   t2a=("I reached for my keys.", [8.88, 9.0, 9.36, 9.52, 9.68]),
   t2b=("He wouldn’t let go.", [11.88, 12.08, 12.4, 12.56], 3),
   chips=[("A new face", 15.36), ("a different routine", 16.4), ("Mom walking out the door", 17.84)],
   t3b=("It’s not a night out.", [20.32, 20.64, 20.8, 20.88, 21.2], 3, 21.84),
   t3c=("It’s everything changing at once.", [21.88, 22.24, 22.8, 23.28, 23.44], 1, 86),
   t10a=("The next Friday,", [107.48, 107.6, 107.84]),
   t10b=("he waved goodbye from the window.", [108.56, 108.68, 109.04, 109.44, 109.56, 109.68], (2, 5), 100),
   rdt="When Mom goes out, my sitter stays with me. Mom always comes back.",
   bub="Ryan gets scared when\\na new sitter comes and\\nI go out for the night.",
   end=dict(P=118.0, words=[119.12, 119.36, 119.52, 120.0, 120.12, 120.24, 120.4, 120.64], last=121.36)),
}[V]

LAST = D['end']['last']
DUR = round(LAST + 0.4 + 1.1, 1)
END = round(DUR * 30)

# ---------- time base: v5 voice time -> this variant's voice time ----------
i = s.index('const GAPS = '); j = s.index('const F = ', i)
s = s[:i] + ("const NM = " + json.dumps(AN) + ";\n"
  "const G = t => { const n = NM.length; if (t <= NM[0][0]) return t + NM[0][1] - NM[0][0];\n"
  "  for (let i = 1; i < n; i++) if (t <= NM[i][0]) { const [x0, y0] = NM[i - 1], [x1, y1] = NM[i]; return y0 + (y1 - y0) * (t - x0) / (x1 - x0); }\n"
  "  return t + NM[n - 1][1] - NM[n - 1][0]; };\n"
  "const FN = t => Math.round((t + OFF) * FPS);\n") + s[j:]
rex(r'const OFF = 0\.4, FPS = 30, END = \d+;', f'const OFF = 0.4, FPS = 30, END = {END};')
rex(r'duration: [\d.]+, width: 1080, height: 1920', f'duration: {DUR}, width: 1080, height: 1920')
rep("const say0 = (el, times, o = {}) => { const fr = times.map(t => F(t) - 1)",
    "const say0 = (el, times, o = {}) => { const fr = times.map(t => (o.raw ? FN(t) : F(t)) - 1)")

# ---------- story picture and titles ----------
for a in ['<img id="blur4" class="abs" src="img/firedrill.png"', '<img id="lensimg" class="abs" src="img/firedrill.png"',
          '<img src="img/firedrill.png" style="position:absolute;left:-520px', '<div class="im"><img src="img/firedrill.png"><div class="newb">',
          'box-shadow:0 0 120px rgba(246,220,140,.35),0 30px 60px rgba(0,0,0,.4)"><img src="img/firedrill.png"',
          '<img id="hall10" class="abs" src="img/firedrill.png"']:
    rep(a, a.replace('img/firedrill.png', 'img/hero.png'))
rep('.tile { position: absolute; background-image: url(img/firedrill.png);', '.tile { position: absolute; background-image: url(img/hero.png);')
s = s.replace("Ryan's Fire Drill Day", D['title']).replace("RYAN'S FIRE<br>DRILL DAY", D['upper'])
rep('>When the alarm rings, I walk outside with my class.<', '>' + D['rdt'] + '<')

# ---------- S1: what she tried ----------
rep('>I played the sound.<', '>' + D['l3'][0] + '<')
rep("say('#l3', [3.44, 4.0, 6.16, 6.32], { dist: 40 });", f"say('#l3', {D['l3'][1]}, {{ dist: 40, raw: true }});")
rep("  sound: '<path", "  heart: '<path d=\"M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z\"/><path d=\"M3.2 12h6.3l.5-1 2 4.5 2-7 1.5 3.5h5.3\"/>',\n"
    "  lunch: '<path d=\"M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2\"/><path d=\"M7 2v20\"/><path d=\"M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7\"/>',\n"
    "  photo: '<rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\"/><circle cx=\"9\" cy=\"9\" r=\"2\"/><path d=\"m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21\"/>',\n  sound: '<path")
rep("pieceInner('gR', 'sound')", f"pieceInner('gR', '{D['icon3']}')")
rep("pieceInner('gB', 'play')", f"pieceInner('gB', '{D['icon2']}')")

# ---------- S2 ----------
rep('>Every kid walked outside.<', '>' + D['t2a'][0] + '<')
rep("say('#t2a', [8.4, 8.8, 9.76, 10.0], { dist: 40 });", f"say('#t2a', {D['t2a'][1]}, {{ dist: 40, raw: true }});")
rex(r'(<div id="t2b" class="abs serif ctr" style="top:280px;font-size:)130px(">)Except mine\.(</div>)', r'\g<1>112px\g<2>' + D['t2b'][0] + r'\g<3>')
rep("say('#t2b', [11.12, 11.72], { mech: 'shrink', dist: 1.35 });", f"say('#t2b', {D['t2b'][1]}, {{ mech: 'shrink', dist: 1.35, raw: true }});")
rep("span('#t2b', 1).style.color = '#c9542f';", f"span('#t2b', {D['t2b'][2]}).style.color = '#c9542f';")

# ---------- S3: overwhelm (amber, not an alarm) ----------
rep('radial-gradient(circle at 50% 45%,#3a1d17,#120a08 75%)', 'radial-gradient(circle at 50% 45%,#33261c,#110c09 75%)')
s = s.replace('rgba(255,70,50,.55)', 'rgba(255,178,90,.42)').replace('rgba(255,70,50,0)', 'rgba(255,178,90,0)').replace('rgba(255,70,50,.0)', 'rgba(255,178,90,.0)')
rep('border:7px solid #ff6a4d;opacity:0', 'border:7px solid #f2b45e;opacity:0')
rep('background:#ff6a4d;transform-origin:0 50%', 'background:#f2b45e;transform-origin:0 50%')
rep('>It’s not practice.<', '>' + D['t3b'][0] + '<')
rex(r'(<div id="t3c" class="abs serif ctr" style="top:1370px;font-size:)100px(;line-height:1\.08;color:)#ff8a6a(;font-weight:600">)It’s an emergency\.(</div>)',
    r'\g<1>' + str(D['t3c'][3]) + r'px\g<2>#ffc27a\g<3>' + D['t3c'][0] + r'\g<4>')
chips = ''.join(f'<div id="ow{k}" class="abs" style="left:{x}px;top:{y}px;padding:14px 30px;border-radius:40px;background:rgba(255,245,230,.12);border:2px solid rgba(255,214,160,.55);color:#ffe7c4;font:600 40px Inter;white-space:nowrap;opacity:0">{t}</div>'
                for k, ((t, _), (x, y)) in enumerate(zip(D['chips'], [(60, 300), (560, 470), (120, 1110)])))
rep('<div id="rings3"></div>', '<div id="rings3"></div>' + chips)
rep("say('#t3b', [15.6, 15.88, 16.32], { dist: 40 });", f"say('#t3b', {D['t3b'][1]}, {{ dist: 40, raw: true }});")
rep("const ps = span('#t3b', 2), h3 = $('#t3b');", f"const h3 = $('#t3b'), sw3 = [...h3.querySelectorAll('.mw')], ps = sw3[{D['t3b'][2]}], pe = sw3[sw3.length - 1];")
rep("width: (ps.offsetWidth + 16) + 'px' });", "width: (pe.offsetLeft + pe.offsetWidth - ps.offsetLeft + 16) + 'px' });")
st = D['t3b'][3]
rep("key('#strike3', 'scaleX', F(16.7), 0); key('#strike3', 'scaleX', F(16.7) + 6, 1, 'softLand');",
    f"key('#strike3', 'scaleX', FN({st}), 0); key('#strike3', 'scaleX', FN({st}) + 6, 1, 'softLand');")
rep("key('#t3b', 'opacity', F(16.9), 1); key('#t3b', 'opacity', F(16.9) + 6, .45);",
    f"key('#t3b', 'opacity', FN({st}) + 6, 1); key('#t3b', 'opacity', FN({st}) + 12, .45);")
rep("say('#t3c', [17.04, 17.173, 17.28], { mech: 'shrink', words: (i) => i === 2 ? { scale: 1.6, frames: 14 } : null });",
    f"say('#t3c', {D['t3c'][1]}, {{ mech: 'shrink', dist: 1.4, raw: true, words: (i) => i === {D['t3c'][2]} ? {{ scale: 1.25, frames: 12 }} : null }});\n"
    + "  " + " ".join(f"pop('#ow{k}', FN({t}), {{ s0: .6, dy: 30, frames: 12 }}); key('#ow{k}', 'x', FN({t}), 0); key('#ow{k}', 'x', FN({D['t3b'][1][0]}), {(-30, 30, -20)[k]}); out('#ow{k}', FN({D['t3b'][1][0]}) - 4, {{ frames: 8 }});"
                       for k, (_, t) in enumerate(D['chips'])))

# ---------- S7: the app is called Puzzle Piece in this read ----------
rep('<div id="mst7" class="abs hd ctr" style="top:1250px;', '<div id="mst7" class="abs hd ctr" style="display:none;top:1250px;')

# ---------- S10: the outcome ----------
rep('>At the next fire drill,<', '>' + D['t10a'][0] + '<')
rex(r'(<div id="t10b" class="abs serif ctr" style="top:1340px;font-size:)104px(;line-height:1\.1">)he walked outside with his class\.(</div>)',
    r'\g<1>' + str(D['t10b'][3]) + r'px\g<2>' + D['t10b'][0] + r'\g<3>')
rep("say('#t10a', [46.0, 46.12, 46.24, 46.48, 46.8], { dist: 26 });", f"say('#t10a', {D['t10a'][1]}, {{ dist: 26, raw: true }});")
rep("say('#t10b', [47.44, 47.68, 48.12, 48.48, 48.68, 49.04], { dist: 50 });", f"say('#t10b', {D['t10b'][1]}, {{ dist: 50, raw: true }});")
a, b = D['t10b'][2]
rep("span('#t10b', 2).style.color = '#2e5a4d'; span('#t10b', 5).style.color = '#2e5a4d';", f"span('#t10b', {a}).style.color = '#2e5a4d'; span('#t10b', {b}).style.color = '#2e5a4d';")
rep('<div id="march" class="abs" style="left:0;top:1640px;', '<div id="march" class="abs" style="display:none;left:0;top:1640px;')

# ---------- new app UI: family member form ----------
rex(r'<div id="nmBox" class="abs" style="left:22px;top:118px;width:515px;height:61px;', '<div id="nmBox" class="abs" style="left:32px;top:305px;width:497px;height:64px;')
s = s.replace('<div id="nmTxt" class="abs" style="left:44px;top:130px;', '<div id="nmTxt" class="abs" style="left:56px;top:320px;')
s = s.replace('<div id="nmTxt2" class="abs" style="left:44px;top:130px;', '<div id="nmTxt2" class="abs" style="left:56px;top:320px;')
REL = 'left:32px;top:434px;width:497px;height:64px;border-radius:14px;border:3px solid #21433c;background:#fff;display:flex;align-items:center;padding-left:24px;font-size:27px;font-weight:600;color:#22362f'
for cid, label in [('chDad', 'Dad'), ('chMom', 'Mom'), ('chPet', 'Pet'), ('chTch', 'Teacher')]:
    rex(r'<div id="' + cid + r'" class="abs" style="[^"]*"></div>', f'<div id="{cid}" class="abs" style="{REL}">{label}</div>')
rex(r'<div id="slotF" class="abs" style="left:22px;top:707px;width:515px;height:142px;border-radius:16px;', '<div id="slotF" class="abs" style="left:224px;top:68px;width:112px;height:112px;border-radius:50%;')
s = s.replace('style="left:0;top:0;width:515px;height:142px;object-fit:cover;object-position:center 25%"', 'style="left:0;top:0;width:112px;height:112px;object-fit:cover;object-position:center 20%"')
rex(r'<div id="dscBox" class="abs" style="left:22px;top:880px;', '<div id="dscBox" class="abs" style="left:22px;top:660px;')
rep("key(el, 'x', 0, 200); key(el, 'x', f, 200); key(el, 'x', f + 14, -500, 'softLand');", "key(el, 'x', 0, 200); key(el, 'x', f, 200); key(el, 'x', f + 14, -440, 'softLand');")
rep("key(el, 'y', 0, 300); key(el, 'y', f, 300); key(el, 'y', f + 14, -620, 'softLand');", "key(el, 'y', 0, 300); key(el, 'y', f, 300); key(el, 'y', f + 14, -1000, 'softLand');")

# ---------- new app UI: make-your-own (Start talking) ----------
rep("tapPath('tpB', [[72.0, 420, 960], [72.4, 260, 590, 1], [72.9, 330, 620]], 72.0, 72.8);",
    "tapPath('tpB', [[72.0, 420, 960], [72.4, 250, 605, 1], [72.9, 330, 640]], 72.0, 72.8);")
rep('<div id="bub9" class="abs" style="left:26px;top:660px;', '<div id="bub9" class="abs" style="left:26px;top:735px;')
rex(r'(<div id="bub9t" style="[^"]*">)The fire alarm scares Ryan\.\\nHe covers his ears and\\nwon\'t line up\.(</div>)', r'\g<1>' + D['bub'].replace('\\', '\\\\') + r'\g<2>')
rep('>Listening…<', '>Talking with the story buddy…<')

# ---------- new app UI: Home library ----------
GEAR = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#21433c" stroke-width="2"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>'
AV = lambda img, name, ring=False: (f'<div style="width:78px;text-align:center;font-size:15px;color:#4e5a52"><div class="round" style="width:66px;height:66px;margin:0 auto 6px;background:#efe9dc;'
                                    f'{"box-shadow:0 0 0 4px #eec86b;" if ring else "border:2px solid #e3e0d6;"}"><img src="img/{img}" style="width:100%;height:100%;object-fit:cover"></div>{name}</div>')
HOME = ('<div class="abs" style="left:24px;right:24px;top:30px;height:64px;display:flex;align-items:center;justify-content:space-between">'
        '<div style="display:flex;align-items:center;gap:8px"><img src="img/puzzle_a.png" style="width:46px"><img src="img/wordmark.png" style="height:36px"></div>'
        f'<div style="width:62px;height:62px;border-radius:18px;background:#e9ebe2;display:flex;align-items:center;justify-content:center">{GEAR}</div></div>'
        '<div class="abs" style="left:24px;right:24px;top:110px;height:62px;border-radius:31px;background:#eef0e7;border:2px solid #dfe3d6;display:flex;align-items:center;gap:12px;padding:0 22px;font-size:24px;color:#7a837b">'
        '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#5b665e" stroke-width="2.2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>Search stories</div>'
        '<div class="abs" style="left:24px;right:24px;top:196px;display:flex;justify-content:space-between;align-items:center"><b style="font-size:24px;color:#21433c">Characters</b><span style="font-size:20px;color:#21433c">Family &amp; helpers ›</span></div>'
        '<div class="abs" style="left:14px;right:14px;top:238px;display:flex;justify-content:space-between">'
        + AV('ryan_ref.png', 'Ryan', True) + AV('av_dad.png', 'Dad') + AV('av_mom.png', 'Mom') + AV('av_evan.png', 'Evan') + AV('av_sam.png', 'Sam') +
        '<div style="width:78px;text-align:center;font-size:15px;color:#4e5a52"><div class="round" style="width:62px;height:62px;margin:0 auto 6px;border:3px dashed #21433c;display:flex;align-items:center;justify-content:center;font-size:34px;color:#21433c">+</div>Add family</div></div>'
        '<div class="abs" style="left:24px;right:24px;top:352px;display:flex;gap:12px">'
        '<div style="flex:1;height:54px;border-radius:16px;background:#21433c;color:#fff;font:700 22px Inter;display:flex;align-items:center;justify-content:center">All</div>'
        '<div style="flex:1;height:54px;border-radius:16px;background:#e9ebe2;color:#5b665e;font:500 22px Inter;display:flex;align-items:center;justify-content:center">New</div>'
        '<div style="flex:1;height:54px;border-radius:16px;background:#e9ebe2;color:#5b665e;font:500 22px Inter;display:flex;align-items:center;justify-content:center">Favorites</div></div>')
rex(r'<div class="abs" style="left:26px;top:36px;display:flex;align-items:center;gap:16px"><span style="font-size:36px;color:#22362f">←</span>.*?Ryan\'s books</div></div></div>', HOME)
rep('<div id="libs" class="abs" style="left:0;top:140px;', '<div id="libs" class="abs" style="left:0;top:432px;')
rex(r'<div class="tabbar">.*?<span>Parents</span></div></div>',
    '<div class="abs" style="right:26px;bottom:40px;width:104px;height:104px;border-radius:50%;background:#eec86b;box-shadow:0 8px 20px rgba(0,0,0,.22);display:flex;align-items:center;justify-content:center;z-index:5">'
    '<svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#22362f" stroke-width="2" stroke-linecap="round"><path d="m21.64 3.64-1.28-1.28a1.21 1.21 0 0 0-1.72 0L2.36 18.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.2 1.2 0 0 0 1.72 0L21.64 5.36a1.2 1.2 0 0 0 0-1.72"/><path d="m14 7 3 3"/><path d="M5 6v4"/><path d="M19 14v4"/><path d="M10 2v2"/></svg></div>')
for t, d in [(D['title'], 'Created Nov 18'), ('First Day of School', 'Created Nov 11'), ('A Cozy Bedtime', 'Created Nov 4')]:
    rep('<img src="img/ryan_ref.png"></div>' + t + '<div class="heart"', '<img src="img/ryan_ref.png"></div><div class="ttl"><div>' + t + '</div><span>' + d + '</span></div><div class="heart"')
rep('</head>', '<style>\n#lib .lc .im b, #lib .lc .im::after { display: none; }\n#lib .lc .ft { height: 96px; font-size: 23px; }\n'
    '#lib .ttl span { display: block; font-size: 17px; font-weight: 500; color: #6c776f; margin-top: 2px; }\n#lib .heart { box-shadow: none; background: none; }\n'
    '#lib .newb { background: #f6ecc8; color: #5b4a12; }\n.dot7 { width: 34px; height: 34px; border-radius: 50%; border: 3px solid #21433c; }\n</style>\n</head>')

# ---------- end card: free tablet ----------
i = s.index('<div id="cam_n14" class="cam">'); j = s.index('</section>', i)
s = s[:i] + ('<div id="cam_n14" class="cam">\n    <div id="fl14" style="display:none"></div>\n'
  '    <div id="h14" class="abs hd ctr" style="top:300px;font-size:160px;line-height:1.02">Make it <span class="it mkY">their</span> story.</div>\n'
  '    <img id="pz14" class="abs" src="img/puzzle_a.png" style="left:425px;top:560px;width:230px;transform-origin:50% 50%">\n'
  '    <img id="wm14" class="abs" src="img/wordmark.png" style="left:250px;top:850px;width:580px">\n'
  '    <div id="cta14" class="abs" style="left:70px;top:1070px;width:940px;height:136px;border-radius:68px;background:#21433c;display:flex;align-items:center;justify-content:center"><div id="t14c" style="font-size:47px;font-weight:700;color:#fff;white-space:nowrap">Sign up today and get a free tablet</div></div>\n'
  '    <div id="dots14" class="abs" style="left:0;top:1262px;width:1080px;display:flex;justify-content:center;gap:26px">'
  + ''.join(f'<div class="dot7" id="d14_{k}"><div id="d14f_{k}" style="width:100%;height:100%;border-radius:50%;background:#eec86b"></div></div>' for k in range(7)) +
  '</div>\n  </div>\n') + s[j:]
E = D['end']; P = E['P']; w = E['words']
i = s.index('  // ===== N14  Make it their story'); j = s.index('  flush();', i)
s = s[:i] + f"""  // ===== N14  Make it their story / Puzzle Piece / sign up today, get a free tablet
  {{ const [a] = W(18);
    say('#h14', [104.64, 104.88, 105.12, 105.44], {{ mech: 'shrink', dist: 1.3, frames: 14 }});
    out('#h14', FN({P}) - 8, {{ dy: -60, frames: 8 }});
    pop('#pz14', FN({P}) - 1, {{ s0: 3.2, rot: -80, rot1: 0, frames: 16, ease: 'softLand' }});
    rise('#wm14', FN({P + 0.32}), {{ dy: 40 }});
    pop('#cta14', FN({w[0]}) - 3, {{ s0: .7, frames: 12 }});
    say('#t14c', {w}, {{ dist: 24, frames: 9, raw: true }});
    for (let i = 0; i < 7; i++) {{ pop('#d14_' + i, FN({w[0] + 0.5}) + i * 2, {{ s0: .3, frames: 10 }}); key('#d14f_' + i, 'scale', 0, 0); key('#d14f_' + i, 'scale', FN({w[6]}) + i * 3, 0); key('#d14f_' + i, 'scale', FN({w[6]}) + i * 3 + 6, 1, 'snapSettle'); }}
    key('#cta14', 'scale', FN({w[7]}), 1); key('#cta14', 'scale', FN({w[7]}) + 7, 1.05, 'softInOut'); key('#cta14', 'scale', FN({w[7]}) + 16, 1, 'softInOut');
    key('#pz14', 'rotation', FN({w[3]}), 0); key('#pz14', 'rotation', END, 10, 'softInOut');
    key('#cam_n14', 'scale', FN({P}), 1); key('#cam_n14', 'scale', FN({w[3]}), 1.03); key('#cam_n14', 'scale', END, 1.07, 'softInOut'); }}
""" + s[j:]
# the last scene runs to the new end
s = s.replace("const C = [-OFF, 7.0, 11.9, 17.6, 21.0, 27.38, 30.15, 39.55, 43.1, 46.3, 48.72, 64.6, 74.7, 82.82, 88.95, 93.85, 96.02, 99.55, 104.55, 999];",
              "const C = [-OFF, 7.0, 11.9, 17.6, 21.0, 27.38, 30.15, 39.55, 43.1, 46.3, 48.72, 64.6, 74.7, 82.82, 88.95, 93.85, 96.02, 99.55, 104.55, 999];")
open(dst, 'w').write(s)
print('ok', V, 'duration', DUR, 'END', END)
