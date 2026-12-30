#!/usr/bin/env python3
"""Soundtrack for a film in this folder: the paced voiceover plus the film's own sound cues, no music.

    python3 audio.py out/mo-is-the-o.cues.json 27.6 out/mo-is-the-o      -> out/mo-is-the-o.wav (48 kHz stereo, unmastered)

Reuses ../music-vo.py (the pauses from ../assets/vo-edit.json, line leveling, the cue synths). render.mjs writes the cue list.
"""
import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REEL = os.path.dirname(HERE)
sys.path.insert(0, REEL)
spec = importlib.util.spec_from_file_location('music_vo', os.path.join(REEL, 'music-vo.py'))
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)

cue_file, dur, name = sys.argv[1], float(sys.argv[2]), sys.argv[3]
mv.DUR, mv.N = dur, int(mv.SR * dur)
with tempfile.TemporaryDirectory() as tmp:
    mv.M.DUR, mv.M.N, mv.OUT = dur, mv.N, tmp          # music-vo.py's helpers read these module globals
    cues = [{'t': c['t'], 'type': c['kind'], 'g': float(c['g']), 'p': float(c['p'] or 0)} for c in json.load(open(cue_file)) if c['t'] < dur]
    json.dump(cues, open(os.path.join(tmp, 'sfx-reel-vo.json'), 'w'))   # the file name music-vo.py's cue reader expects
    audio = mv.build()
mv.M.write_wav(name + '.wav', audio)
print('wrote', name + '.wav', '%.1fs' % dur, len(cues), 'cues')
