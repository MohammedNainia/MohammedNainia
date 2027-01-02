import sys; import fetch as F
from faster_whisper import WhisperModel
import numpy as np, subprocess
m=WhisperModel('medium',device='cpu',compute_type='int8')
def a(f): return np.frombuffer(subprocess.run([F.M.FF,'-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
for f in sys.argv[1:]:
    s,_=m.transcribe(a(f),language='ar',beam_size=5); print(f,' / '.join(f'{x.start:.1f} {x.text}' for x in s),flush=True)
