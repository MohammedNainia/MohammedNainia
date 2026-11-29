"""Thumbnail for "The Paw": the Blender still (THUMB=1) plus big text.
    blender -b -P ../blender/scenes/the_paw.py -- --stills 1 --res 1080 1920 --samples 64 --out thumb_render   (with THUMB=1)
    python thumb.py   ->  thumb_1080x1920.png (Shorts) and thumb_1280x720.png (feeds; centre crop, text re-laid)
Text stays in the middle band so the Shorts feed crop never cuts it."""
import os, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
src = sorted(glob.glob(os.path.join(HERE, 'thumb_render', 'still_*.png')))[-1]
im = Image.open(src).convert('RGB')
IMP = 'C:/Windows/Fonts/impact.ttf'


def text(d, xy, s, size, fill, stroke=10, anchor='mm'):
    f = ImageFont.truetype(IMP, size)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)


def grade(a):
    a = a.copy(); W, H = a.size
    v = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(v)
    vd.ellipse((-W * 0.25, -H * 0.15, W * 1.25, H * 1.15), fill=255); v = v.filter(ImageFilter.GaussianBlur(W // 6))
    return Image.composite(a, Image.new('RGB', (W, H), (0, 0, 0)), v)


# 9:16
t = grade(im); d = ImageDraw.Draw(t)
text(d, (540, 1430), "DON'T", 230, (255, 255, 255))
text(d, (540, 1660), 'WISH', 270, (255, 255, 255))
text(d, (230, 330), '400x', 140, (230, 30, 30), 9)
t.save(os.path.join(HERE, 'thumb_1080x1920.png')); print('thumb_1080x1920.png')

# 16:9: the middle of the frame, scaled to 1280 wide
c = im.crop((0, 560, 1080, 560 + 608)).resize((1280, 720), Image.LANCZOS)
c = grade(c); d = ImageDraw.Draw(c)
text(d, (330, 300), "DON'T", 170, (255, 255, 255), 9)
text(d, (330, 470), 'WISH', 190, (255, 255, 255), 9)
text(d, (1100, 600), '400x', 110, (230, 30, 30), 8)
c.save(os.path.join(HERE, 'thumb_1280x720.png')); print('thumb_1280x720.png')
