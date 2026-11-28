"""Flat 'decal' textures for the Roblox-style version of Humans Can Lick Too (faces are painted on, like Roblox).
  python decals.py   ->  ../blender/library/textures/blocky/*.png
Faces are 512x512 RGBA drawn on the front of a block head; everything else is a flat image on a plane."""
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


# ------------------------------------------------------------------ Haru (dot eyes; brows and mouth carry it)
def haru(name, eye=26, brows='flat', mouth='line', closed=False, tears=False):
    im = blank(); d = ImageDraw.Draw(im)
    ex, ey = 150, 250                                  # eyes at +-ex from centre
    for s in (-1, 1):
        cx = 256 + s * ex // 1.6
        if closed: d.arc((cx - 34, ey - 22, cx + 34, ey + 22), 200, 340, fill=INK, width=9)
        else:
            d.ellipse((cx - eye, ey - eye * 1.1, cx + eye, ey + eye * 1.1), fill=INK)
            d.ellipse((cx - eye * 0.25 - 6, ey - eye * 0.55 - 6, cx - eye * 0.25 + 6, ey - eye * 0.55 + 6), fill=(255, 255, 255, 230))
        by = ey - 78
        if brows == 'flat': d.line((cx - 34, by, cx + 34, by), fill=INK, width=10)
        elif brows == 'worried':                       # inner ends up
            d.line((cx - s * 34, by - 14, cx + s * 30, by + 12), fill=INK, width=10)
        elif brows == 'up':                            # high and worried: terrified
            d.line((cx - s * 36, by - 30, cx + s * 30, by - 2), fill=INK, width=10)
        if tears and not closed:
            d.ellipse((cx - 8, ey + 40, cx + 8, ey + 64), fill=(150, 200, 255, 230))
    my = 360
    if mouth == 'line': d.line((222, my, 290, my), fill=INK, width=9)
    elif mouth == 'smile': d.arc((210, my - 40, 302, my + 20), 20, 160, fill=INK, width=9)
    elif mouth == 'frown': d.arc((214, my, 298, my + 54), 200, 340, fill=INK, width=9)
    elif mouth == 'wavy':
        pts = [(214 + i * 6, my + 8 * math.sin(i * 0.9)) for i in range(14)]; d.line(pts, fill=INK, width=8, joint='curve')
    elif mouth == 'o': d.ellipse((238, my - 22, 274, my + 22), fill=INK)
    elif mouth == 'O': d.ellipse((226, my - 34, 286, my + 40), fill=INK); d.ellipse((240, my + 8, 272, my + 34), fill=(150, 50, 60, 255))
    save(im, name)


haru('haru_neutral', brows='flat', mouth='smile')
haru('haru_calm', brows='flat', mouth='line')
haru('haru_uneasy', brows='worried', mouth='wavy')
haru('haru_scared', eye=30, brows='worried', mouth='o')
haru('haru_terrified', eye=32, brows='up', mouth='O')
haru('haru_closed', closed=True, brows='flat', mouth='line')
haru('haru_squeeze', closed=True, brows='worried', mouth='wavy')
haru('haru_cry', brows='worried', mouth='frown', tears=True)


# ------------------------------------------------------------------ Mochi
def mochi(name, mood):
    im = blank(); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        cx = 256 + s * 92
        if mood == 'shut': d.arc((cx - 30, 200, cx + 30, 240), 200, 340, fill=INK, width=9)
        else:
            d.ellipse((cx - 24, 196, cx + 24, 248), fill=INK); d.ellipse((cx - 12, 204, cx - 2, 214), fill=(255, 255, 255, 230))
        if mood == 'scared': d.line((cx - s * 26, 142, cx + s * 22, 160), fill=INK, width=8)
    save(im, name)


def mochi_snout(name, mood):                           # on the front of the snout block
    im = blank(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((196, 120, 316, 200), 30, fill=INK)              # nose
    if mood == 'happy':
        d.arc((166, 200, 256, 300), 10, 170, fill=INK, width=10); d.arc((256, 200, 346, 300), 10, 170, fill=INK, width=10)
        d.rounded_rectangle((226, 290, 286, 380), 24, fill=(235, 110, 130, 255))   # tongue out
    else:
        d.arc((196, 230, 316, 330), 200, 340, fill=INK, width=10)
    save(im, name)


mochi('mochi_eyes', 'happy'); mochi('mochi_eyes_scared', 'scared'); mochi('mochi_eyes_shut', 'shut')
mochi_snout('mochi_snout_happy', 'happy'); mochi_snout('mochi_snout_sad', 'sad')


# ------------------------------------------------------------------ the thing under the bed (eyes and smile glow)
def thing(name, smile=1.0, open_=1.0):
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    W = (238, 240, 226, 255)
    for s in (-1, 1):
        cx = 256 + s * 96; h = 40 * open_
        if h > 2: d.ellipse((cx - 34, 210 - h, cx + 34, 210 + h), fill=W); d.ellipse((cx - 9, 210 - 9, cx + 9, 210 + 9), fill=(30, 20, 20, 255))
    if smile > 0:                                      # a long, thin smile with little teeth
        w = 200 * smile
        pts = [(256 + u * w, 330 + 70 * (1 - u * u) * smile) for u in [i / 30 - 1 for i in range(61)]]
        d.line(pts, fill=W, width=12, joint='curve')
        for i in range(-6, 7):
            x = 256 + i * w / 7; y = 330 + 70 * (1 - (i / 7) ** 2) * smile
            d.line((x, y - 4, x, y - 22), fill=W, width=5)
    save(im, name)


thing('thing_face'); thing('thing_eyes_only', smile=0)


# ------------------------------------------------------------------ TV news
im = Image.new('RGB', (1024, 576), (16, 30, 70)); d = ImageDraw.Draw(im)
for y in range(576): d.line((0, y, 1024, y), fill=(14 + y // 40, 26 + y // 30, 64 + y // 14))
ph = Image.new('RGB', (360, 300), (70, 74, 80)); pd = ImageDraw.Draw(ph)     # a blurry security photo of a blocky man
pd.rectangle((130, 40, 230, 140), fill=(40, 40, 44)); pd.rectangle((95, 150, 265, 300), fill=(36, 36, 40))
ph = ph.filter(ImageFilter.GaussianBlur(7))
im.paste(ph, (600, 80)); d.rectangle((600, 80, 960, 380), outline=(220, 220, 230), width=4)
d.rectangle((0, 400, 1024, 476), fill=(200, 20, 30)); d.text((30, 408), 'ESCAPED', font=font('impact.ttf', 60), fill='white')
d.rectangle((0, 476, 1024, 540), fill=(240, 240, 240)); d.text((30, 482), 'LOCK YOUR DOORS TONIGHT', font=font('arialbd.ttf', 44), fill=(20, 20, 30))
d.text((40, 70), 'BREAKING', font=font('impact.ttf', 74), fill=(255, 210, 40)); d.text((40, 150), 'NEWS', font=font('impact.ttf', 74), fill='white')
d.text((40, 270), 'LIVE  22:41', font=font('arialbd.ttf', 34), fill=(200, 210, 230))
for y in range(0, 576, 4): d.line((0, y, 1024, y), fill=(0, 0, 0), width=1)      # scanlines
im.save(os.path.join(OUT, 'tv_news.png')); print('tv_news')


# ------------------------------------------------------------------ mirror writing: wet, running letters
im = blank(1024, 768); d = ImageDraw.Draw(im); fnt = font('impact.ttf', 150); R = random.Random(4)
COL = (95, 18, 22, 235)
for line, y in (('HUMANS CAN', 150), ('LICK TOO', 360)):
    tw = d.textlength(line, font=fnt); x0 = (1024 - tw) / 2
    for i, ch in enumerate(line):
        x = x0 + d.textlength(line[:i], font=fnt)
        d.text((x + R.uniform(-6, 6), y + R.uniform(-10, 10)), ch, font=fnt, fill=COL)
    for _ in range(14):                                # drips run down from the letters
        x = x0 + R.uniform(10, tw - 10); y1 = y + 165; L = R.uniform(30, 160)
        d.line((x, y1 - 20, x, y1 + L), fill=COL, width=R.choice((6, 8, 10)))
        d.ellipse((x - 8, y1 + L - 6, x + 8, y1 + L + 12), fill=COL)
im = im.filter(ImageFilter.GaussianBlur(1.2)); save(im, 'mirror_text')


# ------------------------------------------------------------------ claw scratches (lower half of the door)
im = blank(512, 512); d = ImageDraw.Draw(im); R = random.Random(7)
for k in range(5):
    bx = 120 + k * 60 + R.uniform(-15, 15)
    for j in range(4):
        x = bx + j * 14; d.line((x, 470 - R.uniform(0, 40), x + R.uniform(-30, 10), 230 + R.uniform(-40, 30)), fill=(60, 40, 30, 230), width=5)
        d.line((x + 2, 470 - R.uniform(0, 40), x + R.uniform(-28, 12), 240 + R.uniform(-40, 30)), fill=(235, 220, 200, 160), width=2)
save(im, 'scratches')


# ------------------------------------------------------------------ clock face
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((6, 6, 506, 506), fill=(240, 236, 224, 255), outline=(30, 30, 34, 255), width=18)
for h in range(12):
    a = math.radians(h * 30); r1, r2 = 200, 230 if h % 3 else 190
    d.line((256 + r1 * math.sin(a), 256 - r1 * math.cos(a), 256 + r2 * math.sin(a), 256 - r2 * math.cos(a)), fill=(30, 30, 34, 255), width=10 if h % 3 == 0 else 6)
save(im, 'clock_face')


# ================================================================== The Back Seat (Haru #10)
def man(name, brows='flat', mouth='line', beard=False):
    """the trucker: dot eyes, heavy brows; with a beard the mouth sits low in it"""
    im = blank(); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        cx = 256 + s * 94
        d.ellipse((cx - 24, 226, cx + 24, 278), fill=INK); d.ellipse((cx - 12, 234, cx - 2, 244), fill=(255, 255, 255, 230))
        if brows == 'angry': d.line((cx - s * 40, 196, cx + s * 34, 172), fill=INK, width=16)   # inner ends down
        elif brows == 'up': d.line((cx - s * 40, 168, cx + s * 34, 190), fill=INK, width=16)
        else: d.line((cx - 38, 184, cx + 38, 184), fill=INK, width=16)
    my = 380
    if mouth == 'shout': d.ellipse((214, my - 30, 298, my + 46), fill=INK); d.rectangle((228, my - 26, 284, my - 14), fill=(245, 245, 240, 255))
    else: d.line((222, my, 290, my), fill=INK, width=10)
    save(im, name)


man('trucker_calm'); man('trucker_shout', 'angry', 'shout'); man('trucker_worried', 'up', 'line')

im = Image.new('RGBA', (512, 512), (14, 14, 18, 255)); d = ImageDraw.Draw(im)      # the face inside the hood: dark, two pale eyes
for s in (-1, 1): d.ellipse((256 + s * 90 - 16, 236, 256 + s * 90 + 16, 262), fill=(215, 215, 205, 255))
save(im, 'hood_face')

im = blank(512, 512); d = ImageDraw.Draw(im)                                       # speedometer
d.ellipse((16, 16, 496, 496), fill=(10, 14, 22, 255), outline=(90, 170, 255, 255), width=10)
for k in range(11):
    a = math.radians(-135 + k * 27); r1, r2 = 190, 226
    d.line((256 + r1 * math.sin(a), 256 - r1 * math.cos(a), 256 + r2 * math.sin(a), 256 - r2 * math.cos(a)), fill=(150, 210, 255, 255), width=8)
    d.text((256 + 150 * math.sin(a), 256 - 150 * math.cos(a)), str(k * 10), font=font('arialbd.ttf', 34), fill=(170, 220, 255, 255), anchor='mm')
d.text((256, 360), 'MPH', font=font('arialbd.ttf', 36), fill=(120, 180, 240, 255), anchor='mm')
save(im, 'speedo')

im = Image.new('RGBA', (1024, 256), (20, 110, 60, 255)); d = ImageDraw.Draw(im)  # the petrol station sign
d.text((512, 128), 'FUEL  24H', font=font('impact.ttf', 170), fill=(255, 255, 255, 255), anchor='mm')
save(im, 'fuel_sign')

im = blank(512, 512); d = ImageDraw.Draw(im); R = random.Random(11)              # a handprint on a fogged window
for _ in range(2600):
    x, y = R.uniform(0, 512), R.uniform(0, 512); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(225, 232, 240, 38))
hp = Image.new('L', (512, 512), 0); hd = ImageDraw.Draw(hp)
hd.rounded_rectangle((176, 250, 340, 420), 50, fill=255)                         # palm
for i, (x, l) in enumerate(((186, 120), (226, 150), (266, 156), (306, 130))):   # fingers
    hd.rounded_rectangle((x, 250 - l, x + 30, 270), 15, fill=255)
hd.rounded_rectangle((330, 300, 400, 330), 15, fill=255)                         # thumb
hp = hp.filter(ImageFilter.GaussianBlur(4))
im.paste(Image.new('RGBA', (512, 512), (0, 0, 0, 0)), (0, 0), hp)               # the hand wiped the fog clear
d = ImageDraw.Draw(im)
for i in range(6):                                                               # drips from the print
    x = R.uniform(190, 330); d.line((x, 420, x, 420 + R.uniform(20, 70)), fill=(225, 232, 240, 70), width=4)
save(im, 'fog_hand')
