#!/usr/bin/env python3
"""The edit: picture, voice and sound cues as separate layers of a Tesseract project, exported to the finished reel.

    python3 edit.py mo-is-the-o | one-hire       needs out/<film>.video.mp4, .voice.wav, .cues.wav (PICTURE=1 ./build.sh <film>)
    python3 edit.py one-hire 3.2 2               only 2 s from 3.2 s, to out/<film>.test.mp4

Tesseract: https://github.com/mirage-hq/Tesseract (tsrct on the PATH or in ~/.local/share/Tesseract/bin). Its Linux build has no H.264
encoder, so the export goes through ffmpeg. The project (out/<film>.tsrct) holds its media, so it opens on its own in the app.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
film = sys.argv[1]; part = [round(float(a) * 1000) for a in sys.argv[2:4]]
ts = shutil.which('tsrct') or os.path.expanduser('~/.local/share/Tesseract/bin/tsrct')
run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True)
src, project = f'out/{film}', f'out/{film}.tsrct'
D = round(float(run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', src + '.video.mp4').stdout) * 1000)

if os.path.exists(project): os.remove(project)
run(ts, 'project', 'create', '--project', project)
run(ts, 'project', 'import-video', '--project', project, '--file', src + '.video.mp4', '--asset-id', 'picture')
for a in ('voice', 'cues'): run(ts, 'project', 'import-asset', '--project', project, '--file', f'{src}.{a}.wav', '--asset-id', a, '--kind', 'audio')

# mastering: the mix goes into the master limiter this much louder, for about -13.8 LUFS with peaks under -1 dBTP
log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', src + '.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
gain = round(-13.6 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]), 2)

span = {'start': 0, 'duration': D}
sound = lambda i, a, name, kind: {'type': 'createFxAudioLayer', 'compositionId': 'main', 'layerId': i, 'name': name, 'activeRange': span, 'sourceRange': span,
    'sourceIntrinsicDuration': D, 'source': {'assetId': a}, 'volume': 1.0, 'metadata': {'modality': kind, 'source': 'uploaded'}}
actions = [
    {'type': 'createFxVideoLayer', 'compositionId': 'main', 'layerId': 1, 'name': 'Picture (3D camera render)', 'activeRange': span, 'sourceRange': span,
     'sourceIntrinsicDuration': D, 'volume': None, 'transform': {'anchorPoint': [0, 0], 'position': [0, 0], 'scale': [100, 100], 'rotation': 0, 'opacity': 100},
     'source': {'assetId': 'picture', 'fit': 'cover', 'sourceRect': {'x': 0, 'y': 0, 'width': 1080, 'height': 1920}}},
    sound(2, 'voice', 'Voiceover', 'voiceover'), sound(3, 'cues', 'Sound cues', 'soundEffect'),
    {'type': 'updateFxComposition', 'compositionId': 'main', 'startTimeMs': 0, 'durationMs': D},
    {'type': 'addFxMixerEffect', 'compositionId': 'main', 'layerId': None, 'effect': {'id': 900, 'enabled': True, 'effect':
        {'type': 'limiter', 'ceilingDb': -1.6, 'releaseMs': 80, 'lookaheadMs': 5, 'inputDb': gain, 'stereoLink': 1, 'truePeak': True}}},
]
json.dump(actions, open(src + '.actions.json', 'w'), indent=1)
run(ts, 'project', 'apply', '--project', project, '--actions', src + '.actions.json')
out = src + '.test.mp4' if part else film + '.mp4'
subprocess.run([ts, 'export', '--project', project, '--fps', '30', '--audio-bitrate', '256', '--output', out, '--encoder-backend', 'external-ffmpeg-command',
    '--ffmpeg-path', shutil.which('ffmpeg')] + (['--start-ms', str(part[0]), '--duration-ms', str(part[1])] if part else []), check=True)
print('wrote', out, f'{D / 1000:.2f}s, {gain:+} dB into the limiter')
