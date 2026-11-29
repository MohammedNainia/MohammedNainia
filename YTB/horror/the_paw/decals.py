"""Decals for Haru #11 "The Paw" (blocky style). Adds to the shared set made by licked_hand/decals.py.
  python decals.py   ->  ../blender/library/textures/blocky/*.png
Faces are 512x512 RGBA painted on the front of a block head (transparent = bare skin, so a face with no eyes drawn is
smooth skin where the eyes should be). The scratches are Haru's own handwriting (Ink Free) gouged into wood."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'library', 'textures', 'blocky')
os.makedirs(OUT, exist_ok=True)
F = r'C:/Windows/Fonts/'
INK = (18, 16, 18, 255)


def font(name, size):
    try: return ImageFont.truetype(F + name, size)
    except OSError: return ImageFont.truetype(F + 'arial.ttf', size)


def blank(w=512, h=512): return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save(im, name): im.save(os.path.join(OUT, name + '.png')); print(name)


# ------------------------------------------------------------------ adult faces (Mum, the shopkeeper, the street)
def adult(name, eyes='dot', brows='soft', mouth='smile', lips=None, hollows=False, glasses=False):
    im = blank(); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        cx = 256 + s * 92; ey = 246
        if eyes == 'dot':
            d.ellipse((cx - 22, ey - 25, cx + 22, ey + 25), fill=INK); d.ellipse((cx - 11, ey - 17, cx - 1, ey - 7), fill=(255, 255, 255, 230))
        elif eyes == 'wide':                                             # frozen: white rings round small pupils
            d.ellipse((cx - 30, ey - 32, cx + 30, ey + 32), fill=(250, 250, 248, 255), outline=INK, width=6)
            d.ellipse((cx - 11, ey - 11, cx + 11, ey + 11), fill=INK)
        elif eyes == 'down':                                             # reading: lids lowered
            d.arc((cx - 28, ey - 14, cx + 28, ey + 22), 20, 160, fill=INK, width=9)
        if hollows:                                                      # the faintest shading where the eyes were
            d.ellipse((cx - 30, ey - 22, cx + 30, ey + 24), fill=(120, 80, 60, 26))
        if brows == 'soft' and eyes != 'none': d.arc((cx - 36, ey - 86, cx + 36, ey - 40), 200, 340, fill=INK, width=8)
        elif brows == 'high': d.line((cx - 34, ey - 84, cx + 34, ey - 84), fill=INK, width=8)
        elif brows == 'soft': d.arc((cx - 36, ey - 86, cx + 36, ey - 40), 200, 340, fill=(30, 26, 26, 200), width=8)
        if glasses:
            d.rounded_rectangle((cx - 44, ey - 38, cx + 44, ey + 38), 14, outline=(60, 50, 40, 255), width=7)
    if glasses: d.line((212, 240, 300, 240), fill=(60, 50, 40, 255), width=6)
    my = 368; col = lips or INK
    if mouth == 'smile': d.arc((200, my - 52, 312, my + 22), 20, 160, fill=col, width=10)
    elif mouth == 'big':                                                 # the wide, warm, wrong smile
        d.chord((196, my - 60, 316, my + 34), 0, 180, fill=INK); d.rectangle((206, my - 14, 306, my - 4), fill=(248, 246, 240, 255))
    elif mouth == 'shout': d.ellipse((222, my - 34, 290, my + 40), fill=INK); d.ellipse((236, my + 8, 276, my + 32), fill=(150, 50, 60, 255))
    elif mouth == 'line': d.line((224, my, 288, my), fill=col, width=9)
    save(im, name)


adult('mum_smile', lips=(170, 60, 70, 255))
adult('mum_shout', eyes='wide', brows='high', mouth='shout')
adult('mum_frozen', eyes='wide', brows='high', mouth='shout')
adult('mum_eyeless', eyes='none', brows='none', mouth='big', hollows=True)
adult('keeper_read', eyes='down', mouth='line', glasses=True)
adult('keeper_look', eyes='dot', mouth='line', glasses=True)
adult('person_calm', mouth='line')
adult('person_frozen', eyes='wide', brows='high', mouth='line')
adult('person_eyeless', eyes='none', brows='none', mouth='smile', hollows=True)


# ------------------------------------------------------------------ the price tag on the paw
im = Image.new('RGBA', (512, 320), (236, 226, 196, 255)); d = ImageDraw.Draw(im)
d.rectangle((6, 6, 505, 313), outline=(120, 100, 70, 255), width=6); d.ellipse((24, 140, 56, 172), fill=(60, 50, 40, 255))
d.text((280, 70), '£1', font=font('Inkfree.ttf', 100), fill=(25, 22, 30, 255), anchor='mm')
d.text((280, 170), 'THREE WISHES', font=font('Inkfree.ttf', 58), fill=(25, 22, 30, 255), anchor='mm')
d.text((280, 245), 'choose carefully', font=font('Inkfree.ttf', 50), fill=(150, 30, 30, 255), anchor='mm')
save(im, 'paw_tag')


# ------------------------------------------------------------------ scratches in her handwriting
def gouge(d, xy, text, fnt, R, light=(236, 220, 190), alpha=235):
    """carved letters: a dark shadow, then a pale cut, a little jitter so it reads as scratched by hand"""
    x, y = xy
    d.text((x + 3, y + 4), text, font=fnt, fill=(30, 20, 12, int(alpha * 0.8)))
    d.text((x, y), text, font=fnt, fill=(*light, alpha))
    for _ in range(len(text) // 2):                                      # stray slips of the nail
        a = (x + R.uniform(0, fnt.size * len(text) * 0.45), y + R.uniform(0, fnt.size))
        d.line((a, (a[0] + R.uniform(-18, 18), a[1] + R.uniform(-10, 10))), fill=(*light, alpha // 2), width=2)


def tallies(d, x, y, n, h, R, light=(236, 220, 190), alpha=235, w=4):
    for i in range(n):
        g = i // 5; k = i % 5; gx = x + g * h * 1.15
        if k < 4:
            xx = gx + k * h * 0.2 + R.uniform(-2, 2)
            d.line((xx + 3, y + 3, xx + R.uniform(-4, 4) + 3, y + h + 3), fill=(30, 20, 12, alpha), width=w)
            d.line((xx, y, xx + R.uniform(-4, 4), y + h), fill=(*light, alpha), width=w)
        else:
            d.line((gx - h * 0.1, y + h * 0.8, gx + h * 0.75, y + h * 0.15), fill=(*light, alpha), width=w)


R = random.Random(400)
# the shelf edge (frame 0): one small, easy-to-miss line and a few tallies
im = blank(1024, 128); d = ImageDraw.Draw(im)
gouge(d, (40, 18), "DON'T WISH", font('Inkfree.ttf', 70), R, alpha=150); tallies(d, 520, 26, 23, 70, R, alpha=140, w=3)
save(im, 'scratch_shelf')

# a wall (and the counter front) covered: hundreds of times
for name, seed, n in (('scratch_wall', 1, 55), ('scratch_counter', 2, 30), ('scratch_floor', 3, 40)):
    R = random.Random(seed); im = blank(1024, 1024); d = ImageDraw.Draw(im)
    for _ in range(n):
        f = font('Inkfree.ttf', R.choice((50, 60, 72, 90)))
        gouge(d, (R.uniform(-60, 900), R.uniform(-20, 980)), R.choice(("DON'T WISH", "DON'T WISH", "DON'T", "DON'T WISH!", 'dont wish')), f, R,
              alpha=R.randint(150, 240))
    for _ in range(n // 6): tallies(d, R.uniform(0, 900), R.uniform(0, 980), R.randint(8, 30), R.uniform(30, 60), R, alpha=200, w=3)
    save(im, name)

# the back of her hand: a fresh tally, red and raw
R = random.Random(9); im = blank(512, 512); d = ImageDraw.Draw(im)
tallies(d, 40, 190, 19, 95, R, light=(200, 60, 60), alpha=230, w=8)
save(im, 'tally_hand')

# the newspaper the shopkeeper reads (front page)
im = Image.new('RGBA', (512, 640), (232, 228, 214, 255)); d = ImageDraw.Draw(im)
d.text((256, 50), 'THE DAILY', font=font('impact.ttf', 70), fill=(20, 20, 24, 255), anchor='mm')
d.line((20, 95, 492, 95), fill=(20, 20, 24, 255), width=4)
d.text((256, 150), 'LOCAL GIRL', font=font('impact.ttf', 64), fill=(20, 20, 24, 255), anchor='mm')
d.text((256, 215), 'STILL MISSING', font=font('impact.ttf', 64), fill=(20, 20, 24, 255), anchor='mm')
d.rectangle((40, 260, 260, 470), fill=(120, 116, 110, 255))
for y in range(270, 600, 22): d.line((290 if y < 480 else 40, y, 480, y), fill=(120, 118, 112, 255), width=8)
save(im, 'newspaper')
