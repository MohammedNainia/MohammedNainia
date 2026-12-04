"""Thumbnail for "Never Let Your Light Go Out" (no Haru): the door open a crack, a huge green eye in the black, green fingers round
its edge, key 12 in the lock with the red-cross tag.   py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 960, 1.0)
a = anim.compose('thumb', cam, [P('jamb'), P('eye'), P('door'), P('fingers'), P('key')])
anim.glow(a, 280, 890, 260, (190, 230, 80), 0.45, cam)                                        # the eye's own sick light
anim.glow(a, 900, 1300, 330, (255, 230, 190), 0.30, cam)                                      # a torch on the key and tag
a = anim.grade(a, 0.0, contrast=1.25, vig=1.0, tint=(0.96, 1.02, 0.94))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 210)
for k, w in enumerate(('WRONG', 'KEY')):
    d.text((560, 190 + k * 210), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1770), 'SCP-004', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190), fill=(225, 28, 30), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
