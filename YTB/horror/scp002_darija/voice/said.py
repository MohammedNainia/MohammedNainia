"""Said, two voice options, made in VoiceStudio (must be open): py said.py -> takes/*.wav, said.json"""
import os, sys, json, requests
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M
T = os.path.join(H, 'takes')
L = {'s1': 'حمزة! فين نتا؟', 's2': 'حمزة... أنا برا.', 's3': 'نتا طلقتي من يدي قدام الباب.', 's4': 'فالصباح، حليت الباب. حمزة ما كاينش.', 's5': 'ولكن فالبيت، كاين واحد الراديو جديد.'}
SEED = 'سميتي سعيد. كنخدم هنا مع حمزة، وكل ليلة كنوقفو قدام الباب.'
OPT = {'A': 'male, young adult, moderate pitch', 'B': 'male, middle-aged, moderate pitch'}
def gen(name, text, seed, ref=None, instruct=None):
    f = os.path.join(T, f'{name}_{seed}.wav')
    if not os.path.exists(f):
        d = dict(text=text, language='ary', effect_preset='raw', seed=str(seed)); fl = None
        if ref: d['ref_text'] = SEED; fl = {'ref_audio': ('r.wav', open(ref, 'rb'), 'audio/wav')}
        else: d['instruct'] = instruct
        r = requests.post(M.API + '/generate', data=d, files=fl, timeout=900); r.raise_for_status(); open(f, 'wb').write(r.content)
    t = M.asr(f); s = M.score(text, t); print(name, seed, s, round(len(M.trim(M.rd(f))) / M.SR, 2), t, flush=True); return f, s
def best(name, text, **k):
    b = None
    for sd in (7, 107, 207, 307, 407):
        c = gen(name, text, sd, **k)
        if b is None or c[1] > b[1]: b = c
        if b[1] >= .95: break
    return b
out = {}
for o, ins in OPT.items():
    s = best(o + '_seed', SEED, instruct=ins)[0]; out[o] = {'seed': os.path.basename(s)}
    for k, t in L.items(): out[o][k] = os.path.basename(best(f'{o}_{k}', t, ref=s)[0])
json.dump(out, open(os.path.join(H, 'said.json'), 'w'), indent=1); print(out)
