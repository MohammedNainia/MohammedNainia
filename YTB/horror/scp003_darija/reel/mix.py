"""SCP-003 Darija reel sound: approved narration + real Pixabay effects already licensed for the longs (scp0XX_long/sfx/raw). -> mix.wav"""
import os, subprocess, json, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 86.083; N = int(DUR * SR); R = H + '/../../scp%s_long/sfx/raw/%s.mp3'
def rd(f, ss=0, t=None, af='anull'): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', f, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
bed, fx = np.zeros(N), np.zeros(N); LOG = []
def rms(x): q = x[np.abs(x) > 1e-4]; return np.sqrt(np.mean(q ** 2)) if len(q) else 1
def put(n, at, db, ss=0, t=None, af='anull', fi=.008, fo=.12, b=None):
    "n = 'ep/sound'. db = loudness (rms) for beds, peak for hits"
    ep, s = n.split('/'); x = rd(R % (ep, s), ss, None if b else t, af).copy()
    if b and len(x) < t * SR: x = np.tile(x, int(t * SR / max(1, len(x))) + 1)
    x = x[:int((t or 99) * SR)]; k = min(len(x) // 2, int(fi * SR)); x[:k] *= np.linspace(0, 1, k); k = min(len(x) // 2, int(fo * SR)); x[len(x) - k:] *= np.linspace(1, 0, k) ** 1.5; x *= 10 ** (db / 20) / ((rms(x) if b else np.abs(x).max()) + 1e-9); a = int(at * SR); x = x[:N - a]; (bed if b else fx)[a:a + len(x)] += x; LOG.append((round(at, 2), n, db))
V = rd(H + '/../voice/narration.mp3'); V = np.pad(V, (0, max(0, N - len(V))))[:N]; V *= 10 ** (-19 / 20) / rms(V)
slow = 'asetrate=30000,aresample=48000'; deep = 'asetrate=24000,aresample=48000,lowpass=f=700'; far = 'lowpass=f=900'; mut = 'lowpass=f=320'
# ---- beds
def bedp(n, a, e, db, ss=1, fi=.15, fo=.15, af='anull'): put(n, a, db, ss, e - a, af, fi, fo, 1)
bedp('012/gen_hum', 0, 28.4, -41); bedp('004/lamp_buzz', 0, 28.3, -42); bedp('001/amb_drone2', 0, 10, -36, 3); bedp('001/amb_drone3', 10, 27.5, -37, 2)
bedp('003/crawl', 12.5, 16.35, -33, 0, .3, .1); bedp('019/gbreath', 0, 5.3, -36, 0, .3, .3, slow); bedp('002/amb_facility', 29.0, 62.4, -41, 2); bedp('001/amb_drone', 30, 40.0, -36, 2, .3, .05)
bedp('003/crawl', 33.3, 36.05, -25, 2, .05, .02); bedp('015/rats', 33.3, 36.05, -33, 0, .05, .02)
bedp('015/crawl2', 41.9, 45.0, -33, 0, .6, .2); bedp('001/amb_drone2', 42, 61.3, -35, 4, 1.5, .02); bedp('012/strings_dark', 47.3, 61.3, -39, 5, 1.2, .02); bedp('019/gbreath', 47.4, 55.1, -39, 0, .4, .3, slow)
bedp('012/gen_hum', 62.5, 77.35, -41); bedp('004/lamp_buzz', 62.9, 68.6, -43); bedp('015/faucet', 68.65, 71.85, -31, .5, .08, .08); bedp('012/strings_dark', 71.8, 77.3, -34, 20, .6, .1); bedp('001/amb_drone', 71.8, 77.3, -36, 2, .3, .1)
bedp('009/heater', 77.3, 86.08, -37, .5, .1, .02); bedp('002/crickets', 77.3, 86.08, -46); bedp('001/amb_drone2', 80.5, 86.08, -37, 4, 1.5, .02)
# ---- the board
put('002/hit_whoosh', 0, -9, 0, 1.0); put('001/boom', .05, -7, af=deep); put('015/crawl2', .2, -17, 0, 1.6); put('019/claw1', 1.75, -13, 0, .6); put('001/heartbeat', 2.75, -11, 0, .9, slow); put('001/boom', 3.95, -8, 0, 1.6, deep)
put('002/whoosh', 5.2, -12, 0, .8); put('012/rock_crack', 5.35, -17, 0, .8, slow); put('002/eye_wet', 8.8, -12, 0, 1.0, slow); put('015/crawl2', 9.0, -15, 1, .9)
for k in range(6): put('019/tick1', 10.1 + k * .27, -14, 0, .2)
put('001/boom', 11.8, -6, af=deep); put('003/pulse', 11.85, -12, 0, .7)
put('019/metal_hit', 13.95, -10, 0, .4); put('015/grind', 13.1, -13, 0, 1.0); put('015/grinder', 14.1, -15, .5, 1.4); put('012/rock_crack', 14.95, -10, 0, .7); put('002/flesh', 15.5, -9, 0, .8, slow)
# ---- the rule
put('018/steps2', 16.35, -15, .1, .5); put('019/cloth_fold', 16.9, -18, 0, .6); put('002/whoosh', 17.9, -11, 0, .7); put('019/metal_hit', 18.05, -12, 0, .5, slow); put('001/boom', 18.05, -11, 0, 1.2, deep); put('003/glove', 20.9, -14, 0, .5); put('015/crawl2', 21.0, -14, .5, 1.0)
put('015/rats', 22.4, -11, 0, 1.0); put('015/crawl2', 23.5, -12, 0, 1.0); put('002/whoosh', 24.2, -14, 0, .7, slow); put('002/squish', 24.95, -12, 0, .6, slow); put('002/flesh', 25.2, -15, 0, 1.0, slow); put('015/rats2', 26.6, -11, 0, .7); put('002/pop', 26.55, -13, 0, .3, slow)
# ---- lights out
for a in (28.57, 28.97, 29.37): put('001/lights_off', a, -9, 0, .45); put('019/metal_hit', a, -15, 0, .3, slow)
put('003/gen_die', 28.55, -13, 0, 2.2, fo=.5); put('001/boom', 29.4, -9, af=deep)
for k in range(11): put('019/tick1', 30.02 + k * .3, -12 + k * .2, 0, .2)
for a, d in ((30.05, -12), (30.72, -11), (31.8, -10)): put('001/boom', a, d, 0, 1.0, deep); put('003/pulse', a, -13, 0, .4)
put('001/alarm', 31.9, -27, 0, 1.3, 'lowpass=f=1500')
put('015/grinder2', 33.35, -14, .3, 1.6); put('019/claw2', 34.2, -11, 0, .7); put('002/creak_metal', 33.9, -15, 0, 1.0)
for k in range(3): put('002/run_concrete', 35.1 + k * .28, -7, .1 + .32 * k, .28, fo=.05)
put('016/gasp', 35.2, -13, 0, .6); put('002/whoosh', 35.8, -9, 0, .3); put('018/knock', 36.07, -3, 0, .4, slow); put('001/boom', 36.07, -2, 0, 1.6, deep); put('002/squish', 36.1, -9, 0, .5)
for k in range(3): put('001/heartbeat', 37.3 + k * 1.05, -12, 0, .8)
# ---- it stops. then the hair
put('001/boom', 39.95, -14, 0, .8, mut); put('015/crawl2', 41.25, -14, 0, 1.0); put('019/claw1', 41.5, -17, 0, .5); put('002/eye_wet', 43.9, -11, 0, .8, slow)
for k in range(3): put('001/heartbeat', 42.1 + k * .85, -11, 0, .75)
put('001/whisper', 44.55, -16, 0, 1.3, fi=.3); put('004/voice_rev', 44.3, -15, 0, .75, fi=.3, fo=.03); put('001/boom', 46.95, -8, af=deep)
put('015/crawl2', 47.5, -11, 0, 1.8); put('002/flesh', 48.2, -12, 0, 1.4, slow); put('019/bones1', 48.0, -10, 0, .8, slow); put('018/riser', 48.3, -18, 0, 1.6, fi=.6, fo=.05); put('001/boom', 49.95, -4, 0, 2.0, deep); put('019/growl1', 51.3, -14, 0, .5, slow, .1, .3)
put('001/whisper', 51.7, -27, 1, 1.5); put('019/bones1', 52.6, -27, .2, .5, slow); put('019/gbreath2', 54.5, -10, 0, .7, slow)
put('002/flesh', 55.55, -9, 0, 1.3, slow); put('002/squish', 56.3, -8, 0, .7, slow); put('019/bones1', 57.4, -11, 0, .6); put('001/boom', 57.45, -9, 0, 1.4, deep); put('001/heartbeat', 58.5, -9, 0, .8); put('001/heartbeat', 59.3, -7, 0, .8)
put('002/whoosh', 60.0, -7, 0, .3); put('003/glove', 60.15, -4, 0, .5); put('001/boom', 60.17, -2, 0, 1.4, deep); put('019/bones1', 60.45, -4, 0, .7); put('002/flesh', 60.5, -7, 0, .8); put('019/screech1', 60.5, -10, 0, 1.0, slow, fo=.05); put('016/scream', 60.45, -14, 0, .95, 'lowpass=f=1400', fo=.03); put('001/lights_off', 61.45, -4, 0, .5)
# ---- after
for a in (62.52, 62.84, 63.08): put('004/switch_off', a, -8, 0, .35)
put('001/static', 62.45, -11, 0, .25); put('001/static', 64.95, -13, 0, .25); bedp('001/static', 62.55, 64.95, -38, 1, .01, .01)
put('002/squish', 65.5, -14, 0, .5); 
for k in range(5): put('018/steps2', 66.0 + k * .46, -15 - k, .1 + .33 * k, .3, fo=.1)
put('002/blast_door', 67.1, -13, 0, 1.3); put('019/bones1', 67.9, -12, 0, .35); put('002/squish', 67.5, -15, 0, .4, slow)
put('015/splash', 68.7, -13, 0, .6); put('001/boom', 69.95, -6, 0, 1.6, deep); put('002/hit_whoosh', 69.9, -13, 0, .9)
put('001/boom', 71.85, -10, 0, 1.3, deep); put('015/crawl2', 72.2, -14, 0, 1.2); put('001/boom', 73.3, -5, 0, 2.0, deep); put('016/gasp', 73.4, -11, 0, .9, slow); put('002/eye_wet', 73.3, -11, 0, .5)
for k in range(5): put('001/heartbeat', 74.5 + k * .58, -12 + k, 0, .55, fo=.1)
put('019/gbreath2', 75.5, -9, 0, 1.6, slow, .4, .1); put('016/scream', 76.2, -20, 0, 1.1, mut, .2, .03)
put('009/igniter', 77.33, -12, 0, .4); put('006/fire', 77.4, -23, 1, 1.5, fi=.3, fo=.5); put('019/cloth_fold', 80.15, -14, 0, .5); put('001/boom', 82.2, -7, 0, 1.6, deep); put('009/ice_crack', 82.3, -11, 0, .8); put('003/gen_die2', 83.6, -19, 0, 1.6)
put('015/crawl2', 84.4, -10, 0, 1.5, fi=.3, fo=.01); put('001/heartbeat', 84.5, -10, 0, .7); put('001/heartbeat', 85.3, -8, 0, .7); put('004/voice_rev', 85.3, -13, 0, .77, fi=.4, fo=.01)
# ---- keep effects out of the way of words
env = np.sqrt(np.convolve(V ** 2, np.ones(4800) / 4800, 'same')); sp = np.convolve((env > .02).astype(float), np.ones(9600) / 9600, 'same'); duck = 10 ** (-16 * sp / 20); m = V + bed + fx * duck
m[int((DUR - .02) * SR):] *= np.linspace(1, 0, N - int((DUR - .02) * SR))
subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'acompressor=threshold=-14dB:ratio=2.5:attack=6:release=120,loudnorm=I=-15.5:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', H + '/mix.wav'], input=m.tobytes(), check=True)
json.dump(sorted(LOG), open(H + '/events.json', 'w'), indent=0)
def L(x, a, b): return 20 * np.log10(rms(x[int(a * SR):int(b * SR)]) + 1e-9)
lay = json.load(open(H + '/../voice/layout.json')); lay = lay if isinstance(lay, dict) else {}
for k, v in lay.items():
    if isinstance(v, list): print(k, 'voice over effects dB', round(L(V, *v) - L(bed + fx * duck, *v), 1), end=' | ')
print(); print(subprocess.run([FF, '-hide_banner', '-i', H + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='ignore').stderr[-420:])
