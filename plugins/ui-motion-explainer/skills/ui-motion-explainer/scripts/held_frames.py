"""Find stretches of a film where the picture barely moves.

usage: held_frames.py film.mp4 [--min 2.0] [--thresh 1.2]

Prints each low-motion stretch (seconds) longer than --min. A stretch is low-motion
when no frame-to-frame change inside each 0.5 s bin exceeds --thresh (mean absolute
luma difference on a 108x192 proxy, 0-255). Give each one an interaction (tap,
typing, chip, check), a pan, or a camera move.
"""
import subprocess, sys
import numpy as np

args = sys.argv[1:]
def opt(name, default):
    if name in args:
        i = args.index(name); v = float(args[i + 1]); del args[i:i + 2]; return v
    return default
mn, th = opt('--min', 2.0), opt('--thresh', 1.2)
film = args[0]
w, h = 108, 192
fps = float(eval(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate',
                                 '-of', 'csv=p=0', film], capture_output=True, text=True).stdout.strip()))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', film, '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'],
                     capture_output=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)
d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
B = max(1, int(round(fps / 2)))
q = [d[i * B:(i + 1) * B].max() < th for i in range(len(d) // B)] + [False]
s, found = None, 0
for i, v in enumerate(q):
    if v and s is None:
        s = i
    if not v and s is not None:
        if (i - s) * 0.5 >= mn:
            print(f'{s * 0.5:7.1f} - {i * 0.5:7.1f} s   ({(i - s) * 0.5:.1f} s held)'); found += 1
        s = None
print(f'{found} held stretch(es) over {mn} s; mean motion {d.mean():.2f}/255')
