"""Thumbnail for SCP-002 THE LIVING ROOM (long-form, 1280x720). The picture is made with Artlist (Nano Banana 2, from our
own room painting art/out/concept_inside.jpg as reference): the room itself as a hungry, furious humanoid lump of flesh.
The words are set here.
    py thumb.py   ->  thumbs/thumb_<k>.jpg for every generated picture thumbs/gen_<k>.png, and thumbs/compare_text.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)


def base(k):
    im = Image.open(os.path.join(T, f'gen_{k}.png')).convert('RGB').resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.1)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)                  # darken the left for the words
    for x in range(620): ds.line([(x, 0), (x, 720)], fill=int(190 * (1 - x / 620) ** 1.3))
    return Image.composite(Image.new('RGB', im.size, BLK), im, sh)


done = []
for k in 'abcdefgh':
    if not os.path.exists(os.path.join(T, f'gen_{k}.png')): continue
    im = base(k); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FI, 54); tw = d.textlength('SCP-002', font=f)               # the tag, a red box
    d.rectangle((40, 44, 40 + tw + 30, 116), fill=RED); d.text((55, 80), 'SCP-002', font=f, fill=WHITE, anchor='lm')
    d.text((36, 150), 'IT WANTS', font=ImageFont.truetype(FI, 150), fill=WHITE, stroke_width=9, stroke_fill=BLK)
    d.text((36, 320), 'GUESTS', font=ImageFont.truetype(FI, 200), fill=RED, stroke_width=10, stroke_fill=BLK)
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append(k)

ims = [Image.open(os.path.join(T, f'thumb_{k}.jpg')).resize((640, 360)) for k in done]
S = Image.new('RGB', (2 * 644, ((len(ims) + 1) // 2) * 364))
for i, im in enumerate(ims): S.paste(im, ((i % 2) * 644, (i // 2) * 364))
S.save(os.path.join(T, 'compare_text.jpg'), quality=85); print('thumbs', done)
