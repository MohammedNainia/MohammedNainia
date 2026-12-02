"""Thumbnail for "Don't Look at Its Face": its face, the jaw torn open, two words.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 1060, 1.05)
a = anim.compose('face', cam, [P('jaw', dy=200), P('head')])
a = anim.grade(a * 0.72, 0.0, contrast=1.35, vig=1.0, tint=(0.92, 0.95, 1.08))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 250)
for k, w in enumerate(("DON'T", 'LOOK')):
    d.text((540, 200 + k * 240), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
