"""Thumbnail for SCP-001 THE GATE GUARDIAN (long-form, 1280x720). The picture is made with Artlist (Nano Banana 2, from our
own Watcher painting as reference); the words are set here.
    py thumb.py   ->  thumbs/thumb_<k>.jpg for every generated picture thumbs/gen_<k>.png
a-d: SCP-001 / NEVER WALK TO THE GATE.  e-f (the chosen text): SAVIOR / OR EXECUTIONER? with a small SCP-001 tag."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)


def base(k):
    im = Image.open(os.path.join(T, f'gen_{k}.png')).convert('RGB').resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)                  # darken the left for the words
    for x in range(640): ds.line([(x, 0), (x, 720)], fill=int(160 * (1 - x / 640) ** 1.4))
    return Image.composite(Image.new('RGB', im.size, BLK), im, sh)


for k in 'abcdef':
    if not os.path.exists(os.path.join(T, f'gen_{k}.png')): continue
    im = base(k); d = ImageDraw.Draw(im)
    if k in 'abcd':
        d.text((40, 70), 'SCP-001', font=ImageFont.truetype(FI, 150), fill=RED, stroke_width=8, stroke_fill=BLK)
        for i, w in enumerate(('NEVER WALK', 'TO THE GATE')):
            d.text((44, 270 + i * 112), w, font=ImageFont.truetype(FI, 104), fill=WHITE, stroke_width=8, stroke_fill=BLK)
    else:
        f = ImageFont.truetype(FI, 46); tw = d.textlength('SCP-001', font=f)                # the tag, a red box
        d.rectangle((40, 48, 40 + tw + 28, 112), fill=RED); d.text((54, 80), 'SCP-001', font=f, fill=WHITE, anchor='lm')
        d.text((36, 140), 'SAVIOR', font=ImageFont.truetype(FI, 190), fill=RED, stroke_width=9, stroke_fill=BLK)
        for i, w in enumerate(('OR', 'EXECUTIONER?')):
            d.text((42, 360 + i * 112), w, font=ImageFont.truetype(FI, 108), fill=WHITE, stroke_width=8, stroke_fill=BLK)
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92)
print('ok')
