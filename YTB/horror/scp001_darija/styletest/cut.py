"""Sound for the 5 s tests (our Pixabay effects + the approved Darija voice), then four numbered mp4s"""
import os, subprocess, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = int(5.0 * SR); S = H + '/../../scp001_long/sfx/raw/'
def rd(f, ss=0, t=None, af='anull'): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', f, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
m = np.zeros(N)
def put(x, at, db, pk=True, fi=.005, fo=.08):
    x = x.copy(); k = int(fi * SR); x[:k] *= np.linspace(0, 1, k); k = int(fo * SR); x[-k:] *= np.linspace(1, 0, k); x *= 10 ** (db / 20) / (np.abs(x).max() if pk else 1); a = int(at * SR); x = x[:N - a]; m[a:a + len(x)] += x
V = H + '/../voice/scp001_darija_fixed.mp3'
put(rd(S + 'amb_desert.mp3', 2, 5), 0, -20, fi=.1, fo=.3); put(rd(S + 'amb_drone2.mp3', 6, 5), 0, -19, fi=.3, fo=.3); put(rd(S + 'heartbeat.mp3', 0, 2.2), .05, -13)
put(rd(V, 50.758, 3.0), .33, -2.5, fo=.5)                                   # the giant: hrab
put(rd(S + 'hit_whoosh.mp3', 0, 1.1), .98, -11); put(rd(S + 'fire_sword.mp3', 4, 2.75), 2.25, -11, fi=.02, fo=.3); put(rd(S + 'boom.mp3'), 2.25, -7)
for t in (2.55, 3.05, 3.5): put(rd(S + 'boom.mp3', 0, .8, 'asetrate=30000,aresample=48000,lowpass=f=900'), t, -9, fo=.4)   # three heavy pushes of the head
put(rd(V, 53.861, 1.42), 2.42, -4, fo=.05); put(rd(S + 'burn_flash.mp3', 0, 1.3), 3.72, -6, fo=.6); put(rd(S + 'explosion.mp3', 0, 1.3, 'lowpass=f=2500'), 3.78, -6, fo=.7)
m[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR)); w = H + '/mix.wav'
subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-ar', '48000', w], input=m.tobytes(), check=True)
for i, s in enumerate(('clay', 'oil', 'engrave', 'comic'), 1):
    tag = f"drawbox=x=40:y=40:w=92:h=92:color=black@0.65:t=fill,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{i}':fontcolor=white:fontsize=64:x=86-tw/2:y=86-th/2"
    subprocess.run([FF, '-y', '-v', 'error', '-framerate', '12', '-i', f'{H}/out_{s}/%04d.png', '-i', w, '-vf', f'fps=24,{tag},format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{H}/test{i}_{s}.mp4'], check=True)
