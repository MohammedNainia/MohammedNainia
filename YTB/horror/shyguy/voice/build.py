"""Don't Look at Its Face (SCP-096): trim and speed Haru's takes, time the words, lay the lines out, write a voice-only preview.
  py build.py            -> en/*.wav, en/raw_words.json (faster-whisper), layout_en.json, words_en.json, preview_en.mp3
  py build.py --layout   -> layout + preview only (after changing GAP or TEMPO)
Haru Samara X at TEMPO; the gaps leave room for the far screams, the silence and the breath on the glass."""
import os, sys, json, wave, subprocess
import numpy as np, imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe()
ORDER = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8', 'n9', 'n10', 'n11']
GAP = dict(n2=0.3, n3=0.3, n4=0.7, n5=0.5, n6=0.5, n7=0.4, n8=0.5, n9=1.1, n10=1.0, n11=0.3)
TEMPO = dict(n1=1.35, n2=1.35, n3=1.35, n4=1.3, n5=1.35, n6=1.35, n7=1.3, n8=1.1, n9=1.1, n10=1.15, n11=1.1)
FIRST, TAIL = 0.3, 1.8      # TAIL: its face, the scream, black
TXT = {}
for line in open(os.path.join(HERE, '..', 'script.txt'), encoding='utf-8'):
    p = line.split()
    if len(p) > 2 and p[0] in ORDER and p[1] == 'HARU': TXT[p[0]] = line.split('HARU', 1)[1].strip()
TRIM = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse')
D = os.path.join(HERE, 'en')


def dur(p): w = wave.open(p); return w.getnframes() / w.getframerate()


def prep():
    for n in ORDER:
        subprocess.run([FF, '-y', '-v', 'error', '-i', os.path.join(D, n + '.mp3'), '-af', f'{TRIM},atempo={TEMPO[n]}',
                        '-ar', '48000', '-ac', '1', os.path.join(D, n + '.wav')], check=True)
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
        sw = TXT[n].split(); ws = W.get(n, [])
        if len(ws) == len(sw): ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
        else:
            a0, b0 = (ws[0][1], ws[-1][2]) if ws else (0.05, L - 0.05); stp = (b0 - a0) / len(sw)
            ws = [[w, a0 + i * stp, a0 + (i + 1) * stp] for i, w in enumerate(sw)]
            print('WORDS differ, spreading', n)
        e = round(t + L, 2)
        lay.append(dict(name=n, start=t, end=e, offset=t, audio=n))
        for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), False])
        t = e
    END = round(t + TAIL, 1); lay.append(dict(name='END', start=END, end=END, offset=END))
    json.dump(lay, open(os.path.join(HERE, 'layout_en.json'), 'w'), indent=1)
    json.dump(out, open(os.path.join(HERE, 'words_en.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay)); print('TOTAL', END, 's')
    # voice-only preview: every line at its place, silence between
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
