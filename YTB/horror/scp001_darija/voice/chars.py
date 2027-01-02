"""Yassine (young man), the radio (older man) and the giant's voice, made in VoiceStudio (Moroccan Arabic). VoiceStudio must be open.
Two voice options each for Yassine and the radio: py chars.py"""
import os, sys, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M, requests
M.R = os.path.join(H, 'takes')
L = {'r1': 'إلا تحرك، عيط لينا.', 'y1': 'وإلا ما تحركش؟', 'r2': 'عمرو ما تحرك.', 'v1': 'نسى.', 'v2': 'هرب.'}
SEED = {'y': 'سميتي ياسين. كنخدم هنا بوحدي، وكل ليلة كنشوف فالمنظار.', 'r': 'هنا المركز. واش كتسمعني؟ عاود ليا شنو شفتي.', 'v': 'نسى كلشي. رجع منين جيتي. وما تعاودش ترجع لهنا.'}
OPT = {'yA': 'male, young adult, moderate pitch', 'yB': 'male, young adult, low pitch', 'rA': 'male, middle-aged, low pitch', 'rB': 'male, elderly, low pitch', 'v': 'male, middle-aged, very low pitch'}
def gen(name, text, seed, ref=None, instruct=None):
    f = os.path.join(M.R, f'{name}_{seed}.wav')
    if not os.path.exists(f):
        d = dict(text=text, language='ary', effect_preset='raw', seed=str(seed)); fl = None
        if ref: d['ref_text'] = ref[1]; fl = {'ref_audio': ('r.wav', open(ref[0], 'rb'), 'audio/wav')}
        else: d['instruct'] = instruct
        r = requests.post(M.API + '/generate', data=d, files=fl, timeout=900)
        if not r.ok: print(name, r.status_code, r.text[:300]); r.raise_for_status()
        open(f, 'wb').write(r.content)
    t = M.asr(f); s = M.score(text, t); print(name, seed, s, t, flush=True); return f, s
def best(name, text, **k):
    b = None
    for sd in (7, 107, 207, 307, 407):
        c = gen(name, text, sd, **k)
        if b is None or c[1] > b[1]: b = c
        if b[1] >= .95: break
    return b[0]
import json
out = {}
for o, ins in OPT.items():
    s = best(o + '_seed', SEED[o[0]], instruct=ins); out[o] = {'seed': os.path.basename(s)}
    for k, t in L.items():
        if k[0] == o[0]: out[o][k] = os.path.basename(best(f'{o}_{k}', t, ref=(s, SEED[o[0]])))
json.dump(out, open(os.path.join(H, 'chars.json'), 'w'), indent=1); print(out)
