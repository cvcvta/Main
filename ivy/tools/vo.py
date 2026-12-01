"""Voice-over edit: clean the raw mic recording, cut the chosen takes, and lay them on the film's timeline.

    python3 tools/vo.py            -> build/vo/vo_edit.wav (48 kHz mono, processed)
                                      build/vo/words.json  (every kept word, timed on the film's clock)
                                      build/vo/edl.json    (which source ranges went where)

The raw file is assets/vo/TX02_MIC036_20261118_231900_orig.m4a (1:43, several takes and directions).
Kept: the opening lines (one take), "And here's the best part..." (one take), the SECOND take of
"Ivy does the work ... nothing to do" (the first was called a redo), and the last tagline take.
The price, trial and URL are captions, as directed in the recording; they are not spoken.
Speech regions (ffmpeg silencedetect on the raw take) are written to build/vo/regions.json on the film clock;
tools/vo_words.py then times every word region by region.
"""
import json, os, subprocess, re
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal

SR = 48000
RAW = 'assets/vo/TX02_MIC036_20261118_231900_orig.m4a'
OUT = 'build/vo'
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- the edit (source seconds of SPEECH, gap = silence before it)
LEAD = 0.62  # first word lands this far into the film (the picture is already moving)
PIECES = [  # (id, speech start, speech end, gap before, what)
    ('A', 1.298, 17.358, None, "It's 11:48 PM ... Ivy replaces all of it."),
    ('B', 27.898, 30.641, 1.05, "And here's the best part, and nobody else has it."),
    ('C1', 46.498, 47.740, 0.75, 'Ivy does the work.'),
    ('C2', 48.217, 48.982, 0.50, "Who hasn't paid me?"),
    ('C3', 49.491, 50.438, 1.20, 'Draft the invoice.'),
    ('C4', 50.825, 54.236, 1.25, 'When a new client books, send my welcome packet and schedule an intro call.'),
    ('C5', 55.456, 57.381, 1.22, 'She builds it, you tap approve.'),
    ('C6', 58.389, 60.586, 1.10, '11:48 PM, nothing to do.'),
    ('D', 93.525, 96.296, 1.25, 'Ivy, the AI that runs your back office.'),
]
PRE, POST = 0.06, 0.14  # handles around each piece's speech


def load_raw():
    tmp = os.path.join(OUT, 'raw.wav')
    if not os.path.exists(tmp):
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', RAW, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_f32le', tmp], check=True)
    x, sr = sf.read(tmp)
    assert sr == SR
    return x


def biquad(kind, f, q=0.707, gain_db=0.0):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w); al = s / (2 * q)
    if kind == 'peak':
        b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == 'hshelf':
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)]
        a = [(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]
    return np.array(b) / a[0], np.array(a) / a[0]


def envelope(x, att, rel):
    """One-pole peak follower (seconds)."""
    ga, gr = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR))
    out = np.zeros_like(x); e = 0.0
    ax = np.abs(x)
    for i in range(len(x)):
        v = ax[i]; g = ga if v > e else gr
        e = g * e + (1 - g) * v; out[i] = e
    return out


def process(x):
    # clean-up EQ: rumble out, a little less box, a little more presence and air
    b, a = signal.butter(2, 72 / (SR / 2), 'high'); x = signal.lfilter(b, a, x)
    for kind, f, q, g in (('peak', 290, 1.0, -2.0), ('peak', 4200, 0.9, 2.0), ('hshelf', 10000, 0.7, 1.5)):
        b, a = biquad(kind, f, q, g); x = signal.lfilter(b, a, x)
    # de-ess: duck the 5.5-10 kHz band when it runs hot against the whole signal
    b, a = signal.butter(2, [5500 / (SR / 2), 10000 / (SR / 2)], 'band')
    hi = signal.lfilter(b, a, x)
    eh, ef = envelope(hi, 0.002, 0.06), envelope(x, 0.002, 0.06)
    over = np.clip(20 * np.log10((eh + 1e-9) / (ef + 1e-9)) + 9.0, 0, None)  # dB the band exceeds (full - 9 dB)
    x = x - hi * (1 - 10 ** (-np.minimum(over, 6.0) / 20))
    # compression: 3:1 over a soft knee, 6 ms attack, 120 ms release
    env = envelope(x, 0.006, 0.12)
    lvl = 20 * np.log10(env + 1e-9)
    speech = lvl[lvl > -60]
    thr = np.percentile(speech, 55) if len(speech) else -30
    knee = 6.0
    o = lvl - thr
    red = np.where(o <= -knee / 2, 0, np.where(o >= knee / 2, o * (1 - 1 / 3), (1 - 1 / 3) * (o + knee / 2) ** 2 / (2 * knee)))
    return x * 10 ** (-red / 20)


def speech_regions(x):
    """Non-silent regions in source seconds (ffmpeg silencedetect, -45 dB, 0.12 s)."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(OUT, 'raw.wav'), '-af', 'silencedetect=noise=-45dB:d=0.12', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', r)]
    en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', r)]
    sil = list(zip(st, en + [len(x) / SR] * (len(st) - len(en))))
    regs, t = [], 0.0
    for a, b in sil:
        if a > t: regs.append((t, a))
        t = b
    if t < len(x) / SR: regs.append((t, len(x) / SR))
    return regs


def main():
    raw = load_raw()
    y = process(raw.copy())
    regs = speech_regions(raw)

    # timeline
    place, t = [], LEAD
    for i, (pid, s0, s1, gap, what) in enumerate(PIECES):
        if i: t = place[-1]['end'] + gap
        place.append({'id': pid, 'src': [s0, s1], 'start': round(t, 4), 'end': round(t + (s1 - s0), 4), 'text': what})
    last = place[-1]
    total = last['end'] + POST + 0.5
    out = np.zeros(int(total * SR) + SR)
    for p in place:
        a, b = p['src']
        i0, i1 = int((a - PRE) * SR), int((b + POST) * SR)
        seg = y[i0:i1].copy()
        n_in, n_out = int(0.012 * SR), int(0.05 * SR)
        seg[:n_in] *= np.linspace(0, 1, n_in); seg[-n_out:] *= np.linspace(1, 0, n_out)
        j0 = int((p['start'] - PRE) * SR)
        out[j0:j0 + len(seg)] += seg

    # level: speech at about -16 LUFS, peaks under -1.5 dBFS
    meter = pyln.Meter(SR)
    active = np.concatenate([out[int((p['start'] - PRE) * SR):int((p['end'] + POST) * SR)] for p in place])
    g = 10 ** ((-16.0 - meter.integrated_loudness(active)) / 20)
    out *= g
    ceil = 10 ** (-1.5 / 20)
    out = np.tanh(out / ceil) * ceil
    sf.write(os.path.join(OUT, 'vo_edit.wav'), out.astype(np.float32), SR, subtype='PCM_24')

    # speech regions (measured on the raw take, where pauses are still quiet) mapped onto the film clock
    out_regs = []
    for p in place:
        a, b = p['src']
        off = p['start'] - a
        for ra, rb in regs:
            lo, hi = max(ra, a), min(rb, b)
            if hi - lo > 0.05:
                out_regs.append([round(lo + off, 3), round(hi + off, 3), p['id']])
    json.dump(out_regs, open(os.path.join(OUT, 'regions.json'), 'w'), indent=0)
    json.dump({'pieces': place, 'duration_speech_end': last['end']}, open(os.path.join(OUT, 'edl.json'), 'w'), indent=1)
    print(f"vo_edit.wav {len(out) / SR:.2f} s, last word ends {last['end']:.2f} s, gain {20 * np.log10(g):+.1f} dB")
    for p in place:
        print(f"  {p['id']:3s} {p['start']:6.2f}-{p['end']:6.2f}  {p['text']}")


if __name__ == '__main__':
    main()
