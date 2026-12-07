"""SCP-002 teaser Short (9:16, 1080x1920, under 55 s): the best beats of the long episode, re-rendered vertical from the
episode's own shots (sharp, from the 2x sprites), with the episode's own mix, word captions, and a closing card that sends
viewers to the full episode. New voice: only the closing line (Artlist, Spuds Oxley - Grandpa, cta_en.mp3).
    py teaser.py --frames 1,9,20   ->  check/teaser_<t>.png
    py teaser.py                   ->  ../scp002_teaser_1080x1920.mp4 (+ _small)"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, 'art'))
import anim
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; FPS = 24

# ---------------------------------------------------------------- the animator, turned vertical
W, H = 1080, 1920; ZMIN = H / 1080                                   # the world is 1920x1080: fill the height
anim.W, anim.H = W, H
anim.YY, anim.XX = [m.astype(np.float32) for m in np.mgrid[0:H, 0:W]]
anim.BLACK = np.zeros((H, W, 3), np.float32) + 3; anim.WHITE = np.zeros((H, W, 3), np.float32) + 250; anim.VIG = {}


def clamp(cam):
    cx, cy, z = cam; z = max(z, ZMIN); hw, hh = W / 2 / z, H / 2 / z
    return (min(max(cx, hw), 1920 - hw), min(max(cy, hh), 1080 - hh), z)


anim.clamp = clamp

# ---------------------------------------------------------------- the cut: (from, to) on the episode's timeline
SEGS = [(1.6, 5.6),          # the hatch; "There is a room inside a lump of flesh."
        (6.5, 10.95),        # "It has a lamp, a rug, a television and a chair."
        (16.7, 21.9),        # "Seven people have walked into that room. None of them walked out." 1..7, STILL MISSING
        (22.8, 26.8),        # "But the room got bigger, and it got more comfortable." the eye opens
        (164.2, 169.5),      # "The chair is carved bone. The rug is woven hair."
        (176.7, 182.5),      # "Each one has its own DNA. Different DNA. Belonging to different people." NO MATCH
        (228.9, 233.5),      # "It does not want meat. It wants guests."
        (358.8, 366.4),      # "Somewhere inside, there is a window. And nobody knows whose view it is."
        (366.3, 369.8)]      # RULE 002
CTA = 4.2                                                             # the closing card
STARTS = list(np.cumsum([0] + [b - a for a, b in SEGS]))
T_RULE, T_CTA = STARTS[-2], STARTS[-1]; DUR = T_CTA + CTA


def to_long(t):
    k = max(i for i in range(len(SEGS)) if STARTS[i] <= t + 1e-9)
    return SEGS[k][0] + (t - STARTS[k])


# ---------------------------------------------------------------- captions: the episode's own word timings, moved onto the cut
WORDS = json.load(open(os.path.join(ROOT, 'voice', 'words_en.json'), encoding='utf-8'))
TW = []
for k, (a, b) in enumerate(SEGS[:-1]):
    TW += [(w, STARTS[k] + s - a, STARTS[k] + e - a) for w, s, e, *_ in WORDS if a <= s and e <= b + 0.05]
CHUNKS, i = [], 0
while i < len(TW):
    n = min(3, len(TW) - i) if len(TW) - i != 4 else 2
    for j in range(n - 1):
        if TW[i + j][0][-1:] in ',.?!:': n = j + 1; break
    CHUNKS.append(TW[i:i + n]); i += n
HOOK = ['7 people walked in.', 'None walked out.']; HOOK_END = STARTS[1] + 0.1
f_cap = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 70); f_hook = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 76)
FI = 'C:/Windows/Fonts/impact.ttf'
THUMB = Image.open(os.path.join(ROOT, 'thumb_en_1280x720.jpg')).convert('RGB').resize((960, 540), Image.LANCZOS)


def cta(t):
    u = t - T_CTA; k = min(1.0, u / 0.4)
    bg = anim.img(anim.room(369.0 + u, (790, 450, 2.2), eye='open', faces=1.0) * 0.22)
    im = bg.convert('RGB'); d = ImageDraw.Draw(im)
    d.text((W // 2, 420), 'WATCH THE', font=ImageFont.truetype(FI, 120), fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0), anchor='mm')
    d.text((W // 2, 560), 'FULL EPISODE', font=ImageFont.truetype(FI, 150), fill=(225, 28, 30), stroke_width=8, stroke_fill=(0, 0, 0), anchor='mm')
    s = 0.92 + 0.08 * k; th = THUMB.resize((int(960 * s), int(540 * s)))
    d.rectangle((W // 2 - th.width // 2 - 8, 980 - th.height // 2 - 8, W // 2 + th.width // 2 + 8, 980 + th.height // 2 + 8), fill=(236, 230, 216))
    im.paste(th, (W // 2 - th.width // 2, 980 - th.height // 2))
    d.text((W // 2, 1420), 'on @harutheunfortunate', font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 64), fill=(255, 255, 255),
           stroke_width=6, stroke_fill=(0, 0, 0), anchor='mm')
    if u > 0.8 and int(u * 2) % 2 == 0:
        d.text((W // 2, 1560), '▼  tap the link below  ▼', font=ImageFont.truetype('C:/Windows/Fonts/seguisym.ttf', 50), fill=(255, 220, 120), anchor='mm')
    a = np.asarray(im, np.float32) * k + 3 * (1 - k)
    return anim.img(anim.grade(a, 369.0 + u, vig=0.6))


def rule(t):
    """RULE 002, set large for the vertical screen; it lands when the episode's card lands (367.0)"""
    u = to_long(t); k = anim.ramp(u, 367.0, 367.2); cv = Image.new('RGB', (W, H), (4, 4, 4)); d = ImageDraw.Draw(cv)
    if k > 0:
        d.text((W // 2, 840), 'RULE 002', font=ImageFont.truetype(FI, int(230 * anim.lerp(1.4, 1.0, k))), fill=(220, 36, 36), anchor='mm')
        for i, s in enumerate(('NEVER ENTER ALONE.', 'NEVER LET GO', 'OF THEIR HAND.')):
            d.text((W // 2, 1040 + i * 96), s, font=ImageFont.truetype(FI, 84), fill=(236, 230, 216), anchor='mm')
    return anim.img(anim.grade(np.asarray(cv, np.float32), u, vig=0.9, shake=7 * anim.pulse(u, 367.0, 367.3)))


def picture(t):
    if t >= T_CTA: return cta(t)
    im = anim.frame(to_long(t)).convert('RGB')
    if t >= T_RULE: return rule(t)
    d = ImageDraw.Draw(im, 'RGBA')
    if t < HOOK_END:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 1460 + k * 100), line, font=f_hook, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0, 235), anchor='mm')
        return im
    for ch in CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
            d.text((W // 2, 1460), ' '.join(w for w, _, _ in ch), font=f_cap, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 235), anchor='mm')
            break
    return im


# ---------------------------------------------------------------- sound: the episode's mix, cut the same way, and the closing line
def read(p):
    return np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout,
                         np.float32).astype(np.float64)


def sound():
    mix = read(os.path.join(ROOT, 'mix_en.wav')); out = np.zeros(int(DUR * SR) + SR); f = int(0.03 * SR)
    for k, (a, b) in enumerate(SEGS + [(369.8, 369.8 + CTA)]):
        x = mix[int(a * SR):int(b * SR)].copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        if k == len(SEGS): x *= 0.6
        i0 = int((STARTS[k] if k < len(SEGS) else T_CTA) * SR); out[i0:i0 + len(x)] += x
    vo = read(os.path.join(ROOT, 'voice', 'preview_en.mp3')); c = read(os.path.join(HERE, 'cta_en.mp3'))
    def rms(x): a = np.abs(x); act = x[a > a.max() * 0.05]; return np.sqrt(np.mean(act ** 2))
    c = c * rms(vo[int(2.5 * SR):int(33 * SR)]) / rms(c) * (rms(mix[int(2.5 * SR):int(33 * SR)]) / rms(vo[int(2.5 * SR):int(33 * SR)]))
    i0 = int((T_CTA + 0.35) * SR); out[i0:i0 + len(c)] += c
    out = out[:int(DUR * SR)]; raw = os.path.join(HERE, 'teaser_raw.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=(out / max(np.abs(out).max(), 1e-9) * 0.8).tobytes(), check=True)
    return raw


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--frames' in args:
        os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
        for s in args[args.index('--frames') + 1].split(','):
            picture(float(s)).save(os.path.join(HERE, 'check', f'teaser_{float(s):05.1f}.png'))
        sys.exit()
    print('duration', round(DUR, 2), 's')
    raw = sound(); OUT = os.path.join(ROOT, 'scp002_teaser_1080x1920.mp4')
    enc = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', OUT + '.v.mp4'], stdin=subprocess.PIPE)
    NF = int(DUR * FPS)
    for f in range(NF):
        enc.stdin.write(np.asarray(picture(f / FPS), np.uint8).tobytes())
        if f % 120 == 0: print('frame', f, '/', NF, flush=True)
    enc.stdin.close(); enc.wait()
    m = subprocess.run([FF, '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-18:TP=-3:LRA=15:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1])
    ln = (f"loudnorm=I=-18:TP=-3:LRA=15:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run([FF, '-y', '-v', 'error', '-i', OUT + '.v.mp4', '-i', raw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln,
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True)
    os.remove(OUT + '.v.mp4'); os.remove(raw)
    subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '28', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                    OUT.replace('.mp4', '_small.mp4')], check=True)
    m = subprocess.run([FF, '-hide_banner', '-i', OUT, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('final', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP'); print('done', OUT)
