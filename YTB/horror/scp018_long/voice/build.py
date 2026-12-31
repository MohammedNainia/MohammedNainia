"""SCP-018 long: cut the long takes back into parts, time the words, lay them out, preview.
    py build.py            -> en/parts/*.wav, en/raw_words.json, layout_en.json, words_en.json, preview_en.mp3
    py build.py --layout   -> layout + preview only (after changing gaps)
Narrator: Artlist "Russell - Dramatic British TV", picked by the user. Hale: "Lucan Rook"; Nadia: "Alexandra";
Owen: "Adam - Engaging" (their takes are the samples the user picked). New pacing rules: LONGS_LESSONS.md, "Tempo and
loudness reset": pauses inside a take 0.3 s at most, PARA 0.4, chapter card 1.7, holds only where a hit lands.
Every part is levelled to -17 LUFS-ish (speech rms), so post.py can place effects against one voice level."""
import os, sys, json, wave, subprocess, re, difflib
import numpy as np, imageio_ffmpeg
HERE = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000
LINES = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8')); TAKES = json.load(open(os.path.join(HERE, 'takes.json'), encoding='utf-8'))
D = os.path.join(HERE, 'en'); P = os.path.join(D, 'parts'); os.makedirs(P, exist_ok=True)
TXT = {l['id']: l['text'] for l in LINES}; CH = {l['id']: l['chapter'] for l in LINES}; CHARS = {l['id'] for l in LINES if l['speaker'] != 'narr'}
AIM, KMAX = 180, 1.14   # words a minute while talking: slow takes are sped up a little towards it, fast ones are left alone
FIRST, PARA, CHAPTER, TITLE, TAIL = 0.55, 0.4, 1.7, 1.7, 13.0
# holds: only where something happens in the picture and the sound
GAP = dict(c0p2=1.0, c0p3=0.45, c1p2=0.75, c1p3=1.0, c2p3=0.8, c2p5=1.1, c3p4=0.8, c4p3=1.1, c5p4=0.9, c5h1=0.3, c5n1=0.25, c5h2=0.25,
           c6p2=0.6, c6n1=0.35, c6p6=0.8, c6p7=0.7, c6p8=0.6, c6p9=1.2, c7o1=0.3, c7n1=0.25, c7n2=0.35, c7p5=0.8, c7p6=1.0, c7p7=1.1, c9p1=3.2)
SQ = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-40dB:stop_silence=0.3'
NUM = {'2':'two','4':'four','6':'six','8':'eight','10':'ten','14':'fourteen','16':'sixteen','50':'fifty','60':'sixty','90':'ninety','1':'one','3':'three'}


def rd(p, af): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def level(x): a = np.abs(x); s = x[a > a.max() * .05]; return x * 10 ** (-17 / 20) / np.sqrt(np.mean(s ** 2))
def save(p, x):
    w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -.98, .98) * 32767).astype(np.int16).tobytes()); w.close()
def dur(p): w = wave.open(p); return w.getnframes() / w.getframerate()
def norm(s): s = re.sub(r"[^a-z0-9]", '', s.lower()); return NUM.get(s, s)


def align(sw, ws, L):
    a = [norm(w) for w in sw]; b = [norm(w[0]) for w in ws]; T = [None] * len(sw)
    for k in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for j in range(k.size): T[k.a + j] = (ws[k.b + j][1], ws[k.b + j][2])
    miss = [sw[i] for i in range(len(sw)) if T[i] is None]; i = 0
    while i < len(sw):
        if T[i] is None:
            j = i
            while j < len(sw) and T[j] is None: j += 1
            t0 = T[i - 1][1] if i else 0.03; t1 = T[j][0] if j < len(sw) else L - .03; st = max(t1 - t0, .05) / (j - i)
            for k in range(i, j): T[k] = (t0 + (k - i) * st, t0 + (k - i + 1) * st)
            i = j
        else: i += 1
    return T, miss


def prep():
    from faster_whisper import WhisperModel
    M = WhisperModel('small.en', device='cpu', compute_type='int8'); W = {}
    jobs = [(t['id'], t['parts'], None) for t in TAKES] + [('t_' + sp, [l['id'] for l in LINES if l['speaker'] == sp], 1.0) for sp in ('hale', 'nadia', 'owen')]
    for tid, parts, k in jobs:
        f = os.path.join(D, tid + '.mp3')
        if not os.path.exists(f): print('NOT THERE', tid); continue
        if k is None:
            k = 1.0 if tid == 't_c6p6' else min(KMAX, max(1.0, AIM / (sum(len(TXT[p].split()) for p in parts) / (len(rd(f, SQ)) / SR) * 60)))   # c6p6 is the count
        x = level(rd(f, SQ + f',atempo={k:.3f}'))
        s, _ = M.transcribe(x[::3].astype(np.float32), word_timestamps=True, language='en', initial_prompt='S-C-P 018. Hale, Nadia and Owen.')
        ws = [[w.word.strip(), w.start, w.end] for g in s for w in g.words]
        sw = [(p, w) for p in parts for w in TXT[p].split()]
        T, miss = align([w for _, w in sw], ws, len(x) / SR)
        print(tid, f'x{k:.2f}', 'OK' if not miss else 'CHECK ' + ' '.join(miss), '| heard:' + ' '.join(w[0] for w in ws) if miss else '', '| wpm', round(len(sw) / (len(x) / SR) * 60))
        e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); cuts = [0]
        for i in range(1, len(sw)):
            if sw[i][0] != sw[i - 1][0]:                                 # cut at the quietest moment around the join
                a, b = int((T[i - 1][1] - .15) * SR), int((T[i][0] + .15) * SR); cuts.append(a + int(e[a:b].argmin()))
                print('   cut before', sw[i][0], round(cuts[-1] / SR, 2), 'level', round(20 * np.log10(e[cuts[-1]] + 1e-9)), 'dB')
        cuts.append(len(x))
        for p, a, b in zip(parts, cuts, cuts[1:]):
            y = x[a:b].copy(); q = np.abs(y) > 10 ** (-45 / 20); i0 = max(0, int(q.argmax()) - 1500); i1 = min(len(y), len(y) - int(q[::-1].argmax()) + 3000)
            y = y[i0:i1]; n = min(240, len(y)); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); save(os.path.join(P, p + '.wav'), y)
            o = (a + i0) / SR; W[p] = [[w, round(max(0, t0 - o), 3), round(min(len(y) / SR, t1 - o), 3)] for (pp, w), (t0, t1) in zip(sw, T) if pp == p]
    json.dump(W, open(os.path.join(D, 'raw_words.json'), 'w'), indent=0)


def layout():
    W = json.load(open(os.path.join(D, 'raw_words.json'))); lay, out, t, prev = [], [], FIRST, None
    for l in LINES:
        n = l['id']; f = os.path.join(P, n + '.wav')
        if not os.path.exists(f): continue
        if prev: t += GAP[n] if n in GAP else (TITLE if CH[prev] == 0 else CHAPTER) if CH[n] != CH[prev] else PARA
        t = round(t, 2); e = round(t + dur(f), 2); lay.append(dict(name=n, chapter=CH[n], start=t, end=e, offset=t, audio='parts/' + n))
        out += [[w, round(a + t, 2), round(b + t, 2), n in CHARS] for w, a, b in W[n]]; t, prev = e, n
    END = round(t + TAIL, 1)
    for c in range(9):
        L = [x for x in lay if x['chapter'] == c]
        if L: w = sum(len(TXT[x['name']].split()) for x in L); print(f"ch{c} {L[0]['start']:7.2f}-{L[-1]['end']:7.2f}  {w} words  {w / (L[-1]['end'] - L[0]['start']) * 60:.0f} wpm")
    tot = sum(len(TXT[x['name']].split()) for x in lay); print('OVERALL', tot, 'words', round(tot / t * 60), 'wpm to the last word; total', f'{int(END // 60)}:{END % 60:04.1f}')
    g = [b['start'] - a['end'] for a, b in zip(lay, lay[1:])]; print('gaps', round(sum(g), 1), 's; over 1 s:', sum(x > 1 for x in g))
    m = np.zeros(int(END * SR))
    for x in lay:
        w = wave.open(os.path.join(D, x['audio'] + '.wav')); y = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; i = int(x['start'] * SR); m[i:i + len(y)] += y
    lay.append(dict(name='END', chapter=None, start=END, end=END, offset=END))
    json.dump(lay, open(os.path.join(HERE, 'layout_en.json'), 'w'), indent=1); json.dump(out, open(os.path.join(HERE, 'words_en.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', os.path.join(HERE, 'preview_en.mp3')], input=m.tobytes(), check=True)


if __name__ == '__main__':
    if '--layout' not in sys.argv: prep()
    layout()
