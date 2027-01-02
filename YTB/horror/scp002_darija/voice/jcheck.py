"""Is each Arabic jim soft (zh) or a hard g? py jcheck.py file.mp3 ... -> spectrogram image per word with jim, plus share of 1.8-6 kHz energy"""
import sys, os, subprocess, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import fetch as F
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
for f in sys.argv[1:]:
    x = np.frombuffer(subprocess.run([F.M.FF, '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    s, _ = m.transcribe(x, language='ar', beam_size=5, word_timestamps=True); ws = [w for g in s for w in g.words]
    print(f, ' '.join(w.word.strip() for w in ws), flush=True)
    sel = [w for w in ws if 'ج' in w.word or w is ws[0]]; fig, ax = plt.subplots(1, len(sel), figsize=(4 * len(sel), 4), squeeze=False)
    for a, w in zip(ax[0], sel):
        i, j = int(max(0, w.start - .15) * 16000), int((w.end + .1) * 16000); a.specgram(x[i:j] + 1e-6, NFFT=256, noverlap=224, Fs=16000, cmap='magma', vmin=-130, vmax=-40); a.set_title(f'{w.start:.2f}-{w.end:.2f}')
    plt.tight_layout(); plt.savefig(os.path.join(F.H, 'raw', 'j_' + os.path.basename(f)[:-4] + '.png'), dpi=60); plt.close()
