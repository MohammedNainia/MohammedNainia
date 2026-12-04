"""Never Think of a Lock (SCP-005): trim and speed Haru's takes, time the words, lay out, preview.
  py build.py            -> en/*.wav, en/raw_words.json (faster-whisper), layout_en.json, words_en.json, preview_en.mp3
  py build.py --layout   -> layout + preview only (after changing GAP or TEMPO)
Haru: Samara X, every line.
His words carry the 4th field True in words_en.json, so post.py captions them pink italic."""
import os, sys, json, wave, subprocess
import numpy as np, imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe()
ORDER = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8', 'n9', 'n10']
GUARD = set()
GAP = dict(n2=0.3, n3=0.3, n4=0.3, n5=0.4, n6=0.5, n7=0.7, n8=0.5, n9=0.5, n10=1.0)
TEMPO = dict(n1=1.45, n2=1.4, n3=1.35, n4=1.35, n5=1.25, n6=1.05, n7=1.25, n8=1.15, n9=1.05, n10=1.0)
FIRST, TAIL = 0.6, 5.2      # FIRST: the file; TAIL: the dots, black, the shot, the key in the grass, the RULE card
TXT = {}
for line in open(os.path.join(HERE, '..', 'script.txt'), encoding='utf-8'):
    p = line.split()
    if len(p) > 2 and p[0] in ORDER and p[1] in ('HARU',):
        t = line.split(p[1], 1)[1].strip()
        if t.startswith('['): t = t.split(']', 1)[1].strip()
        TXT[p[0]] = t
TRIM = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse')
# the copy: her own voice, a hair up, a faint detuned double, dry and close
GFX = (f'[0]{TRIM},aresample=48000,asplit[a][b];'
       '[a]asetrate=48000*1.025,aresample=48000,atempo=1.08[hi];'
       '[b]asetrate=48000*1.05,aresample=48000,atempo=1.05,volume=0.3,adelay=12|12[lo];'
       '[hi][lo]amix=inputs=2:normalize=0,highpass=f=140,apad=pad_dur=0.2,loudnorm=I=-16:TP=-1.5')
D = os.path.join(HERE, 'en')


def dur(p): w = wave.open(p); return w.getnframes() / w.getframerate()


def prep():
    for n in ORDER:
        src, dst = os.path.join(D, n + '.mp3'), os.path.join(D, n + '.wav')
        if n in GUARD:
            subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-filter_complex', GFX, '-ar', '48000', '-ac', '1', dst], check=True)
        else:
            subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-af', f'{TRIM},atempo={TEMPO[n]}',
                            '-ar', '48000', '-ac', '1', dst], check=True)
    from faster_whisper import WhisperModel
    m = WhisperModel('small.en', device='cpu', compute_type='int8'); out = {}
    for n in ORDER:
        pcm = subprocess.run([FF, '-v', 'error', '-i', os.path.join(D, n + '.wav'), '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                             capture_output=True, check=True).stdout
        segs, _ = m.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, word_timestamps=True, language='en')
        out[n] = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
        print(n, ' '.join(w[0] for w in out[n]))
    json.dump(out, open(os.path.join(D, 'raw_words.json'), 'w'), indent=0)


def layout():
    W = json.load(open(os.path.join(D, 'raw_words.json')))
    lay, out, t = [], [], FIRST
    for n in ORDER:
        t = round(t + GAP.get(n, 0.0), 2); L = dur(os.path.join(D, n + '.wav'))
        sw = TXT[n].replace('-', '- ').split(); ws = W.get(n, [])          # 'SCP-005' is two spoken words: time the halves, then rejoin
        if len(ws) == len(sw):
            ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]; j = 0
            while j < len(ws) - 1:
                if ws[j][0].endswith('-'): ws[j] = [ws[j][0] + ws[j + 1][0], ws[j][1], ws[j + 1][2]]; del ws[j + 1]
                else: j += 1
        else:
            a0, b0 = (ws[0][1], ws[-1][2]) if ws else (0.05, min(L - 0.05, 0.9)); stp = (b0 - a0) / len(sw)
            ws = [[w, a0 + i * stp, a0 + (i + 1) * stp] for i, w in enumerate(sw)]
            print('WORDS differ, spreading', n)
        e = round(t + L, 2)
        lay.append(dict(name=n, start=t, end=e, offset=t, audio=n))
        for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n in GUARD])
        t = e
    END = round(t + TAIL, 1); lay.append(dict(name='END', start=END, end=END, offset=END))
    json.dump(lay, open(os.path.join(HERE, 'layout_en.json'), 'w'), indent=1)
    json.dump(out, open(os.path.join(HERE, 'words_en.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay)); print('TOTAL', END, 's')
    ins, fl = [], []
    for i, l in enumerate(lay[:-1]):
        ins += ['-i', os.path.join(D, l['audio'] + '.wav')]; ms = int(l['start'] * 1000)
        fl.append(f'[{i}]adelay={ms}|{ms}[a{i}]')
    k = len(lay) - 1
    fc = ';'.join(fl) + ';' + ''.join(f'[a{i}]' for i in range(k)) + f'amix=inputs={k}:normalize=0,apad=whole_dur={END}'
    subprocess.run([FF, '-y', '-v', 'error', *ins, '-filter_complex', fc, '-b:a', '160k',
                    os.path.join(HERE, 'preview_en.mp3')], check=True)


if __name__ == '__main__':
    if '--layout' not in sys.argv: prep()
    layout()
