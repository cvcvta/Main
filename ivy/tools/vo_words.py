"""Word times on the film clock, measured on the edited VO (build/vo/vo_edit.wav).

Whisper's word timestamps drift early after a pause, so the edit is split into its speech regions
(measured on the raw take by tools/vo.py) and each region is transcribed on its own with word timestamps
(faster-whisper large-v3, local). Output: build/vo/words.json [{w, start, end, region}] in seconds,
and film/vo.json (the same, trimmed) which the film page reads its cue times from.
"""
import json, sys
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

SRC = 'build/vo/vo_edit.wav'
x, sr = sf.read(SRC)
assert sr % 16000 == 0
regs = [(a, b) for a, b, _ in json.load(open('build/vo/regions.json'))]  # from tools/vo.py, measured on the raw take
model = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else 'large-v3', device='cpu', compute_type='int8', cpu_threads=4)
words, PAD = [], 0.12
for i, (a, b) in enumerate(regs):
    i0, i1 = max(0, int((a - PAD) * sr)), min(len(x), int((b + PAD) * sr))
    clip = resample_poly(x[i0:i1], 1, sr // 16000).astype(np.float32)  # faster-whisper takes 16 kHz arrays
    segs, _ = model.transcribe(clip, language='en', word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                               initial_prompt='Ivy. It\'s 11:48 PM. Notes app. Draft the invoice.')
    for s in segs:
        for w in s.words:
            ws, we = i0 / sr + max(w.start, 0), i0 / sr + w.end
            words.append({'w': w.word.strip(), 'start': round(min(max(ws, a), b), 3), 'end': round(min(max(we, a + 0.03), b + 0.03), 3), 'region': i, 'p': round(w.probability, 2)})
    print(f"{a:6.2f}-{b:6.2f}  " + ' '.join(w['w'] for w in words if w['region'] == i))
json.dump(words, open('build/vo/words.json', 'w'), indent=1)
json.dump([{k: w[k] for k in ('w', 'start', 'end')} for w in words], open('film/vo.json', 'w'))  # the film reads its cues from this
print(len(words), 'words -> build/vo/words.json, film/vo.json')
