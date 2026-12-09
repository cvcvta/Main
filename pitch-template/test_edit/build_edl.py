"""Writes edl.json for the Canyon Air test edit. Times are seconds in the original cut.

Cut points sit in measured silences of the original VO (energy dips, not transcript ends).
Fish lines (voice 2a43b7f8098e45fc94bde2ff4170530c, s3-pro, speed 1.05) carry word timings from
a transcription pass so captions land on the word.
"""
import json, os

END = 736.8
VO_A = [[0.0, 0.4, "That's"], [0.4, 0.78, "Conor"], [0.78, 1.3, "McGregor"], [1.3, 1.48, "with"], [1.48, 1.76, "no"],
        [1.76, 2.1, "left"], [2.1, 2.38, "hook."]]
VO_B = [[0.02, 0.44, "13"], [0.44, 1.04, "seconds."], [1.28, 1.68, "One"], [1.68, 2.14, "punch."], [2.34, 2.72, "Fight's"],
        [2.72, 3.08, "over."], [3.42, 3.62, "The"], [3.62, 3.94, "ad's"], [4.08, 4.14, "the"], [4.14, 4.48, "jab."],
        [4.7, 4.88, "The"], [4.88, 5.3, "page's"], [5.42, 5.5, "the"], [5.5, 5.76, "left"], [5.76, 6.2, "hook."],
        [6.5, 6.8, "Throw"], [6.8, 7.28, "jabs"], [7.28, 7.42, "with"], [7.42, 7.76, "nothing"], [7.76, 8.08, "behind"],
        [8.08, 8.34, "them,"], [8.54, 8.62, "and"], [8.62, 9.02, "nobody"], [9.02, 9.3, "goes"], [9.3, 9.62, "down."]]
VO_C = [[0.0, 0.28, "So"], [0.28, 0.72, "every"], [0.72, 0.98, "new"], [0.98, 1.32, "ad"], [1.32, 1.54, "gets"],
        [1.54, 1.7, "its"], [1.7, 2.0, "left"], [2.0, 2.36, "hook"], [2.36, 2.62, "back."], [3.0, 3.14, "Its"],
        [3.14, 3.44, "own"], [3.44, 3.94, "page."]]

KO_CROP = "427:240:106:60"      # drops the uploader's watermark bands and corner bugs
C43 = "960:720:160:0"            # 16:9 720p -> centred 4:3


def caps(ws, off, tail=0.35):
    out = []
    for i, (a, b, w) in enumerate(ws):
        nxt = ws[i + 1][0] if i + 1 < len(ws) else b + tail
        out.append([w.rstrip(","), round(a + off, 3), round(nxt + off, 3)])
    return out


def orig(a, b):
    return {"kind": "orig", "a": a, "b": b}


def insert(label, src, ss, dur, crop, card_h, kicker, header, caption, extra_audio=()):
    """A clip that plays with its own sound, between two lines of the VO."""
    return {"kind": "card", "label": label, "dur": dur, "card_h": card_h, "kicker": kicker, "header": header,
            "shots": [{"src": src, "ss": ss, "dur": dur, "crop": crop}],
            "captions": [[caption, 0, dur]] if caption else [],
            "audio": [{"file": "clip:" + src, "ss": ss, "dur": dur, "match": True}, *extra_audio]}


def overlay(label, a, dur, src, ss, crop, card_h, kicker, header, caption, sfx=()):
    """A clip that covers the picture while the original VO keeps talking."""
    return {"kind": "card", "label": label, "dur": dur, "card_h": card_h, "kicker": kicker, "header": header,
            "shots": [{"src": src, "ss": ss, "dur": dur, "crop": crop}],
            "captions": [[caption, 0, dur]] if caption else [],
            "audio": [{"file": "orig", "ss": a, "dur": dur}, *sfx]}


# ---- the McGregor sequence: replaces the quarterback line (425.4-432.42) ----
t_rt, t_frz, t_rw, t_slow, t_down = 2.9, 0.5, 0.6, 2.0 / 0.3, 4.8
s2 = t_rt
s3 = s2 + t_frz
s4 = s3 + t_rw
hit = s4 + 1.0 / 0.3            # punch lands 1.0 s into the slow-mo source span
s5 = s4 + t_slow
ko_dur = round(s5 + t_down, 3)
b_at = round(hit - 1.9, 3)      # "One punch" lands on the hit
KO = {
    "kind": "card", "label": "McGregor KO (no left hook)", "dur": ko_dur, "card_h": 374,
    "kicker": "UFC 194 · McGregor vs. Aldo", "header": "No left hook.",
    "shots": [
        {"src": "ko2.mp4", "ss": 35.4, "dur": t_rt, "crop": KO_CROP},
        {"src": "ko2.mp4", "ss": 38.3, "dur": t_frz, "crop": KO_CROP, "freeze": True},
        {"src": "ko2.mp4", "ss": 36.5, "dur": t_rw, "crop": KO_CROP, "speed": 3.0, "reverse": True, "vhs": True},
        {"src": "ko2.mp4", "ss": 36.8, "dur": round(t_slow, 3), "crop": KO_CROP, "speed": 0.3},
        {"src": "ko2.mp4", "ss": 38.8, "dur": t_down, "crop": KO_CROP, "speed": 0.5},
    ],
    "captions": caps(VO_A, 0.05) + [["Wait.", s2, s3]] + caps(VO_B, b_at),
    "punch": [2.45, round(hit, 3)],
    "audio": [
        {"file": "clip:ko2.mp4", "ss": 35.4, "dur": t_rt, "match": True, "gain": -9},
        {"file": "vo:vo_a.mp3", "ss": 0, "at": 0.05, "dur": 2.8, "match": True},
        {"file": "sfx:scratch.wav", "ss": 0, "at": s2 - 0.05, "dur": 0.55, "gain": -4},
        {"file": "clip:ko2.mp4", "ss": 36.5, "srcdur": 1.8, "at": s3, "dur": t_rw, "match": True, "gain": -6,
         "af": "areverse,atempo=2.0,atempo=1.5"},
        {"file": "clip:ko2.mp4", "ss": 36.8, "srcdur": 2.0, "at": s4, "dur": round(t_slow, 3), "match": True, "gain": -12,
         "af": "asetrate=24000,aresample=48000,atempo=0.6"},
        {"file": "sfx:boom.wav", "ss": 0, "at": round(hit - 0.03, 3), "dur": 1.8, "gain": -2},
        {"file": "vo:vo_b.mp3", "ss": 0, "at": b_at, "dur": 10.0, "match": True},
        {"file": "sfx:crowd.wav", "ss": 2, "at": s5, "dur": t_down, "gain": -24, "af": "afade=t=in:d=1.2"},
    ],
}

# ---- "its own receiver" line becomes the left hook, then the Mac is back ----
LEFT_HOOK = {
    "kind": "card", "label": "Fish line C", "dur": 4.5, "card_h": 374,
    "kicker": "UFC 194 · McGregor vs. Aldo", "header": "Every ad gets its left hook.",
    "shots": [{"src": "ko2.mp4", "ss": 45.3, "dur": 4.5, "crop": KO_CROP}],
    "captions": caps(VO_C, 0.08),
    "audio": [{"file": "vo:vo_c.mp3", "ss": 0, "at": 0.08, "dur": 4.38, "match": True},
              {"file": "clip:ko2.mp4", "ss": 45.3, "dur": 4.5, "match": True, "gain": -16}],
}

segments = [
    orig(0, 207.05),
    overlay("Morpheus on 'Hold up'", 207.05, 2.2, "morpheus2.mp4", 243.8, "725:544:150:0", 498,
            "The Matrix", "Hold up.", "",
            sfx=[{"file": "sfx:bassdrop.wav", "ss": 0, "at": 0.05, "dur": 2.15, "gain": -5}]),
    orig(209.25, 217.7),
    insert("What is internet", "internet.mp4", 12.85, 2.4, None, 374, "NBC Today · 1994", "First, the internet.",
           "What is internet?"),
    orig(217.7, 226.9),
    insert("Ballmer laughs at the iPhone", "ballmer.mp4", 11.85, 5.5, None, 548, "Microsoft CEO · 2007",
           "Then the iPhone.", "lol."),
    orig(226.9, 239.15),
    overlay("Scrooge dive", 239.15, 2.8, "scrooge.mp4", 4.8, None, 498, "DuckTales", "A stupid number of zeros.", ""),
    orig(241.95, 301.35),
    insert("You're fired", "fired.mp4", 18.0, 1.7, C43, 498, "The Apprentice", "Losers get cut.", "You're fired."),
    orig(301.35, 425.4),
    KO,
    orig(432.42, 444.95),
    LEFT_HOOK,
    insert("The Mac is back", "kingmac.mp4", 1.15, 2.65, C43, 498, "Surprise, surprise.", "The Mac is back.", "",
           extra_audio=[{"file": "sfx:crowd.wav", "ss": 4, "dur": 2.65, "gain": -22, "af": "afade=t=in:d=0.3"}]),
    orig(449.6, 472.0),
    insert("Mr. Krabs", "c_x50joh6.mp4", 37.0, 3.0, C43, 498, "SpongeBob", "No lead brokers.", "Your money."),
    orig(472.0, 546.75),
    overlay("Bolt on 'speed to lead'", 546.75, 2.6, "bolt.mp4", 21.8, "480:360:80:0", 498, "Usain Bolt", "Speed to lead.",
            ""),
    orig(549.35, 574.45),
    dict(insert("Adele 'Hello'", "c_x3e1r8n.mp4", 4.6, 2.85, C43, 498, "They go quiet. Moe:", "Hello, it's me.", ""),
         # her opening line is sung over a dark wide shot; show the close-up that follows it
         shots=[{"src": "c_x3e1r8n.mp4", "ss": 7.1, "dur": 2.85, "crop": C43}]),
    orig(574.45, 606.7),
    insert("Show me the money", "maguire.mp4", 0.0, 1.5, "640:480:40:0", 498, "Jerry Maguire", "Booked jobs.",
           "Show me the money!"),
    orig(606.7, 705.15),
    insert("Apologize to absolutely nobody", "oi_x6u6h7l.mp4", 79.3, 4.5, "640:480:104:0", 498, "UFC 205",
           "Then we go beat them.", "Absolutely nobody."),
    orig(705.15, END),
]

json.dump({"segments": segments}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "edl.json"), "w"), indent=1)
total = sum((s["b"] - s["a"]) if s["kind"] == "orig" else s["dur"] for s in segments)
print(f"{len(segments)} segments, {total:.1f}s")
