"""Darija voices for "Don't Stop for Her" from the user's local VoiceStudio (OmniVoice, 127.0.0.1:3900, POST /generate).
Language ary (Moroccan Arabic), effect_preset raw, one generation per line; every take read back with VoiceStudio's ASR.
HARU: clone of baby_monitor_darija/voice/n1.wav (same Haru as the earlier Darija videos).
BABA: voice design 'male, middle-aged, low pitch'. AICHA: voice design 'female, young adult, low pitch, whisper'.
    py gen_ary.py [name ...]   (seed = base + 100 per retry: py gen_ary.py n8=107)"""
import os, sys, json, re, difflib, subprocess
import requests, imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'ary'); os.makedirs(OUT, exist_ok=True)
API = 'http://127.0.0.1:3900'; FF = imageio_ffmpeg.get_ffmpeg_exe()
REF = os.path.join(HERE, '..', '..', 'baby_monitor_darija', 'voice', 'n1.wav')
REF_TEXT = 'الجهاز ديال البيبي شد شي حد كيغني. وأنا كنت بوحدي فالدار.'
LINES = dict(
    n1='تلات مرات، شي مرا لابسة البيض شيرات لينا فطريق خاوية. فالمرة التالتة، بابا وقف.',
    n2='كنا أنا و بابا فالأطوروت بالليل، طريق خاوية و مظلمة، غير ضو ديال الطوموبيل لي كاين.',
    n3='واحد شوية، بانت لينا مرا لابسة البيض، و كاتشير لينا نوقفو.',   # commas only: without them the start was swallowed
    n4='بابا ما وقفش. حتى واحد ما كايوقف تما.',
    n5='من بعد جوج كيلومترات، لقيناها تاني. نفس المرا. نفس الإشارة.',
    n6='ما وقفناش تاني.',
    n7='ومن بعد، المرة التالتة. بابا نقص السرعة. بغا يشوف وجهها.',
    n8='الضو وصل لرجليها. ماشي رجلين ديال بنادم. رجلين ديال جمل.',
    d1='عيشة قنديشة! راها عيشة قنديشة!',
    n9='ضرب الكسيراتور. بقينا غاديين، كنتنفسو بحال إلى كنا كنجريو.',
    n10='ومن بعد بابا ضحك. وأنا أخيرا تنفست.',
    n11='شي حاجة طاحت فوق الكابو. رجلين ديال جمل، فوق الحديد.',
    n12='وجهها لاصق فالجاج. عينيها عامرين بالدم. وضحكة واسعة كتر من فمها.',
    a1='شفتي رجليا.',
)
SEED = dict(n=7, d=11, a=23)
DESIGN = dict(d='male, middle-aged, low pitch', a='female, young adult, low pitch, whisper')


def norm(s): return re.sub(r'[^ء-ي]', '', s.replace('أ', 'ا').replace('إ', 'ا').replace('ى', 'ي').replace('ة', 'ه'))


def gen(name, seed):
    data = dict(text=LINES[name], language='ary', effect_preset='raw', seed=str(seed))
    files = {}
    if name[0] == 'n': data['ref_text'] = REF_TEXT; files['ref_audio'] = ('ref.wav', open(REF, 'rb'), 'audio/wav')
    else: data['instruct'] = DESIGN[name[0]]
    r = requests.post(API + '/generate', data=data, files=files or None, timeout=600); r.raise_for_status()
    raw = os.path.join(OUT, name + '.raw.wav'); open(raw, 'wb').write(r.content)
    dst = os.path.join(OUT, name + '.src.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-i', raw, '-ac', '1', '-ar', '48000', dst], check=True); os.remove(raw)
    with open(dst, 'rb') as f:
        a = requests.post(API + '/v1/audio/transcriptions', files={'file': (name + '.wav', f, 'audio/wav')}, data={'language': 'ar'}, timeout=300)
    txt = a.json().get('text', '') if a.ok else ''
    score = difflib.SequenceMatcher(None, norm(LINES[name]), norm(txt)).ratio()
    return dst, txt, score


if __name__ == '__main__':
    todo = sys.argv[1:] or list(LINES)
    log = json.load(open(os.path.join(OUT, 'log.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'log.json')) else {}
    for item in todo:
        name, _, s = item.partition('='); seed = int(s) if s else SEED[name[0]]
        dst, txt, score = gen(name, seed)
        log[name] = dict(seed=seed, asr=txt, score=round(score, 2))
        print(name, seed, round(score, 2), txt, flush=True)
    json.dump(log, open(os.path.join(OUT, 'log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
