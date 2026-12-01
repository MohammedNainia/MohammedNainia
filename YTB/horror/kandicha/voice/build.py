"""Both languages of "Don't Stop for Her": trim and speed the takes, time the words, lay the lines out.
  py build.py en    -> en/*.wav, en/raw_words.json (faster-whisper), layout_en.json, words_en.json
  py build.py ary   -> ary/*.wav (from VoiceStudio .src.wav), layout_ary.json, words_ary.json (script words spread per line)
EN: Haru Samara X at 1.33x (the whispered n8, n11, n12 at 1.45x, to stay under 55 s), Dad (Gravity) 1.1x, Aicha (Hushed) 1.0x. ARY: VoiceStudio takes, Haru 1.1x.
Each layout has the same named beats, so anim.py animates both from its own timing."""
import os, sys, json, wave, subprocess
import numpy as np, imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); FF = imageio_ffmpeg.get_ffmpeg_exe()
ORDER = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8', 'd1', 'n9', 'n10', 'n11', 'n12', 'a1']
GAP = dict(n3=0.5, n5=0.5, n6=0.3, n7=0.5, n8=0.4, d1=0.2, n9=0.3, n10=0.4, n11=0.8, n12=0.3, a1=0.4)
FIRST, TAIL = 0.3, 1.1
TXT = {}
for line in open(os.path.join(HERE, '..', 'script.txt'), encoding='utf-8'):
    p = line.split()
    if len(p) > 2 and p[0] in ORDER and p[1] in ('HARU', 'DAD', 'BABA', 'AICHA'):
        TXT.setdefault(p[0], []).append(line.split(p[1], 1)[1].strip())   # first = English, second = Darija
TRIM = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse')


def dur(p): w = wave.open(p); return w.getnframes() / w.getframerate()


def prep(lang):
    d = os.path.join(HERE, lang)
    for n in ORDER:
        src = os.path.join(d, n + ('.mp3' if lang == 'en' else '.src.wav'))
        tempo = {'en': dict(n=1.33, d=1.1, a=1.0), 'ary': dict(n=1.1, d=1.0, a=1.0)}[lang][n[0]]
        if lang == 'en' and n in ('n8', 'n11', 'n12'): tempo = 1.45        # the slow whispered lines
        subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-af', f'{TRIM},atempo={tempo}', '-ar', '48000', '-ac', '1',
                        os.path.join(d, n + '.wav')], check=True)
    if lang == 'en':
        from faster_whisper import WhisperModel
        m = WhisperModel('small.en', device='cpu', compute_type='int8'); out = {}
        for n in ORDER:
            pcm = subprocess.run([FF, '-v', 'error', '-i', os.path.join(d, n + '.wav'), '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                                 capture_output=True, check=True).stdout
            segs, _ = m.transcribe(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, word_timestamps=True, language='en')
            out[n] = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
            print(n, ' '.join(w[0] for w in out[n]))
        json.dump(out, open(os.path.join(d, 'raw_words.json'), 'w'), indent=0)


def layout(lang):
    d = os.path.join(HERE, lang); k = 0 if lang == 'en' else 1
    W = json.load(open(os.path.join(d, 'raw_words.json'))) if lang == 'en' else {}
    lay, out, t = [], [], FIRST
    for n in ORDER:
        t = round(t + GAP.get(n, 0.4 if n != 'n1' else 0.0), 2); L = dur(os.path.join(d, n + '.wav'))
        sw = TXT[n][k].split(); ws = W.get(n, [])
        if len(ws) == len(sw): ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
        else:
            a0, b0 = (ws[0][1], ws[-1][2]) if ws else (0.05, L - 0.05); stp = (b0 - a0) / len(sw)
            ws = [[w, a0 + i * stp, a0 + (i + 1) * stp] for i, w in enumerate(sw)]
            if lang == 'en': print('WORDS differ, spreading', n)
        e = round(t + L, 2)
        lay.append(dict(name=n, start=t, end=e, offset=t, audio=n))
        for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n[0] != 'n'])
        t = e
    END = round(t + TAIL, 1); lay.append(dict(name='END', start=END, end=END, offset=END))
    json.dump(lay, open(os.path.join(HERE, f'layout_{lang}.json'), 'w'), indent=1)
    json.dump(out, open(os.path.join(HERE, f'words_{lang}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(lang, ' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))


if __name__ == '__main__':
    for lang in sys.argv[1:] or ['en', 'ary']:
        if '--layout' not in sys.argv: prep(lang)
        layout(lang)
