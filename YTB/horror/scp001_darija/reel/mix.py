"""Full reel sound: approved narration + real Pixabay effects (scp001_long/sfx/raw). -> mix.wav"""
import os, subprocess, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 63.0; N = int(DUR * SR); S = H + '/../../scp001_long/sfx/raw/'
def rd(f, ss=0, t=None, af='anull'): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', f, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
bed, fx = np.zeros(N), np.zeros(N); LOG = []
def rms(x): q = x[np.abs(x) > 1e-4]; return np.sqrt(np.mean(q ** 2)) if len(q) else 1
def put(n, at, db, ss=0, t=None, af='anull', fi=.008, fo=.12, b=None, loop=False):
    "db = loudness (rms) for beds, peak for hits"
    x = rd(S + n + '.mp3', ss, t, af).copy(); x = x[:int((t or 99) * SR)]; k = min(len(x) // 2, int(fi * SR)); x[:k] *= np.linspace(0, 1, k); k = min(len(x) // 2, int(fo * SR)); x[-k:] *= np.linspace(1, 0, k) ** 1.5; x *= 10 ** (db / 20) / (rms(x) if b else np.abs(x).max()); a = int(at * SR); x = x[:N - a]; (bed if b else fx)[a:a + len(x)] += x; LOG.append((at, n, db))
V = rd(H + '/../voice/scp001_darija_fixed.mp3'); V = np.pad(V, (0, max(0, N - len(V))))[:N]; V *= 10 ** (-19 / 20) / rms(V)
slow = 'asetrate=30000,aresample=48000'; deep = 'asetrate=24000,aresample=48000,lowpass=f=700'
# beds
for a in range(0, 63, 18): put('amb_desert', a, -40, 1, min(19, 63 - a), fi=1.0, fo=1.0, b=1)
for a, e, db, n in ((0, 15.6, -37, 'amb_drone2'), (15.4, 27.9, -36, 'amb_drone'), (27.7, 43.6, -41, 'amb_drone3'), (43.4, 51.0, -36, 'amb_drone2'), (51.9, 62.4, -33, 'amb_drone')): put(n, a, db, 2, e - a, fi=.6, fo=.6, b=1)
for a, e, db in ((0, 4.0, -33), (4, 6.75, -35), (6.75, 7.75, -36), (7.75, 9.67, -32), (9.67, 13.3, -34), (51.92, 56.4, -33), (56.4, 62.3, -34)): put('fire_sword', a, db, 6 + a, e - a, fi=.04, fo=.06, b=1)
# the walker burns
put('footsteps_sand', .1, -17, 0, 2.5); put('burn_flash', 3.18, -6); put('hit_whoosh', 3.05, -12, 0, 1.0)
put('boom', 4.0, -7, af=slow); put('boom', 6.75, -10, 0, 1.0, slow); put('hit_whoosh', 7.68, -12, 0, 1.2)
put('drones', 9.6, -13, 1, 2.0, fo=.5)
for k, a in enumerate((10.45, 10.62, 10.80, 10.97, 11.12, 11.28, 11.45, 11.62, 11.80)): put('explosion', a, -12 + (k % 3), 0, .9, 'asetrate=%d,aresample=48000' % (52000 + 5000 * (k % 4)), fo=.5)
put('missile', 12.12, -9, 0, .75, fo=.05); put('explosion', 12.74, -3.5, af=slow); put('boom', 12.74, -6)
put('fire_sword', 13.4, -14, 30, 1.0, slow, .5, .1); put('explosion', 14.18, -8, af=slow); put('burn_flash', 14.2, -9); put('boom', 14.2, -9, af=slow)
# the voice in the head
for a in (17.4, 18.4, 19.4, 20.3, 21.2, 22.1, 22.9): put('heartbeat', a, -13 + (a - 17) * .6, .0, .95, fo=.2)
put('whisper', 17.6, -24, 0, 6.0, fi=1.5, fo=.3); put('hit_whoosh', 23.35, -10, 0, 1.0); put('boom', 23.82, -5, af=deep); put('eye_wet', 24.9, -18, 1, .8)
put('static', 31.38, -19, 0, .22); put('static', 33.18, -20, .3, .2); put('static', 34.72, -19, 0, .2); put('static', 36.1, -20, .5, .25); put('static', 31.6, -35, 1, 1.6, b=1); put('static', 34.94, -35, 1, 1.15, b=1)
put('paper', 36.45, -14, 0, 1.3); put('boom', 38.72, -12, 0, 1.2, deep); put('marker', 40.72, -18, 0, .3); put('paper', 43.5, -13, .2, .9); put('boom', 44.85, -9, 0, 1.6, deep); put('boom', 47.08, -6, 0, 1.6, deep)
for a in (45.9, 46.5, 47.9, 48.8, 49.6, 50.2): put('heartbeat', a, -11, 0, .9, fo=.2)
put('whisper', 48.6, -22, 1, 2.1, fi=1.2, fo=.05); put('hit_whoosh', 50.95, -11, 0, 1.0); put('boom', 50.8, -6, af=deep)
# he wakes: three heavy pushes, stone on stone, then fire
for a, db in ((52.05, -7), (52.6, -6), (53.15, -4)): put('boom', a, db, af=deep); put('chains', a, -17, 1, .5, deep, fo=.3)
put('fire_sword', 53.0, -13, 40, .8, fi=.6, fo=.05); put('burn_flash', 53.70, -6); put('explosion', 53.70, -7, af=slow); put('robot', 54.1, -20, 0, 1.1, deep, fo=.4)
put('boom', 55.2, -7, af=deep); put('boom', 55.95, -6, af=deep); put('hit_whoosh', 55.25, -13, 0, 1.2, slow)
for a in (58.27, 58.97, 59.42): put('boom', a, -6.5, 0, 1.3, deep); put('chains', a, -14, 0, .6, 'lowpass=f=2500', fo=.3)
put('explosion', 59.82, -2.5, af=deep); put('boom', 59.84, -4, af=slow); put('hit_whoosh', 60.2, -9, 0, 1.0, slow); put('hit_whoosh', 60.5, -9, 0, 1.0, slow); put('eye_wet', 60.85, -9, 1, 1.0); put('choir', 59.9, -12, 3, 2.5, fi=.3, fo=.1)
put('boom', 62.2, -3, 0, .8, deep)
# keep effects out of the way of words
env = np.sqrt(np.convolve(V ** 2, np.ones(4800) / 4800, 'same')); sp = np.convolve((env > .02).astype(float), np.ones(9600) / 9600, 'same'); duck = 10 ** (-14 * sp / 20); m = V + bed + fx * duck
m[int(62.45 * SR):] *= np.linspace(1, 0, N - int(62.45 * SR)) ** 2
subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'acompressor=threshold=-14dB:ratio=2.5:attack=6:release=120,loudnorm=I=-15.5:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', H + '/mix.wav'], input=m.tobytes(), check=True)
def L(x, a, b): return 20 * np.log10(rms(x[int(a * SR):int(b * SR)]) + 1e-9)
for a, b, n in ((0, 2, 'line1'), (5.3, 6.5, 'gate'), (8, 9.4, 'sword'), (9.8, 11.9, 'drones'), (13.5, 15.2, 'launch'), (18.5, 19.4, 'voice'), (54, 55, 'rises'), (56.6, 57.9, 'n12a'), (58.3, 59.6, 'n12b')): print(n, 'voice over effects dB', round(L(V, a, b) - L((bed + fx * duck), a, b), 1))
print(subprocess.run([FF, '-hide_banner', '-i', H + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='ignore').stderr[-420:])
