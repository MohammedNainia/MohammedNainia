"""Thumbnail for SCP-003 THE BIOLOGICAL MOTHERBOARD (long-form, 1280x720). The pictures are frames of our own render
(scp003_full_narration.mp4, grabbed to thumbs/fr_<t>.png); the words are set here. No paid image generation.
    py thumb.py   ->  thumbs/thumb_<k>.jpg and thumbs/compare_text.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)

# key: (frame time, crop box in the 1920x1080 frame, side for the words, line 1, line 2)
VARIANTS = {
    'a': ('420.3', (0, 40, 1440, 850), 'left', 'IT LEARNED', 'TO TALK'),
    'b': ('26.2', (0, 0, 1440, 810), 'left', 'NEVER LET IT', 'GET COLD'),
    'c': ('290.0', (0, 120, 1440, 930), 'right', "DON'T", 'LET GO'),
    'd': ('210.0', (0, 135, 1440, 945), 'left', 'IT WAKES', 'IN THE COLD'),
}


def base(t, box, side):
    im = Image.open(os.path.join(T, f'fr_{t}.png')).convert('RGB').crop(box).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.25); im = ImageEnhance.Color(im).enhance(1.2); im = ImageEnhance.Brightness(im).enhance(1.08)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)                  # darken one side for the words
    for x in range(620):
        X = x if side == 'left' else 1279 - x
        ds.line([(X, 0), (X, 720)], fill=int(215 * (1 - x / 620) ** 1.2))
    return Image.composite(Image.new('RGB', im.size, BLK), im, sh)


def fit(d, s, size, w):
    while d.textlength(s, font=ImageFont.truetype(FI, size)) > w: size -= 4
    return ImageFont.truetype(FI, size)


done = []
for k, (t, box, side, l1, l2) in VARIANTS.items():
    im = base(t, box, side); d = ImageDraw.Draw(im)
    x0 = 40 if side == 'left' else 1280 - 40 - 560
    f = ImageFont.truetype(FI, 54); tw = d.textlength('SCP-003', font=f)               # the tag, a red box
    tx = x0 if side == 'left' else 1240 - tw - 30
    d.rectangle((tx, 44, tx + tw + 30, 116), fill=RED); d.text((tx + 15, 80), 'SCP-003', font=f, fill=WHITE, anchor='lm')
    f1, f2 = fit(d, l1, 150, 560), fit(d, l2, 200, 560)
    an = 'la' if side == 'left' else 'ra'; xx = x0 - 4 if side == 'left' else 1244
    d.text((xx, 150), l1, font=f1, fill=WHITE, stroke_width=9, stroke_fill=BLK, anchor=an)
    d.text((xx, 150 + f1.size + 10), l2, font=f2, fill=RED, stroke_width=10, stroke_fill=BLK, anchor=an)
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append(k)

ims = [Image.open(os.path.join(T, f'thumb_{k}.jpg')).resize((640, 360)) for k in done]
S = Image.new('RGB', (2 * 644, ((len(ims) + 1) // 2) * 364))
for i, im in enumerate(ims): S.paste(im, ((i % 2) * 644, (i // 2) * 364))
S.save(os.path.join(T, 'compare_text.jpg'), quality=85); print('thumbs', done)
