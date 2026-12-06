"""Thumbnail for SCP-001 THE GATE GUARDIAN (long-form, 1280x720). The picture is made with Artlist (Nano Banana 2, from our
own Watcher painting as reference); the words are set here.
    py thumb.py   ->  thumbs/thumb_a.jpg, thumbs/thumb_b.jpg (one per generated picture)"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs')
FI = 'C:/Windows/Fonts/impact.ttf'

for k in ('a', 'b', 'c', 'd'):
    im = Image.open(os.path.join(T, f'gen_{k}.png')).convert('RGB').resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)                  # darken the left for the words
    for x in range(620): ds.line([(x, 0), (x, 720)], fill=int(150 * (1 - x / 620) ** 1.4))
    im = Image.composite(Image.new('RGB', im.size, (0, 0, 0)), im, sh)
    d = ImageDraw.Draw(im)
    d.text((40, 70), 'SCP-001', font=ImageFont.truetype(FI, 150), fill=(225, 28, 30), stroke_width=8, stroke_fill=(0, 0, 0))
    for i, w in enumerate(('NEVER WALK', 'TO THE GATE')):
        d.text((44, 270 + i * 112), w, font=ImageFont.truetype(FI, 104), fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92)
print('ok')
