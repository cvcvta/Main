"""Test edit: the original Canyon Air cut, revamped with pop-culture clip inserts.

Usage:
  python3 render.py ORIGINAL.mp4 CLIPS_DIR VO_DIR SFX_DIR OUT.mp4

Every piece is rendered to its own 720x1280/30fps/48k file, then joined.
Segment kinds:
  ("orig", a, b)                      original picture and sound
  ("card", spec)                      a clip card (house style) with its own sound mix
A card's sound is a list of layers: (file, start_in_file, start_on_card, dur, gain_db, filters)
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, SR = 720, 1280, 30, 48000
INK = "#0e0e10"
PURPLE = (125, 59, 238)
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_X = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
CARD_W, CARD_X = 664, 28

ORIG, CLIPS, VO, SFX, OUT = sys.argv[1:6]
TMP = tempfile.mkdtemp(prefix="edit_", dir=os.path.dirname(os.path.abspath(OUT)))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[:2000], r.stderr[-3000:], sep="\n")
        raise SystemExit(1)


def clip(name):
    return os.path.join(CLIPS, name)


# ---------- static layers ----------
def background(path, seed):
    """Light pastel field like the house template: off-white with soft colour blooms."""
    import random
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H), (247, 247, 247))
    blob = Image.new("RGB", (W, H), (247, 247, 247))
    d = ImageDraw.Draw(blob)
    tints = [(206, 186, 250), (186, 214, 252), (250, 200, 222), (196, 240, 214), (238, 233, 250)]
    for _ in range(5):
        c = rnd.choice(tints)
        x, y, r = rnd.randint(-100, W + 100), rnd.randint(150, H - 50), rnd.randint(180, 320)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    blob = blob.filter(ImageFilter.GaussianBlur(120))
    im = Image.blend(im, blob, 0.75)
    im.save(path)


def card_mask(path, w, h, r=30):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    m.save(path)


def shadow(path, w, h, x, y):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([x + 4, y + 18, x + w - 4, y + h + 18], 34, fill=(30, 20, 60, 70))
    s = s.filter(ImageFilter.GaussianBlur(22))
    s.save(path)


def textfile(txt, key):
    p = os.path.join(TMP, f"t_{key}.txt")
    open(p, "w").write(txt)
    return p


def esc(p):
    return p.replace(":", r"\:")


# ---------- card render ----------
def render_shots(spec, key):
    """Concatenate the card's shots into one silent clip at card size."""
    ch = spec["card_h"]
    parts = []
    for i, s in enumerate(spec["shots"]):
        out = os.path.join(TMP, f"{key}_shot{i}.mp4")
        speed = s.get("speed", 1.0)
        f = [f"crop={s['crop']}" if s.get("crop") else "null",
             f"scale={CARD_W}:{ch}:force_original_aspect_ratio=increase", f"crop={CARD_W}:{ch}", "setsar=1", f"fps={FPS}"]
        if s.get("freeze"):
            src_dur = 0.1
            f += [f"trim=end_frame=1", f"tpad=stop_mode=clone:stop_duration={s['dur']}"]
        else:
            src_dur = s["dur"] * speed
            if s.get("reverse"):
                f.append("reverse")
            if speed != 1.0:
                f.append(f"setpts=PTS/{speed}")
            if speed < 1:
                f.append(f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir")
        if s.get("vhs"):
            f += ["eq=saturation=1.5:contrast=1.15", "noise=alls=45:allf=t", "rgbashift=rh=7:bh=-7",
                  f"drawtext=fontfile={MONO}:text='<< REWIND':fontsize=34:fontcolor=white:x=24:y=20:shadowcolor=black:shadowx=2:shadowy=2"]
        f += [f"fps={FPS}", f"trim=duration={s['dur']}", "setpts=PTS-STARTPTS", "format=yuv420p"]
        pad = 0 if s.get("reverse") else 0.2
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["ss"]), "-t", f"{src_dur + pad:.3f}", "-i", clip(s["src"]),
             "-an", "-vf", ",".join(f), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", out])
        parts.append(out)
    lst = os.path.join(TMP, f"{key}_shots.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(TMP, f"{key}_shots.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    return joined


def render_card(spec, key):
    dur = spec["dur"]
    ch = spec["card_h"]
    cy = spec.get("card_y", (H - ch) // 2 - 10)
    bg, mk, sh = (os.path.join(TMP, f"{key}_{n}.png") for n in ("bg", "mask", "shadow"))
    background(bg, key)
    card_mask(mk, CARD_W, ch)
    shadow(sh, CARD_W, ch, CARD_X, cy)
    shots = render_shots(spec, key)

    draws = []
    if spec.get("kicker"):
        draws.append(f"drawtext=fontfile={FONT}:textfile={esc(textfile(spec['kicker'], key + 'k'))}:fontsize=22:fontcolor=0x7d3bee:x=(w-tw)/2:y=58")
    draws.append(f"drawtext=fontfile={FONT}:textfile={esc(textfile(spec['header'], key + 'h'))}:fontsize=44:fontcolor={INK}:x=(w-tw)/2:y=96")
    for j, (word, a, b) in enumerate(spec.get("captions", [])):
        draws.append(f"drawtext=fontfile={FONT_X}:textfile={esc(textfile(word, f'{key}c{j}'))}:fontsize=62:fontcolor={INK}"
                     f":x=(w-tw)/2:y={H - 220}:enable='between(t,{a:.3f},{b:.3f})'")
    zoom = ""
    if spec.get("punch"):  # quick punch-in zoom on impacts
        z = "+".join(f"0.09*gte(on/{FPS},{t})*exp(-(on/{FPS}-{t})*5)" for t in spec["punch"])
        zoom = f",zoompan=z='1+{z}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}"
    fc = (f"[0:v]loop=-1:1:0,trim=duration={dur},setpts=PTS-STARTPTS,fps={FPS}[bg];"
          f"[1:v]loop=-1:1:0,trim=duration={dur},setpts=PTS-STARTPTS,fps={FPS},format=rgba[sh];"
          f"[3:v]loop=-1:1:0,trim=duration={dur},setpts=PTS-STARTPTS,fps={FPS},format=gray[mk];"
          f"[2:v]fps={FPS},tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setpts=PTS-STARTPTS,format=rgba[cl];"
          f"[cl][mk]alphamerge[clm];"
          f"[bg][sh]overlay=0:0[b1];[b1][clm]overlay={CARD_X}:{cy}," + ",".join(draws) + zoom + ",format=yuv420p[v]")
    vid = os.path.join(TMP, f"{key}_v.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", bg, "-i", sh, "-i", shots, "-i", mk, "-filter_complex", fc, "-map", "[v]",
         "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", vid])
    aud = render_audio(spec["audio"], dur, key)
    out = os.path.join(TMP, f"{key}.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-t", f"{dur:.3f}", out])
    return out


def render_audio(layers, dur, key):
    """Mix sound layers. Each layer: dict(file, ss, at, dur, gain, af)."""
    ins, fc = [], []
    for i, L in enumerate(layers):
        ins += ["-ss", str(L.get("ss", 0)), "-t", f"{L.get('srcdur', L['dur']) + 0.05:.3f}", "-i", L["file"]]
        chain = [f"aresample={SR}", "aformat=channel_layouts=stereo"]
        if L.get("af"):
            chain.append(L["af"])
        chain += [f"atrim=duration={L['dur']}", "asetpts=PTS-STARTPTS", f"volume={L.get('gain', 0)}dB",
                  f"afade=t=out:st={max(0, L['dur'] - 0.04):.3f}:d=0.04", f"adelay={int(L.get('at', 0) * 1000)}|{int(L.get('at', 0) * 1000)}"]
        fc.append(f"[{i}:a]" + ",".join(chain) + f"[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(len(layers))) + f"amix=inputs={len(layers)}:normalize=0:duration=longest,"
              f"apad=whole_dur={dur},atrim=duration={dur}[a]")
    out = os.path.join(TMP, f"{key}_a.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", str(SR), out])
    return out


def render_orig(a, b, key):
    out = os.path.join(TMP, f"{key}.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", ORIG, "-t", f"{b - a:.3f}",
         "-vf", f"scale={W}:{H},fps={FPS},format=yuv420p", "-af", f"aresample={SR},afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.3f}:d=0.03",
         "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-ac", "2", out])
    return out


# ---------- loudness helpers ----------
_gain_cache = {}


def match_gain(path, ss, dur, target=-18.5):
    """dB to bring a source span to the original VO's loudness."""
    k = (path, ss, dur)
    if k not in _gain_cache:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(dur), "-i", path, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        i = [l for l in r.splitlines() if l.strip().startswith("I:")][-1]
        _gain_cache[k] = target - float(i.split()[1])
    return round(_gain_cache[k], 1)


def vo(name):
    return os.path.join(VO, name)


def sfx(name):
    return os.path.join(SFX, name)


def words(ws, offset, fix=None):
    """Turn [start,end,word] into caption windows that hold until the next word."""
    out = []
    for i, (a, b, w) in enumerate(ws):
        nxt = ws[i + 1][0] if i + 1 < len(ws) else b + 0.4
        w = (fix or {}).get(w, w).rstrip(",")
        out.append((w, a + offset, nxt + offset))
    return out


if __name__ == "__main__":
    edl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "edl.json")))
    pieces = []
    for i, seg in enumerate(edl["segments"]):
        key = f"s{i:02d}"
        if os.environ.get("ONLY") and key not in os.environ["ONLY"].split(","):
            continue
        if seg["kind"] == "orig":
            pieces.append(render_orig(seg["a"], seg["b"], key))
        else:
            spec = seg
            for L in spec["audio"]:
                L["file"] = {"orig": ORIG}.get(L["file"], L["file"])
                for base, d in (("clip:", CLIPS), ("vo:", VO), ("sfx:", SFX)):
                    if L["file"].startswith(base):
                        L["file"] = os.path.join(d, L["file"][len(base):])
                if L.get("match"):
                    L["gain"] = L.get("gain", 0) + match_gain(L["file"], L.get("ss", 0), L.get("srcdur", L["dur"]))
            pieces.append(render_card(spec, key))
        print(key, seg["kind"], seg.get("label", ""), flush=True)
    if os.environ.get("ONLY"):
        print("pieces:", *pieces, sep="\n"); raise SystemExit
    lst = os.path.join(TMP, "all.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in pieces))
    joined = os.path.join(TMP, "joined.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR),
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
    print("done", OUT, TMP)
