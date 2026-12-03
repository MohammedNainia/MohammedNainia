"""Thumbnail for "Never Let It Get Cold": the real Haru's eyes above the hair woven over her mouth, in the board's light.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 1080, 1.3)
a = anim.compose('eyes', cam, [P('face')])
anim.glow(a, 540, 1700, 700, (255, 170, 150), 0.45, cam)
a = anim.grade(a, 0.0, contrast=1.3, vig=1.0, tint=(1.15, 0.8, 0.8))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 200)
for k, w in enumerate(('IT LEARNS', 'YOU')):
    d.text((540, 200 + k * 210), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1760), 'SCP-003', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150), fill=(220, 30, 34), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
