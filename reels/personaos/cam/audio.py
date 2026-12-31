#!/usr/bin/env python3
"""Soundtrack for a film in this folder: the paced voiceover plus the film's own sound cues, no music.

    python3 audio.py out/mo-is-the-o.cues.json 27.6 out/mo-is-the-o      -> out/mo-is-the-o.wav (48 kHz stereo, unmastered) and its two layers, .voice.wav and .cues.wav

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
    # the same mix as music-vo.py's build() without music, kept as two layers (voice, cues) that add up to it
    M, N = mv.M, mv.N
    noise = M.rng.bit_generator.state
    vo = mv.level_lines(mv.load_vo())
    vo *= 10 ** ((-16.5 - mv.vo_loudness(vo)) / 20)
    duck, verb = mv.vo_duck(vo), mv.np.zeros((2, N))
    fx = mv.cue_sounds(verb)
    end = mv.VO[-1]['t1']
    fx = M.apply_reverb(verb, M.reverb_ir()) * .28 * M.ramp([0, end - .04, end + .46, dur], [.22, .22, .44, .44]) * duck + fx * .5 * (.6 + .4 * duck)
    tail = mv.np.clip((dur - M.secs(N)) / .4, 0, 1)
    vo, fx = (M.filt(x, 'highpass', 28) * tail for x in (vo, fx))
    k = .9 / mv.np.max(mv.np.abs(vo + fx))
    M.rng.bit_generator.state = noise          # same noise both times
    check = mv.build()
    assert mv.np.max(mv.np.abs(check - (vo + fx) * k)) < 1e-6, 'the two layers no longer add up to build()'
for part, x in (('', vo + fx), ('.voice', vo), ('.cues', fx)):
    mv.M.write_wav(name + part + '.wav', x * k)
print('wrote', name + '.wav', '%.1fs' % dur, len(cues), 'cues')
