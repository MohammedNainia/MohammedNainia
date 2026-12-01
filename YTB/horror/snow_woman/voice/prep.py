"""Artlist .mp3 -> trimmed, sped-up 48 kHz mono .wav, then faster-whisper word timings -> raw_words.json.
Haru (n*): Samara X at 1.25x. The snow woman / Mio (w1, m1): Artlist "Gloom" (British) at 1.0x, same voice on purpose.
    py prep.py"""
import json, os, subprocess
import imageio_ffmpeg
import numpy as np
from faster_whisper import WhisperModel

FF = imageio_ffmpeg.get_ffmpeg_exe()
NAMES = ['n1', 'n2', 'n3', 'n4', 'n5', 'w1', 'n6', 'n7', 'n8', 'n9', 'm1', 'n10']
TEMPO = {n: (1.0 if n[0] in 'wm' else 1.25) for n in NAMES}
TRIM = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse')

for n in NAMES:
    subprocess.run([FF, '-y', '-v', 'error', '-i', n + '.mp3', '-af', f'{TRIM},atempo={TEMPO[n]}',
                    '-ar', '48000', '-ac', '1', n + '.wav'], check=True)

m = WhisperModel('small.en', device='cpu', compute_type='int8')
out = {}
for n in NAMES:
    pcm = subprocess.run([FF, '-v', 'error', '-i', n + '.wav', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                         capture_output=True, check=True).stdout          # faster_whisper's own decoder breaks on this PyAV
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(audio, word_timestamps=True, language='en')
    out[n] = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
    print(n, ' '.join(w[0] for w in out[n]))
json.dump(out, open('raw_words.json', 'w'), indent=0)
