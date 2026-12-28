"""SCP-016 long-form: trim the narrator's takes, time the words, lay them out by chapter, preview.
    py build.py            -> en/*.wav, en/raw_words.json (faster-whisper), layout_en.json, words_en.json, preview_en.mp3
    py build.py --layout   -> layout + preview only (after changing gaps)
    (a tempo or squeeze change needs the full run: it re-makes the wavs)
Narrator: Artlist "Spuds Oxley - Grandpa". Nora: Jessa. Soldier: James (c6s1 wall speaker, c7s1 gas mask). Girl: Cupcake.
The user left the choice of the three to us. Nora's and the soldier's takes are cut from one read each (en/c6n1, c6n2, c7n1 from
one file at 0-3.2, 3.7-10.2, 10.75-end; c6s1, c7s1 from another at 0-6.1, 6.6-end). Their words carry True in words_en.json.
c0p2.mp3 is the first sentence of its take (the take goes on: "Gills, like a fish."), cut at 2.2 s: clearer "gills".
Takes come from lines.json (py lines.py). Chapter 9 is the end-screen tail: RULE card in the gap before it, 13 s hold after.

TEMPO PLAN (LONGS_LESSONS.md, "Narration tempo"): faster facts, slow reveals.
  cold open   COLD 1.2,  pauses inside a take cut to 0.3 s     (~160 wpm)
  facts       TEMPO 1.05, pauses inside a take cut to 0.35 s, PARA 0.7 s   (~150-165 wpm while talking)
  reveals     REVEAL takes at 1.0, pauses kept, longer GAPs before the big lines"""
import os, sys, json, wave, subprocess, re
import numpy as np, imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe()
LINES = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
ORDER = [l['id'] for l in LINES]; TXT = {l['id']: l['text'] for l in LINES}; CH = {l['id']: l['chapter'] for l in LINES}
REYES = {l['id'] for l in LINES if l['speaker'] != 'narr'}   # character takes (variable name kept from episode 8)
REVEAL = {'c2p3', 'c3p6', 'c4p6', 'c4p11', 'c5p7', 'c6p6', 'c6p7', 'c7p1', 'c7p3', 'c7p5', 'c7p6', 'c7p7', 'c7p8', 'c7p9', 'c8p2'}
TEMPO = 1.05
FIRST = 1.2          # the water closes over his face (threat in the first shot)
PARA = 0.7           # between two takes in one chapter (a new picture)
CHAPTER = 3.5        # between chapters: the chapter card
TITLE = 2.6          # after the cold open: the 2 s title card
TAIL = 13.0          # after 'The next file is already open.': the end screen boxes
GAP = dict(c0p2=0.9, c1p5=0.9, c1p8=1.1, c2p3=1.0, c3p6=1.1, c4p4=1.1, c4p6=1.5, c4p7=1.0, c4p10=1.0, c4p11=1.5, c4p12=1.1,
           c5p2=1.0, c5p4=1.2, c5p7=1.8, c6n1=0.9, c6s1=1.2, c6p4=1.2, c6p6=1.3, c6p7=1.3, c6n2=1.1, c7s1=1.1, c7p3=1.1, c7p5=1.4,
           c7p6=1.2, c7p7=2.2, c7p8=1.5, c7p9=1.6, c7g1=1.1, c7n1=1.3, c8p2=1.3, c9p1=5.0)   # c7p7: the answer; c9p1: black + RULE 016 card
RTEMPO = 1.0
COLD = 1.2
CUT = dict()
SQ = lambda s: f'silenceremove=stop_periods=-1:stop_duration={s}:stop_threshold=-42dB:stop_silence={s},'
SQUEEZE, BODYSQ = SQ(0.3), SQ(0.35)
RADIO = 'highpass=f=350,lowpass=f=3000,acompressor=threshold=-20dB:ratio=4,volume=1.3'   # wall speaker / gas mask
LIM = 'alimiter=limit=0.85:level=disabled'
# levels: the narrator's takes sit at -17 LUFS, the characters just under him, the whisper (c6n2) lowest
FX = dict(c6s1=RADIO + ',volume=6dB,' + LIM, c7s1='highpass=f=250,lowpass=f=2600,volume=8.5dB,' + LIM, c6n1='volume=9dB,' + LIM,
          c6n2='volume=10.5dB,' + LIM, c7n1='volume=4.5dB,' + LIM, c7g1='volume=-4dB')
TRIM = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse')
D =os.path.join(HERE, 'en')


def dur(p): w = wave.open(p); return w.getnframes() / w.getframerate()


def norm(s): return re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' '))


def prep():
    for n in ORDER:
        subprocess.run([FF, '-y', '-v', 'error', '-i', os.path.join(D, n + '.mp3'), '-af', f'aresample=48000,' + (SQUEEZE if CH[n] == 0 else '' if (n in REYES or n in REVEAL) else BODYSQ) + f'{TRIM},atempo={RTEMPO if n in REYES else COLD if CH[n] == 0 else 1.0 if n in REVEAL else TEMPO}' + (',' + FX[n] if n in FX else '') + (f',atrim=end={CUT[n]},afade=t=out:st={CUT[n]-0.12}:d=0.12' if n in CUT else ''),
                        '-ar', '48000', '-ac', '1', os.path.join(D, n + '.wav')], check=True)
    from faster_whisper import WhisperModel
    m = WhisperModel('small.en', device='cpu', compute_type='int8'); out = {}
    for n in ORDER:
        pcm = subprocess.run([FF, '-v', 'error', '-i', os.path.join(D, n + '.wav'), '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                             capture_output=True, check=True).stdout
        segs, _ = m.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, word_timestamps=True, language='en')
        out[n] = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
        heard = ' '.join(w[0] for w in out[n])
        print(n, 'OK' if norm(heard).split() == norm(TXT[n]).split() else 'CHECK', '|', heard)
    json.dump(out, open(os.path.join(D, 'raw_words.json'), 'w'), indent=0)


def align(sw, ws, L):
    """script words sw get times from whisper words ws: matched words keep whisper's times; words whisper missed or
    split differently (PREPARE, 'Kane', 'SCP -001') share the time between their matched neighbours."""
    import difflib
    a = [norm(w).replace(' ', '') for w in sw]; b = [norm(w[0]).replace(' ', '') for w in ws]
    T = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size): T[blk.a + k] = (ws[blk.b + k][1], ws[blk.b + k][2])
    i = 0
    while i < len(sw):
        if T[i] is None:
            j = i
            while j < len(sw) and T[j] is None: j += 1
            t0 = T[i - 1][1] if i > 0 else 0.05
            t1 = T[j][0] if j < len(sw) else L - 0.05
            stp = max(t1 - t0, 0.05) / (j - i)
            for k in range(i, j): T[k] = (t0 + (k - i) * stp, t0 + (k - i + 1) * stp)
            i = j
        else: i += 1
    return [[w, a_, b_] for w, (a_, b_) in zip(sw, T)]


def layout():
    W = json.load(open(os.path.join(D, 'raw_words.json')))
    lay, out, t, prev = [], [], FIRST, None
    for n in ORDER:
        if prev is not None:
            t += GAP[n] if n in GAP else TITLE if (CH[prev] == 0 and CH[n] != 0) else (CHAPTER if CH[n] != CH[prev] else PARA)
        t = round(t, 2); L = dur(os.path.join(D, n + '.wav'))
        ws = align(TXT[n].split(), W.get(n, []), L)
        e = round(t + L, 2)
        lay.append(dict(name=n, chapter=CH[n], start=t, end=e, offset=t, audio=n))
        for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n in REYES])
        t, prev = e, n
    END = round(t + TAIL, 1); lay.append(dict(name='END', chapter=None, start=END, end=END, offset=END))
    json.dump(lay, open(os.path.join(HERE, 'layout_en.json'), 'w'), indent=1)
    json.dump(out, open(os.path.join(HERE, 'words_en.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for l in lay: print(f"{l['name']:6} ch{l['chapter']}  {l['start']:7.2f} - {l['end']:7.2f}")
    print('TOTAL', END, 's =', f'{int(END // 60)}:{END % 60:04.1f}')
    ins, fl = [], []
    for i, l in enumerate(lay[:-1]):
        ins += ['-i', os.path.join(D, l['audio'] + '.wav')]; ms = int(l['start'] * 1000)
        fl.append(f'[{i}]adelay={ms}|{ms}[a{i}]')
    k = len(lay) - 1
    fc = ';'.join(fl) + ';' + ''.join(f'[a{i}]' for i in range(k)) + f'amix=inputs={k}:normalize=0,apad=whole_dur={END}'
    subprocess.run([FF, '-y', '-v', 'error', *ins, '-filter_complex', fc, '-b:a', '128k',
                    os.path.join(HERE, 'preview_en.mp3')], check=True)


if __name__ == '__main__':
    if '--layout' not in sys.argv: prep()
    layout()
