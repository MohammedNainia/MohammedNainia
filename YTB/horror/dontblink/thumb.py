"""Thumbnail for "Don't Blink": the statue at the foot of the bed, its hand on the blanket, two words.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (560, 760, 1.35)
a = anim.compose('room', cam, [P('wall'), anim.statue(anim.CLOSE), P('bed'), P('hand')])
anim.glow(a, 560, 500, 360, (190, 210, 255), 0.25, cam)
a = anim.grade(a, 0.0, contrast=1.18, vig=0.9, tint=anim.COLD)
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 250)
for k, w in enumerate(("DON'T", 'BLINK')):
    d.text((540, 1430 + k * 250), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
