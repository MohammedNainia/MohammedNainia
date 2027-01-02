"""The Chief and the ten counting voices, designed in VoiceStudio (must be open): py others.py -> takes/*.wav, others.json. Best of several seeds by how well the words are understood."""
import os, sys, json, requests
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M
T = os.path.join(H, 'takes'); SEED = 'كنخدم هنا هادي عامين. كل صباح كنشربو أتاي، وكنهضرو شوية على ولادنا.'
V = {'chief': ('female, middle-aged, moderate pitch', {'c1': 'حتى واحد ما يتحرك! حسبو!', 'c2': 'شكون؟ شكون قال حضاش؟'}),
     'n1': ('male, middle-aged, low pitch', {'n1': 'واحد.'}), 'n2': ('female, young adult, high pitch', {'n2': 'جوج.'}), 'n3': ('male, young adult, moderate pitch', {'n3': 'تلاتة.'}),
     'n4': ('male, elderly, low pitch', {'n4': 'ربعة.'}), 'n5': ('female, elderly, moderate pitch', {'n5': 'خمسة.'}), 'n6': ('male, young adult, high pitch', {'n6': 'ستة.'}),
     'n7': ('female, young adult, moderate pitch', {'n7': 'سبعة.'}), 'n8': ('male, middle-aged, moderate pitch', {'n8': 'تمنية.'}), 'n9': ('female, middle-aged, low pitch', {'n9': 'تسعود.'}), 'n10': ('male, elderly, moderate pitch', {'n10': 'عشرة.'})}
def gen(name, text, seed, ref=None, instruct=None):
    f = os.path.join(T, f'{name}_{seed}.wav')
    if not os.path.exists(f):
        d = dict(text=text, language='ary', effect_preset='raw', seed=str(seed)); fl = None
        if ref: d['ref_text'] = SEED; fl = {'ref_audio': ('r.wav', open(ref, 'rb'), 'audio/wav')}
        else: d['instruct'] = instruct
        r = requests.post(M.API + '/generate', data=d, files=fl, timeout=900)
        if not r.ok: print(name, r.text[:300]); r.raise_for_status()
        open(f, 'wb').write(r.content)
    t = M.asr(f); s = M.score(text, t); print(name, seed, s, round(len(M.trim(M.rd(f))) / M.SR, 2), t, flush=True); return f, s
def best(name, text, n, **k):
    b = None
    for sd in [7 + 100 * i for i in range(n)]:
        c = gen(name, text, sd, **k)
        if b is None or c[1] > b[1]: b = c
        if b[1] >= .97: break
    return b
if __name__ == '__main__':
    out = {}
    for v, (ins, L) in V.items():
        s = best(v + '_seed', SEED, 3, instruct=ins)[0]
        for k, t in L.items(): out[k] = os.path.basename(best(k, t, 8, ref=s)[0])
    json.dump(out, open(os.path.join(H, 'others.json'), 'w'), indent=1); print(out)
