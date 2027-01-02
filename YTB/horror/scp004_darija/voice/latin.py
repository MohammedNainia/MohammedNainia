"""How a Latin-script listener hears each take (shows a doubled r or an extra vowel), old and new. Also word times."""
import sys, glob, fetch as F, numpy as np, subprocess
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
def a(f): return np.frombuffer(subprocess.run([F.M.FF,'-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
for f in sys.argv[1:]:
    x = a(f); r = []
    for l in ('ar', 'fr', 'en', 'tr'):
        s, _ = m.transcribe(x, language=l, beam_size=5, word_timestamps=l == 'ar', condition_on_previous_text=False); s = list(s)
        r.append(' '.join(f'{w.word.strip()}@{w.start:.2f}-{w.end:.2f}' for g in s for w in g.words) if l == 'ar' else l + ': ' + ' '.join(g.text.strip() for g in s))
    print(f.split('/')[-1], '|', ' | '.join(r), flush=True)
