"""Thumbnail for "One Bubble" (no Haru): a black rubber glove underwater, one bright bubble escaping a split seam.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P, GLOVE_SEAM

cam = (560, 900, 1.25)
a = anim.compose('thumb', cam, [P('water'), P('hand'), P('small'), P('bubble')])
anim.glow(a, GLOVE_SEAM[0], GLOVE_SEAM[1] - 270, 160, (220, 255, 255), 0.6, cam)            # the bubble, lit
anim.glow(a, 540, 1900, 700, (90, 255, 220), 0.3, cam)                                       # the spring's glow from below
a = anim.grade(a, 0.0, contrast=1.3, vig=1.1, tint=(0.92, 1.02, 1.04))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 200)
for k, w in enumerate(('ONE', 'BUBBLE')):
    d.text((540, 190 + k * 200), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1770), 'SCP-006', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190), fill=(225, 28, 30), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
