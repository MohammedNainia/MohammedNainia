"""Thumbnail for "Never Think of a Lock" (no Haru): the ornate key half sunk into a keypad that has just turned green.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 900, 1.35)
a = anim.compose('keypad', cam, [P('wall'), P('key', dy=330, rot=8, pivot=(540, 860)), P('pad')])
anim.led(a, anim.PAD_LED, True, cam, 40, 1.0); anim.glow(a, 540, 980, 260, (60, 255, 110), 0.35, cam)   # the green, spilling
anim.glow(a, 560, 700, 300, (255, 220, 170), 0.35, cam)                                                   # light on the brass
a = anim.grade(a, 0.0, contrast=1.3, vig=1.1, tint=(0.94, 1.0, 1.04))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 200)
for k, w in enumerate(('IT', 'CHOOSES')):
    d.text((540, 190 + k * 200), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1770), 'SCP-005', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190), fill=(225, 28, 30), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
