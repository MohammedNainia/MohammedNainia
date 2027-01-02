"""Flat pictures used inside the scenes: name plate, rule sign, thermometer face"""
import numpy as np, math, arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont
F = 'C:/Windows/Fonts/tahomabd.ttf'; sh = lambda q: get_display(arabic_reshaper.reshape(q))
def t(d, x, y, s, fs, c): d.text((x, y), sh(s), font=ImageFont.truetype(F, fs), fill=c, anchor='mm')
i = Image.new('RGB', (1150, 520), (236, 228, 205)); d = ImageDraw.Draw(i); d.rectangle((0, 0, 1150, 130), (176, 40, 24)); t(d, 575, 330, 'عادل', 300, (30, 24, 20)); i.save('adil.png')
i = Image.new('RGB', (1200, 1500), (226, 190, 60)); d = ImageDraw.Draw(i); d.rectangle((36, 36, 1164, 1464), outline=(28, 22, 16), width=18); d.rectangle((36, 36, 1164, 290), (28, 22, 16)); t(d, 600, 165, 'القانون', 170, (236, 200, 70))
K = (28, 22, 16); cx, cy = 600, 640                                                # a hand, drawn with fat strokes
d.rounded_rectangle((cx - 120, cy - 20, cx + 120, cy + 190), 60, K)
for a, x, L in ((-15, -92, 190), (-5, -32, 235), (5, 30, 225), (15, 90, 180)): d.line((cx + x, cy + 20, cx + x + L * math.sin(math.radians(a)), cy + 20 - L * math.cos(math.radians(a))), K, 50); d.ellipse((cx + x + L * math.sin(math.radians(a)) - 25, cy + 20 - L * math.cos(math.radians(a)) - 25, cx + x + L * math.sin(math.radians(a)) + 25, cy + 20 - L * math.cos(math.radians(a)) + 25), K)
d.line((cx - 90, cy + 140, cx - 215, cy + 20), K, 54); d.ellipse((cx - 242, cy - 7, cx - 188, cy + 47), K)
t(d, 600, 960, 'إلا تقطع الضو', 118, K); t(d, 600, 1130, 'حط عليها يدك', 128, (160, 24, 12)); t(d, 600, 1310, 'وما تحيدهاش', 128, (160, 24, 12)); i.save('sign.png')
i = Image.new('RGB', (1000, 1000), (232, 226, 206)); d = ImageDraw.Draw(i)
ang = lambda v: math.radians(-130 + (v - 25) * 260 / 35)                          # 25..60 degrees over the dial
d.pieslice((70, 70, 930, 930), math.degrees(ang(25)) - 90, math.degrees(ang(35)) - 90, (196, 34, 20)); d.ellipse((170, 170, 830, 830), (232, 226, 206))
for v in range(25, 61): a = ang(v); r0 = 330 if v % 5 == 0 else 375; d.line((500 + r0 * math.sin(a), 500 - r0 * math.cos(a), 500 + 425 * math.sin(a), 500 - 425 * math.cos(a)), K, 14 if v % 5 == 0 else 6)
for v in range(25, 61, 5): a = ang(v); d.text((500 + 265 * math.sin(a), 500 - 265 * math.cos(a)), str(v), font=ImageFont.truetype(F, 84), fill=(170, 24, 12) if v <= 35 else K, anchor='mm')
d.text((500, 690), '°C', font=ImageFont.truetype(F, 70), fill=K, anchor='mm'); i.save('dial.png')
