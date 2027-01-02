import json, numpy as np, subprocess, fetch as F
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8'); x = np.frombuffer(subprocess.run([F.M.FF, '-v', 'error', '-i', 'narration.mp3', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
for n, (a, b) in json.load(open('layout.json')).items():
    s, _ = m.transcribe(x[int(max(0, a - .1) * 16000):int((b + .2) * 16000)], language='ar', beam_size=5, word_timestamps=True); print(n, a, b, ' '.join(f'{w.word.strip()}@{w.start + max(0, a - .1):.2f}' for g in s for w in g.words), flush=True)
