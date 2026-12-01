"""Thumbnail for "The Snow Woman": Mio's face with the snow woman's eyes, frost creeping in; two words.
    py thumb.py   ->  thumb_1080x1920.png / .jpg"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim

cam = (540, 860, 1.75)
a = anim.woman_close(0.0, cam, 'eyes_snow', 'jumper', frost=1.0)
anim.veil(a, 540, 1080, 120, 60, (220, 228, 244), 0.3, cam)                 # her cold breath
a = anim.grade(a, 0.0, sepia=0.0, contrast=1.14, vig=0.9, tint=(0.92, 0.98, 1.1))
im = Image.fromarray(a.astype(np.uint8))
W, H = im.size
v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-W * 0.2, H * 0.02, W * 1.2, H * 0.86), fill=255)
v = v.filter(ImageFilter.GaussianBlur(W // 5)); im = Image.composite(im, Image.new('RGB', (W, H), (0, 0, 0)), v)
d = ImageDraw.Draw(im); f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 230)
d.text((540, 1520), 'YOU', font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1750), 'PROMISED', font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_1080x1920.jpg'), quality=88)
print('thumb_1080x1920.png')
