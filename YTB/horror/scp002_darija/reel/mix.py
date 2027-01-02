"""SCP-002 Darija reel sound: approved narration + real Pixabay effects already licensed for the longs (scp0XX_long/sfx/raw). -> mix.wav"""
import os, subprocess, json, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 104.5; N = int(DUR * SR); R = H + '/../../scp%s_long/sfx/raw/%s.mp3'
def rd(f, ss=0, t=None, af='anull'): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', f, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
bed, fx = np.zeros(N), np.zeros(N); LOG = []
def rms(x): q = x[np.abs(x) > 1e-4]; return np.sqrt(np.mean(q ** 2)) if len(q) else 1
def put(n, at, db, ss=0, t=None, af='anull', fi=.008, fo=.12, b=None):
    "n = 'ep/sound'. db = loudness (rms) for beds, peak for hits"
    ep, s = n.split('/'); x = rd(R % (ep, s), ss, None if b else t, af).copy()
    if b and len(x) < t * SR: x = np.tile(x, int(t * SR / max(1, len(x))) + 1)
    x = x[:int((t or 99) * SR)]; k = min(len(x) // 2, int(fi * SR)); x[:k] *= np.linspace(0, 1, k); k = min(len(x) // 2, int(fo * SR)); x[len(x) - k:] *= np.linspace(1, 0, k) ** 1.5; x *= 10 ** (db / 20) / ((rms(x) if b else np.abs(x).max()) + 1e-9); a = int(at * SR); x = x[:N - a]; (bed if b else fx)[a:a + len(x)] += x; LOG.append((round(at, 2), n, db))
V = rd(H + '/../voice/preview_A.mp3'); V = np.pad(V, (0, max(0, N - len(V))))[:N]; V *= 10 ** (-19 / 20) / rms(V)
slow = 'asetrate=30000,aresample=48000'; deep = 'asetrate=24000,aresample=48000,lowpass=f=700'; far = 'lowpass=f=900'; mut = 'lowpass=f=320'
# ---- beds
def bedp(n, a, e, db, ss=1, fi=.15, fo=.15, af='anull'): put(n, a, db, ss, e - a, af, fi, fo, 1)
bedp('004/lamp_buzz', 0, 4.08, -41); bedp('001/amb_drone2', 0, 4.1, -36, 3); bedp('002/crickets', 4.08, 7.33, -40); bedp('002/wind', 4.08, 7.33, -38)
for a, e in ((7.33, 9.3), (16.5, 22.08), (32, 33.67), (36.08, 44.1), (90.75, 94)): bedp('002/amb_facility', a, e, -37)
for a, e in ((9.3, 16.5), (22.08, 32), (33.67, 36.08), (44.1, 61.92), (61.92, 90.75)): bedp('001/amb_room', a, e, -40); bedp('004/lamp_buzz', a, e, -43)
bedp('001/amb_drone3', 9.0, 25.6, -39); bedp('012/strings_dark', 28.8, 36.1, -35, 5, .5, .6); bedp('001/amb_drone', 36.1, 44.2, -37, 2, .5, .4); bedp('001/amb_drone2', 44.1, 62, -37, 4, .6, .6)
bedp('019/gbreath', 44.3, 65.0, -33, 0, .8, .5, slow); bedp('012/strings_dark', 54.3, 64.9, -35, 20, 1.5, .1); bedp('001/amb_drone', 78.0, 90.7, -32, 2, .05, .1); bedp('018/music_tense', 80.9, 88.4, -33, 4, .1, .05); bedp('005/birds', 92.5, 99.6, -42); bedp('001/amb_room', 92.5, 104.5, -41); bedp('001/amb_drone3', 95.9, 104.5, -36, 2, .8, .1)
# ---- the chair, and the fall
put('002/hit_whoosh', 0, -9, 0, 1.0); put('001/boom', .05, -8, af=deep); put('019/bones1', 3.28, -9, 0, .9, fo=.3)
put('001/missile', 4.1, -9, 0, 1.75, fo=.05, fi=.2); put('001/explosion', 5.80, -2, af=slow); put('001/boom', 5.80, -4, af=deep); put('012/rock_crack', 6.1, -13, 0, 1.0); put('006/fire', 6.42, -17, 1, 1.0); put('002/flesh', 6.5, -11, 0, .9)
put('002/wheel', 7.45, -11, 0, 1.25); put('002/blast_door', 8.72, -7, 0, 1.6, fo=.5); put('004/door_creak', 8.8, -13, 0, 1.2, slow); put('002/hit_whoosh', 9.4, -14, 0, .9)
# ---- the tour: one sound per thing
put('007/tv_on', 10.56, -9, 0, .7); put('007/crt_noise', 10.6, -20, 1, .8); put('016/breath' if 0 else '019/cloth_fold', 11.34, -10, 0, .6); put('004/switch_off', 12.16, -8, 0, .4); put('002/whoosh', 13.7, -15, 0, .8); put('002/boom', 14.2, -15, 0, 1.2, deep); put('002/wind', 15.5, -19, 2, 1.0, 'lowpass=f=1200')
put('002/whoosh', 16.45, -13, 0, .7); put('002/flesh', 17.95, -11, 0, 1.2, slow); put('002/squish', 18.1, -12, 0, .7, slow); put('001/boom', 18.0, -10, 0, 1.3, deep)
# ---- seven men
for i in range(7): put('018/steps2', 19.3 + i * .26, -16, .1 + .3 * i, .26, fo=.08)
put('002/blast_door', 21.35, -5, 0, 1.2, fo=.4); put('001/boom', 21.5, -7, af=deep)
for a, n, db, s in ((22.18, '004/switch_off', -7, 'anull'), (22.76, '019/cloth_fold', -8, 'anull'), (23.36, '007/tv_on', -8, 'anull'), (23.94, '018/knock', -7, 'anull'), (24.54, '002/pop', -7, 'anull'), (24.74, '018/ball1', -8, 'anull'), (24.94, '007/chess', -8, 'anull'), (25.14, '002/pop', -8, slow)): put(n, a, db, 0, .5, s, fo=.15); put('002/squish', a, -14, 0, .35, fo=.1)
put('015/rats', 25.7, -10, 0, 1.3, fo=.3); put('018/jungle', 27.2, -30, 1, 1.4, b=1); put('002/whoosh', 27.9, -13, 0, .6); put('002/pop', 28.25, -12, 0, .3, slow)
for a in (28.9, 29.68, 30.46, 31.24): put('001/heartbeat', a, -9 + (a - 28.9) * .9, 0, .75, fo=.15)
put('019/gbreath2', 30.0, -10, 0, 2.0, slow, .5, .2); put('002/creak_metal', 32.05, -14, 0, .9); put('002/wheel', 32.0, -12, .5, .5); put('002/blast_door', 32.55, -11, 0, 1.0)
put('001/lights_off', 34.2, -6, 0, .5); put('019/bones1', 34.5, -7, 0, .9, fo=.3); put('004/switch_off', 34.72, -10, 0, .3); put('001/boom', 34.72, -4, af=deep); put('019/bones1', 35.6, -13, .5, .4, slow)
# ---- the rule
put('003/glove', 37.85, -6, 0, .5); put('001/boom', 37.9, -11, 0, 1.0, deep); put('001/whisper', 40.0, -21, 1, 1.4, fi=.5, fo=.1); put('002/blast_door', 41.3, -11, 0, 1.2)
for k in range(7): put('018/steps2', 41.6 + k * .34, -13, .1 + .33 * k, .3, fo=.1)
put('002/hit_whoosh', 43.3, -10, 0, 1.0)
# ---- inside
put('001/boom', 44.15, -9, af=deep); put('002/flesh', 45.8, -10, 0, 1.4, slow); put('019/gbreath', 45.75, -9, 0, 1.5, slow, .2, .2); put('019/cloth_fold', 47.6, -13, 0, .8); put('002/squish', 48.72, -14, 0, .4); put('018/whip' if 0 else '017/cloth_pass', 48.9, -14, 0, .8); put('001/boom', 49.6, -10, 0, 1.2, deep)
put('018/ball2', 52.75, -12, 0, .5); put('018/ball3', 53.25, -15, 0, .4); put('002/eye_wet', 53.05, -11, 1, .5); put('014/kids', 52.2, -25, 2, 2.6, 'lowpass=f=1800,aecho=.8:.6:60:.4', .6, .6); put('001/boom', 54.3, -10, 0, 1.5, deep)
put('019/bones1', 57.3, -13, 0, .5, slow); put('018/knock', 58.3, -13, 0, .25); put('019/bones1', 58.95, -6, 0, .7); put('002/hit_whoosh', 59.0, -14, 0, .7); put('001/ring', 59.9, -12, 0, 1.3, fo=.6); put('001/boom', 61.0, -12, 0, 1.2, deep)
for a in (61.95, 62.95, 63.9, 64.6): put('001/heartbeat', a, -11, 0, .9, fo=.2)
# ---- the walkie-talkie. Everything else stops
for a in (65.15, 66.95, 69.95, 71.85, 72.2, 74.45): put('001/static', a, -10 if a == 65.15 else -14, 0, .22)
for a, e in ((65.3, 66.95), (70.1, 71.85), (72.3, 74.45)): bedp('001/static', a, e, -36, 1, .01, .01)
put('001/boom', 65.18, -9, af=deep); put('001/boom', 71.1, -6, 0, 2.0, deep); put('001/boom', 74.62, -5, 0, 2.2, deep)
for k in range(5): put('001/heartbeat', 74.75 + k * .62, -7 + k * .6, 0, .6, fo=.12)
put('002/flesh', 75.9, -15, 0, 1.0, slow)
put('019/bones1', 78.18, -4, 0, .8); put('002/squish', 78.2, -5, 0, .7, slow); put('001/boom', 78.18, -3, af=deep); put('018/riser', 78.7, -11, 0, 1.3, fi=.4, fo=.05); put('002/flesh', 79.7, -6, 0, 1.1); put('019/screech1', 79.85, -11, 0, 1.0, slow, fo=.3); put('002/hit_whoosh', 79.85, -5, 0, .9)
# ---- no way out
for k in range(4): put('002/run_concrete', 80.9 + k * .32, -10, .1 + .32 * k, .32, fo=.05)
put('016/gasp', 81.0, -11, 0, .8); put('001/boom', 82.25, -4, af=deep); put('018/dent1', 82.5, -10, 0, .4); put('018/dent2', 82.9, -11, 0, .4); put('002/whoosh', 83.35, -12, 0, .7); put('001/boom', 84.9, -12, 0, 1.3, deep)
for k in range(8): put('019/glasshit', 86.33 + k * .263, -8 - (k % 2) * 2, 0, .30, fo=.12); put('008/knock', 86.33 + k * .263, -10, 0, .22, 'asetrate=40000,aresample=48000')
put('016/scream', 87.2, -15, 0, 1.15, 'lowpass=f=1500', fo=.05)
for k in range(9): put('008/knock', 88.45 + k * .263, -13 - k * .7, 0, .25, mut)
put('001/lights_off', 90.72, -6, 0, .5); put('001/boom', 90.75, -8, 0, 1.4, deep)
# ---- morning
put('002/wheel', 92.1, -14, .3, .5); put('002/blast_door', 92.5, -8, 0, 1.4, fo=.5); put('018/steps2', 93.2, -16, .1, .6); put('001/boom', 95.95, -9, af=deep); put('002/whoosh', 95.9, -13, 0, .8)
put('007/tv_button', 99.95, -6, 0, .3); put('001/static', 99.98, -7, 0, .45, fo=.2); put('002/radio', 100.0, -18, 0, .8); bedp('001/static', 100.4, 104.45, -35, 1, .05, .01); put('014/gramo' if 0 else '019/gbreath', 101.0, -20, 0, 3.0, slow, .5, .3)
put('001/static', 104.2, -6, .5, .3, fo=.01)
# ---- keep effects out of the way of words
env = np.sqrt(np.convolve(V ** 2, np.ones(4800) / 4800, 'same')); sp = np.convolve((env > .02).astype(float), np.ones(9600) / 9600, 'same'); duck = 10 ** (-16 * sp / 20); m = V + bed + fx * duck
m[int((DUR - .02) * SR):] *= np.linspace(1, 0, N - int((DUR - .02) * SR))
subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'acompressor=threshold=-14dB:ratio=2.5:attack=6:release=120,loudnorm=I=-15.5:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', H + '/mix.wav'], input=m.tobytes(), check=True)
json.dump(sorted(LOG), open(H + '/events.json', 'w'), indent=0)
def L(x, a, b): return 20 * np.log10(rms(x[int(a * SR):int(b * SR)]) + 1e-9)
lay = json.load(open(H + '/../voice/layout_A.json')); lay = lay if isinstance(lay, dict) else {}
for k, v in lay.items():
    if isinstance(v, list): print(k, 'voice over effects dB', round(L(V, *v) - L(bed + fx * duck, *v), 1), end=' | ')
print(); print(subprocess.run([FF, '-hide_banner', '-i', H + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='ignore').stderr[-420:])
