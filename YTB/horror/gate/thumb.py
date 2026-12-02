"""Thumbnail for "Don't Walk to the Gate": his face, eyes open and burning, two words.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 860, 1.35)
a = anim.compose('gface', cam, [P('halo'), P('open')])
a = anim.grade(a * 0.55, 0.0, contrast=1.45, vig=1.1, tint=(1.05, 0.86, 0.74))
for dx in (-79, 79):                                                 # the eyes, burning white, painted last so nothing dulls them
    anim.glow(a, 540 + dx, 909, 90, (255, 240, 200), 0.85, cam); anim.glow(a, 540 + dx, 909, 34, (255, 255, 255), 1.0, cam)
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 230)
for k, w in enumerate(("DON'T", 'WALK')):
    d.text((540, 200 + k * 230), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1700), 'SCP-001', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150), fill=(220, 30, 34), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
