"""The other voices, designed in VoiceStudio (must be open): py others.py -> takes/*.wav, others.json. Best of several seeds by how well the words are understood."""
import os, sys, json, requests
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M
T = os.path.join(H, 'takes'); S2 = os.path.join(H, '..', '..', 'scp002_darija', 'voice', 'takes')
V = {'mom': ('female, elderly, low pitch', 'سميتي فاطمة. كل صباح كنوض بكري، وكنوجد الفطور لوليداتي.', {'m1': 'وليدي... بردتي؟', 'm2': 'ما تحيدش يدك. قربت نكمل.'}),
     'kid': ('female, child, high pitch', 'سميتي سلمى. كنمشي للمدرسة كل صباح، وكنلعب مع صحاباتي.', {'k1': 'بابا... علاش يدك باردة؟'}),
     'boss': (None, 'سميتي سعيد. كنخدم هنا مع حمزة، وكل ليلة كنوقفو قدام الباب.', {'r1': 'عادل! الضو رجع. حيد يدك.'})}
def gen(name, text, seed, ref=None, rt=None, instruct=None):
    f = os.path.join(T, f'{name}_{seed}.wav')
    if not os.path.exists(f):
        d = dict(text=text, language='ary', effect_preset='raw', seed=str(seed)); fl = None
        if ref: d['ref_text'] = rt; fl = {'ref_audio': ('r.wav', open(ref, 'rb'), 'audio/wav')}
        else: d['instruct'] = instruct
        r = requests.post(M.API + '/generate', data=d, files=fl, timeout=900)
        if not r.ok: print(name, r.text[:400]); r.raise_for_status()
        open(f, 'wb').write(r.content)
    t = M.asr(f); s = M.score(text, t); print(name, seed, s, round(len(M.trim(M.rd(f))) / M.SR, 2), t, flush=True); return f, s
def best(name, text, n=5, **k):
    b = None
    for sd in [7 + 100 * i for i in range(n)]:
        c = gen(name, text, sd, **k)
        if b is None or c[1] > b[1]: b = c
        if b[1] >= .97: break
    return b
if __name__ == '__main__':
    out = {}
    for v, (ins, seed, L) in V.items():
        s = best(v + '_seed', seed, instruct=ins)[0] if ins else os.path.join(S2, 'B_seed_207.wav')
        for k, t in L.items(): out[k] = os.path.basename(best(k, t, 8, ref=s, rt=seed)[0])
    json.dump(out, open(os.path.join(H, 'others.json'), 'w'), indent=1); print(out)
