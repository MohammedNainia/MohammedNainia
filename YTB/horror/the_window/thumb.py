"""Thumbnail for "The Window": the Blender still (THUMB=1: Nan on the table, the left eye open a crack, Haru awake in
the candlelight) plus two words.
    THUMB=1 blender -b -P ../blender/scenes/the_window.py -- --stills 1 --res 1080 1920 --samples 64 --out thumb_render
    python thumb.py   ->  thumb_1080x1920.png / .jpg"""
import os, glob
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
im = Image.open(sorted(glob.glob(os.path.join(HERE, 'thumb_render', 'still_*.png')))[-1]).convert('RGB')
d = ImageDraw.Draw(im); f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 230)
d.text((540, 1470), 'SHE', font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1700), 'MOVED', font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_1080x1920.jpg'), quality=88)
print('thumb_1080x1920.png')
