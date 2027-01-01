"""Darija narrator samples: the SCP-019 opening in Moroccan Darija.
1 Russell (Artlist v3)  2 Russell (Artlist v4)  3 native Arabic voice (Artlist)  4 Russell cloned in VoiceStudio  5 new Moroccan voice (VoiceStudio design)
    py make.py <session transcript.jsonl>      VoiceStudio must be open (127.0.0.1:3900)"""
import os, sys, re, json, subprocess, difflib, urllib.parse
import numpy as np, requests, imageio_ffmpeg
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, 'raw'); FF = imageio_ffmpeg.get_ffmpeg_exe(); API = 'http://127.0.0.1:3900'; SR = 48000
T = ['هاد الراجل غادي يطل على داخل واحد الخابية. وهادي هي آخر حاجة غادي يديرها فحياتو.',
     'كل ساعة، بالليل و بالنهار، هاد الخابية كتخرج وحش. عمرها ما فوتات شي ساعة.',
     'ولكن هاد الليلة، سكتات. وهو كيحساب ليه بلي كلشي سالا.',
     'الوحوش كيهضرو، بالمناسبة. كيتمتمو باليونانية القديمة.',
     'وفاللخر ديال هاد الفيديو، غادي تعرف شنو كانو كيقولو، وديال من هاداك الصوت.']
REF_EN = (os.path.join(H, '..', 'scp019_long', 'voice', 'en', 'parts', 'c0p2.wav'),
          "Every hour, day and night, this jar makes a monster. It has never missed one. But tonight, it's gone quiet, and he thinks that means it's over.")
norm = lambda s: re.sub(r'[^ء-ي]', '', re.sub('[أإآ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه'))
def rd(f): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def trim(x): i = np.where(np.abs(x) > .01)[0]; return x[max(0, i[0] - 1500):i[-1] + 3000]
def asr(f):
    r = requests.post(API + '/v1/audio/transcriptions', files={'file': ('a.wav', open(f, 'rb'), 'audio/wav')}, data={'language': 'ar'}, timeout=300); return r.json().get('text', '') if r.ok else 'ERR ' + r.text[:200]
def score(a, b): return round(difflib.SequenceMatcher(None, norm(a), norm(b)).ratio(), 2)
def gen(name, k, seed, ref=None, instruct=None):
    f = os.path.join(R, f'{name}_{k}_{seed}.wav')
    if not os.path.exists(f):
        d = dict(text=T[k], language='ary', effect_preset='raw', seed=str(seed)); fl = None
        if ref: d['ref_text'] = ref[1]; fl = {'ref_audio': ('ref.wav', open(ref[0], 'rb'), 'audio/wav')}
        else: d['instruct'] = instruct
        r = requests.post(API + '/generate', data=d, files=fl, timeout=900); r.raise_for_status(); open(f, 'wb').write(r.content)
    t = asr(f); s = score(T[k], t); print(name, k, seed, s, t, flush=True); return f, s
def best(name, k, seeds, **kw):
    b = None
    for sd in seeds:
        c = gen(name, k, sd, **kw)
        if b is None or c[1] > b[1]: b = c
        if b[1] >= .93: break
    return b[0]
def out(name, x):
    k = min(1.2, max(1, len(x) / SR / 25)); t0 = os.path.join(R, 'in.wav')     # same pace for every voice: about 25 s, like the English opening
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.3f}', t0], input=x.tobytes(), check=True); x = rd(t0); print('speed', round(k, 2))
    a = np.abs(x); x = x * 10 ** (-17 / 20) / np.sqrt(np.mean(x[a > a.max() * .05] ** 2)); dst = os.path.join(H, name + '.mp3')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', dst], input=np.clip(x, -.95, .95).tobytes(), check=True)
    w = os.path.join(R, 'chk.wav'); subprocess.run([FF, '-y', '-v', 'error', '-i', dst, '-ar', '16000', w], check=True); t = asr(w)
    print('==', name, round(len(x) / SR, 1), 's', 'wpm', round(len(' '.join(T).split()) / (len(x) / SR) * 60), 'match', score(' '.join(T), t), t, flush=True)
def join(fs): return np.concatenate([p for f in fs for p in (trim(rd(f)), np.zeros(int(.38 * SR)))])
if __name__ == '__main__':
    s = open(sys.argv[1], encoding='utf-8').read()
    for n, key in (('1_russell', '79b2a85a'), ('2_russell_new_engine', 'e43ff56e'), ('3_arabic_voice', '29379d7f')):
        f = os.path.join(R, n + '.mp3')
        if not os.path.exists(f):
            u = re.search(r'https%3A%2F%2Fcms-toolkit[^)&"\\ ]*' + key + r'[^)&"\\ ]*', s).group(0); subprocess.run(['curl', '-sfL', '-o', f, urllib.parse.unquote(u)], check=True)
        out(n, trim(rd(f)))
    out('4_russell_voicestudio', join([best('clone', k, (7, 107, 207, 307), ref=REF_EN) for k in range(5)]))
    d0 = best('design', 0, (7, 107, 207, 307), instruct='male, middle-aged, low pitch')
    out('5_moroccan_voice', join([d0] + [best('design', k, (207,) if k == 2 else (7, 107, 207, 307), ref=(d0, T[0])) for k in range(1, 5)]))
