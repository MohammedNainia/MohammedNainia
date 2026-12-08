"""Thumbnail for "I Feel Fine" (SCP-008), 1080x1920, from our own frames (no paid image generation), no Haru on it.
    py thumb.py   ->  thumbs/thumb_<k>.jpg, thumbs/compare.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); os.makedirs(T, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
FI = 'C:/Windows/Fonts/impact.ttf'; RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)

# key: (frame time, line 1, line 2)
VARIANTS = {'a': (17.6, 'I FEEL', 'FINE'), 'b': (42.5, "DON'T", 'OPEN IT'), 'c': (46.6, '3 HOURS', 'LEFT')}


def fit(d, s, size, w):
    while d.textlength(s, font=ImageFont.truetype(FI, size)) > w: size -= 6
    return ImageFont.truetype(FI, size)


done = []
for k, (t, l1, l2) in VARIANTS.items():
    im = anim.frame(t).convert('RGB')
    im = ImageEnhance.Contrast(im).enhance(1.2); im = ImageEnhance.Color(im).enhance(1.15)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FI, 80); tw = d.textlength('SCP-008', font=f)
    d.rectangle((60, 90, 60 + tw + 40, 200), fill=RED); d.text((80, 145), 'SCP-008', font=f, fill=WHITE, anchor='lm')
    f1, f2 = fit(d, l1, 220, 960), fit(d, l2, 300, 960)
    d.text((540, 1330), l1, font=f1, fill=WHITE, stroke_width=12, stroke_fill=BLK, anchor='mm')
    d.text((540, 1330 + f1.size * 0.55 + f2.size * 0.55), l2, font=f2, fill=RED, stroke_width=14, stroke_fill=BLK, anchor='mm')
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append(k)

ims = [Image.open(os.path.join(T, f'thumb_{k}.jpg')).resize((360, 640)) for k in done]
S = Image.new('RGB', (len(ims) * 364, 640))
for i, im in enumerate(ims): S.paste(im, (i * 364, 0))
S.save(os.path.join(T, 'compare.jpg'), quality=85); print('thumbs', done)
