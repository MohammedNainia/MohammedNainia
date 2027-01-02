"""Giant's one-word lines again: 'nsa' must end in a clear A (F1 high), 'hrab' must keep its H. Several spellings and seeds; prints ASR and the last vowel's formants."""
import os, sys, numpy as np, requests
import fetch as F
M = F.M; M.R = os.path.join(F.H, 'takes')
REF = (os.path.join(M.R, 'v_seed_207.wav'), 'نسى كلشي. رجع منين جيتي. وما تعاودش ترجع لهنا.')
def formants(x):
    "F1, F2 of the loudest vowel in the last 60% of the word, at 10 kHz"
    y = np.interp(np.arange(0, len(x), M.SR / 10000), np.arange(len(x)), x); w = 300; o = []
    e = [np.sum(y[i:i + w] ** 2) for i in range(0, len(y) - w, 50)]; k0 = int(len(e) * .4); k = k0 + int(np.argmax(e[k0:]))
    for j in (k - 1, k, k + 1):
        s = y[max(0, j * 50):max(0, j * 50) + w]; s = np.append(s[0], s[1:] - .97 * s[:-1]) * np.hamming(len(s)); r = np.correlate(s, s, 'full')[len(s) - 1:len(s) + 12]
        R = np.array([[r[abs(a - b)] for b in range(12)] for a in range(12)]) + np.eye(12) * 1e-9 * r[0]; a = np.linalg.solve(R, r[1:13])
        rt = [z for z in np.roots(np.append(1, -a)) if z.imag > 0]; f = sorted((np.angle(z) * 10000 / 2 / np.pi) for z in rt if -np.log(abs(z)) * 10000 / np.pi < 500 and np.angle(z) * 10000 / 2 / np.pi > 200); o.append(f[:2] if len(f) > 1 else [0, 0])
    return np.median(np.array(o), 0).round()
if __name__ == '__main__':
    print('old', formants(M.trim(M.rd(os.path.join(M.R, 'v_v1_7.wav')))))
    for tag, t in (('nsaA', 'نْسا.'), ('nsaB', 'نسا.'), ('nsaC', 'نْسَا، نْسَا.'), ('hrabA', 'هْرَبْ.'), ('hrabB', 'هرب، هرب.')):
        for sd in (7, 107, 207, 307):
            f = os.path.join(M.R, f'{tag}_{sd}.wav')
            if not os.path.exists(f):
                r = requests.post(M.API + '/generate', data=dict(text=t, language='ary', effect_preset='raw', seed=str(sd), ref_text=REF[1]), files={'ref_audio': ('r.wav', open(REF[0], 'rb'), 'audio/wav')}, timeout=900); r.raise_for_status(); open(f, 'wb').write(r.content)
            x = M.trim(M.rd(f)); print(tag, sd, round(len(x) / M.SR, 2), M.asr(f), formants(x), flush=True)
