"""SCP-004 Darija reel sound: approved narration + real Pixabay effects already licensed for the longs (scp0XX_long/sfx/raw). -> mix.wav"""
import os, subprocess, json, numpy as np, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 84.0; N = int(DUR * SR); R = H + '/../../scp%s_long/sfx/raw/%s.mp3'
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
def bedp(n, a, e, db, ss=1, fi=.15, fo=.15, af='anull'): put(n, a, db, ss, e - a, af, fi, fo, 1)
# ---- beds
bedp('014/rain_heavy', 0, 2.42, -29, 2, .01, .03); bedp('004/rain', 0, 2.42, -31, 2, .01, .03); bedp('001/amb_drone2', 0, 12.7, -37, 3)
bedp('004/lamp_buzz', 2.42, 4.08, -34, 0, .01, .02); bedp('004/dark_wind', 4.08, 12.7, -38, 2, .05, .1); bedp('001/amb_drone3', 8.5, 18.5, -37, 2, .6)
bedp('004/lamp_buzz', 12.66, 37.6, -42); bedp('012/gen_hum', 12.66, 36.7, -43); bedp('004/dark_wind', 13.2, 15.6, -33, 4, .8, .5); bedp('012/strings_dark', 17.5, 36.5, -40, 5, 1.5, .5)
bedp('009/heater', 21.42, 24.05, -37, 0, .02, .05); bedp('004/wind', 27.8, 33.2, -33, 3, .5, .4); bedp('001/amb_drone', 30.3, 32.4, -33, 2, .1, .05)
bedp('001/amb_drone2', 39.0, 49.36, -37, 4, .8, .02); bedp('019/gbreath', 52.95, 60.6, -38, 0, .8, .1, slow); bedp('001/amb_drone', 55.5, 60.66, -36, 2, .4, .02)
bedp('004/lamp_buzz', 60.75, 68.95, -40); bedp('012/strings_dark', 63.4, 74.4, -37, 20, .5, .2); bedp('006/fire', 69.0, 70.58, -37, 1, .1, .05); bedp('001/amb_drone3', 70.58, 79.0, -36, 2, .2, .1)
bedp('001/amb_drone', 79.08, 83.72, -33, 2, .3, .02)
# ---- the grave, then him
put('012/thunder_clap', 0, -9, 0, 2.3); put('002/whoosh', 2.33, -11, 0, .5); put('001/lights_off', 2.42, -11, 0, .5); put('001/boom', 3.25, -7, af=deep)
# ---- the door
put('002/whoosh', 4.0, -12, 0, .8); put('004/door_creak', 4.15, -19, .3, 1.2); put('001/boom', 4.1, -12, 0, 1.3, deep); put('004/keys_jingle', 5.42, -10, 0, 1.6); put('019/metal_hit', 5.42, -17, 0, .4)
put('004/door_creak2', 7.08, -12, .1, .5); put('002/flesh', 7.55, -6, 0, .9); put('019/bones1', 7.58, -5, 0, .8); put('001/boom', 7.58, -3, 0, 1.2, deep); put('002/squish', 7.75, -8, 0, .6); put('018/body_fall', 8.1, -10, 0, .5)
put('002/eye_wet', 8.65, -12, 0, .6); put('002/pop', 9.0, -8, 0, .4, slow); put('002/squish', 9.3, -8, 0, 1.0, slow); put('018/riser', 9.0, -18, 0, 1.5, fi=.5, fo=.05); put('003/voice_rev', 9.9, -17, 0, .7, fi=.3)
put('004/key_insert', 10.6, -10, 0, .3); put('004/key_turn', 10.78, -6, 0, .6); put('004/door_creak', 11.45, -9, .4, 1.1, slow); put('002/whoosh', 12.0, -9, 0, .8, slow); put('001/boom', 12.62, -7, 0, 2.0, deep)
# ---- the room
put('018/clatter', 15.6, -20, 0, .7); put('019/ceramic1', 16.3, -19, 0, .4); put('018/clatter', 16.9, -21, .6, .6); put('001/heartbeat', 17.62, -12, 0, .8)
put('001/chains', 18.5, -9, .1, 1.1); put('005/padlock', 18.55, -8, 0, .4); put('004/paper', 19.7, -11, 0, .8); put('002/door_slam', 20.95, -14, 0, .6, far); put('001/boom', 21.0, -10, 0, 1.0, deep)
put('002/squish', 21.5, -11, 0, .7, slow); put('002/squish', 22.5, -13, .2, .6); put('002/flesh', 23.1, -14, 0, .8, slow); put('002/whoosh', 24.0, -13, 0, .6)
# ---- the rule
put('001/boom', 25.8, -10, 0, 1.2, deep); put('019/paper', 27.3, -14, 0, .5); put('002/whoosh', 28.75, -8, 0, .7); put('017/cloth_pass', 28.9, -12, 0, .7); put('004/paper', 29.1, -13, .2, .7)
for k in range(3): put('002/run_concrete', 30.35 + k * .28, -8, .1 + .32 * k, .28, fo=.05)
put('004/switch_off', 31.5, -7, 0, .3); put('004/static', 31.55, -14, 0, .3); put('004/switch_off', 31.72, -8, 0, .3); put('019/growl1', 31.72, -8, 0, .6, slow, .02, .1); put('001/boom', 31.75, -5, 0, .7, deep); put('004/switch_off', 32.0, -6, 0, .3)
for k in range(3): put('018/steps2', 32.4 + k * .33, -14, .1 + .33 * k, .3, fo=.1)
put('018/clatter', 33.5, -20, 0, .6); put('001/whisper', 35.0, -25, 0, 1.5); put('019/ceramic1', 36.1, -18, 0, .4)
# ---- the lamps die, from far to near
for i, a in enumerate((37.62, 37.82, 37.92, 38.22, 38.42, 38.67, 38.87, 39.02)): put('001/lights_off', a, -13 + .6 * i, 0, .3); put('004/switch_off', a, -12 + .6 * i, 0, .25)
put('003/gen_die', 37.7, -13, 0, 1.9, fo=.4); put('001/lights_off', 39.39, -3, 0, .5); put('001/boom', 39.4, -3, 0, 1.6, deep); put('016/gasp', 39.5, -13, 0, .5)
put('016/panic', 40.0, -25, 0, 2.2); put('001/alarm', 40.0, -32, 0, 2.0, 'lowpass=f=900')
for k, a in enumerate((42.29, 43.09, 43.824, 44.624, 45.248, 45.86, 46.46, 47.048, 47.848, 48.412)): put('001/heartbeat', a - .02, -11 + .3 * k, 0, .5, fo=.1)
put('016/breath', 48.95, -24, .3, .5)
# ---- silence. eleven. silence
put('001/boom', 51.5, -5, 0, 1.4, deep); put('001/heartbeat', 51.75, -13, 0, .6); put('001/heartbeat', 52.35, -11, 0, .6)
put('002/whoosh', 55.5, -12, 0, .7, slow)
for k in range(6): put('019/tick1', 55.65 + k * .32, -13, 0, .2)
put('018/clatter', 57.9, -24, 0, .3, slow); put('001/whisper', 58.0, -20, 0, 2.3, fi=.4); put('003/glove', 59.0, -9, 0, .5, slow); put('001/boom', 59.45, -8, 0, 1.2, deep); put('019/gbreath2', 59.9, -11, 0, .75, slow)
# ---- light
put('003/breaker', 60.66, -5, 0, .5); [put('017/spot_on', a, -12, 0, .3) for a in (60.8, 60.95, 61.06)]; put('016/gasp', 61.3, -17, 0, .6)
put('002/whoosh', 63.35, -10, 0, .5); put('001/boom', 64.5, -6, 0, .8, deep); put('001/boom', 65.95, -4, 0, 1.3, deep)
for k in range(4): put('018/steps2', 66.95 + k * .42, -12 + k, .1 + .33 * k, .3, fo=.1)
put('002/whoosh', 67.7, -6, 0, .8, slow); put('003/voice_rev', 67.3, -13, 0, .7, fi=.3); put('001/boom', 68.0, -6, 0, 1.0, deep)
# ---- the truth
put('001/heartbeat', 69.1, -11, 0, .7); put('001/heartbeat', 69.9, -10, 0, .7); put('009/igniter', 69.0, -19, 0, .3)
put('002/creak_metal', 70.55, -17, 0, .4); put('004/door_creak', 70.65, -10, .2, .9, slow); put('012/shovel', 70.95, -12, 0, .8); put('001/boom', 72.5, -4, 0, 1.8, deep); put('012/shovel', 73.3, -13, .2, .8)
put('002/whoosh', 74.35, -12, 0, .5); put('016/breath', 75.0, -26, 0, 1.2); put('001/boom', 76.38, -7, 0, 1.4, deep); put('001/heartbeat', 77.6, -11, 0, .7)
put('019/gbreath2', 77.95, -7, 0, 1.1, slow, .2, .15); put('001/heartbeat', 78.4, -9, 0, .7); put('001/heartbeat', 79.05, -9, 0, .7); put('015/crawl2', 79.5, -16, 0, 1.0, slow)
put('002/eye_wet', 80.95, -4, 0, .8, slow); put('001/boom', 81.05, -2, 0, 2.0, deep); put('019/rumble1', 81.0, -9, 0, 2.7, 'anull', .1, .05); put('019/growl2', 82.0, -4, 0, 1.3, slow, .1, .2); put('019/roar1', 82.75, -5, 0, .95, slow, .15, .03); put('002/flesh', 82.3, -9, 0, 1.0, slow)
put('001/lights_off', 83.70, -5, 0, .28)
# ---- keep effects out of the way of words
env = np.sqrt(np.convolve(V ** 2, np.ones(4800) / 4800, 'same')); sp = np.convolve((env > .02).astype(float), np.ones(9600) / 9600, 'same'); duck = 10 ** (-16 * sp / 20); m = V + bed + fx * duck
m[int((DUR - .02) * SR):] *= np.linspace(1, 0, N - int((DUR - .02) * SR))
subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'acompressor=threshold=-14dB:ratio=2.5:attack=6:release=120,loudnorm=I=-15.5:TP=-1.5:LRA=11', '-ar', '48000', '-ac', '2', H + '/mix.wav'], input=m.tobytes(), check=True)
json.dump(sorted(LOG), open(H + '/events.json', 'w'), indent=0)
def L(x, a, b): return 20 * np.log10(rms(x[int(a * SR):int(b * SR)]) + 1e-9)
lay = json.load(open(H + '/../voice/layout.json')); lay = lay if isinstance(lay, dict) else {}
for k, v in lay.items():
    if isinstance(v, list) and len(v) == 2: print(k, 'voice over effects dB', round(L(V, *v) - L(bed + fx * duck, *v), 1), end=' | ')
print(); print(subprocess.run([FF, '-hide_banner', '-i', H + '/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='ignore').stderr[-420:])
if 'dbg' in os.sys.argv:
    for t in np.arange(50.5, 51.8, .1): print(round(t, 1), 'V', round(L(V, t, t + .1), 1), 'bed', round(L(bed, t, t + .1), 1), 'fx', round(L(fx * duck, t, t + .1), 1))
