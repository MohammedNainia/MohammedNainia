"""Thumbnail for "They Want Out" (no Haru): a man's torso, a glowing little world where his stomach should be, its night
side crowded with city lights, half of it burnt black. The question it plants: what is living in there?
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P, HOLLOW, HOLLOW_R
import planet as PL

cam = (540, 1180, 2.0)
a = anim.compose('thumb', cam, [P('dark'), P('man'), P('arms')])
sx, sy = anim.to_screen(*HOLLOW, cam)
PL.paste(a, PL.planet_img(int((HOLLOW_R - 6) * 2 * cam[2]), 2.9, 12.0, lights=1.0, burn=0.55, day=0.7), sx, sy)
anim.glow(a, HOLLOW[0], HOLLOW[1], 260, (120, 180, 255), 0.45, cam)                                # its air, glowing out of him
anim.glow(a, HOLLOW[0] + 60, HOLLOW[1] + 40, 90, (255, 200, 120), 0.35, cam)                       # their cities
a = anim.grade(a, 0.0, contrast=1.25, vig=1.1, tint=(0.96, 1.0, 1.04))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190)
for k, w in enumerate(('IT WANTS', 'OUT')):
    d.text((540, 190 + k * 190), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1780), 'SCP-007', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190), fill=(225, 28, 30), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
