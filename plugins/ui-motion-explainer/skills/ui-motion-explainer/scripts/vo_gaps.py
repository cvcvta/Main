"""Insert pauses into a voiceover at natural breaks, to give the animation room.

usage: vo_gaps.py in.wav out.wav gaps.json [--lead 0.4]

gaps.json: [[voice_time, seconds], ...]. Voice times are in the voice's own clock
(without the lead). Put each one inside an existing silence (find them with
`ffmpeg -i in.wav -af silencedetect=n=-40dB:d=0.18 -f null -`), and never inside a
phrase. Prints the JS to paste into the film so every keyframe shifts with the audio.
"""
import json, subprocess, sys, wave
import numpy as np

args = sys.argv[1:]
lead = 0.4
if '--lead' in args:
    i = args.index('--lead'); lead = float(args[i + 1]); del args[i:i + 2]
src, dst, gp = args
gaps = sorted(json.load(open(gp)))
info = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate,channels', '-of', 'csv=p=0', src],
                      capture_output=True, text=True).stdout.strip().split(',')
sr, ch = int(info[0]), int(info[1])
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 's16le', '-'], capture_output=True).stdout,
                  np.int16).reshape(-1, ch)
parts, prev = [], 0
for t, g in gaps:
    i = int(round((t + lead) * sr))
    parts += [x[prev:i], np.zeros((int(round(g * sr)), ch), np.int16)]
    prev = i
parts.append(x[prev:])
y = np.concatenate(parts)
w = wave.open(dst, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes()); w.close()
total = sum(g for _, g in gaps)
print(f'wrote {dst}: {len(y) / sr:.2f} s (+{total:.2f} s)')
print('// paste into the film, then F = t => Math.round((G(t) + OFF) * FPS):')
print(f'const GAPS = {json.dumps(gaps)};')
print('const G = t => { let o = t; for (const [p, g] of GAPS) if (t > p) o += g; return o; };')
