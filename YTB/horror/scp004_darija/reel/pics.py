"""Flat pictures used inside the scenes: the grave stone, the eye, the clock, the letter"""
import numpy as np, math, arabic_reshaper, cv2
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = 'C:/Windows/Fonts/tahomabd.ttf'; sh = lambda q: get_display(arabic_reshaper.reshape(q))
def t(d, x, y, s, fs, c): d.text((x, y), sh(s), font=ImageFont.truetype(F, fs), fill=c, anchor='mm')
i = Image.new('RGB', (900, 1000), (150, 146, 136)); d = ImageDraw.Draw(i); K = (30, 28, 26); d.rounded_rectangle((40, 40, 860, 960), 60, outline=K, width=12); t(d, 450, 260, 'المرحوم', 130, K); t(d, 450, 560, 'يوسف', 230, K); d.line((200, 800, 700, 800), K, 10); i = i.filter(ImageFilter.GaussianBlur(1.5)); a = np.asarray(i, np.float32); rg = np.random.default_rng(2); n = cv2.GaussianBlur(rg.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 22); a *= (1 + 2.6 * n)[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save('stone.png')
# the eye: iris fibres, dark rim, wet green white with veins. square, front projection of the ball
S = 2048; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); x, y = xx / S * 2 - 1, yy / S * 2 - 1; r = np.hypot(x, y); th = np.arctan2(y, x); rg = np.random.default_rng(5); R0 = .56
def fib(n, seed, pw):
    g = np.random.default_rng(seed); k = g.normal(0, 1, n); k = np.convolve(np.r_[k, k, k], [.25, .5, .25], 'same')[n:2 * n]; u = (th + .10 * np.sin(r * 14 + seed) + math.pi) / (2 * math.pi) * n; a = np.floor(u).astype(int); w = u - a; return k[a % n] * (1 - w) + k[(a + 1) % n] * w
q = np.clip(r / R0, 0, 1); f = .5 + .28 * fib(260, 1, 1) + .22 * fib(90, 2, 1) + .12 * fib(620, 3, 1); f = np.clip(f, 0, 1.3)
inn = np.float32((.95, 1.0, .20)); mid = np.float32((.16, .86, .10)); out = np.float32((.01, .17, .04)); m = np.clip(q * 1.25 - .25, 0, 1)[..., None]; c = inn * (1 - np.clip(m * 2.4, 0, 1)) + mid * np.clip(m * 2.4, 0, 1); k = np.clip((m - .55) / .4, 0, 1); c = c * (1 - k) + out * k; c = c * (.25 + 1.0 * f[..., None])
v = np.zeros((S, S), np.float32)
for _ in range(150):
    a = rg.uniform(0, 2 * math.pi); rr = 1.05; w = rg.uniform(1.5, 6); px, py = rr * math.cos(a), rr * math.sin(a); h = a + math.pi
    for s_ in range(int(rg.uniform(20, 62))):
        h += rg.normal(0, .28); nx, ny = px + .0095 * math.cos(h), py + .0095 * math.sin(h); cv2.line(v, (int((px + 1) * S / 2), int((py + 1) * S / 2)), (int((nx + 1) * S / 2), int((ny + 1) * S / 2)), 1, max(1, int(w)), cv2.LINE_AA); px, py = nx, ny; w *= .97
        if math.hypot(px, py) < R0 * 1.03: break
v = cv2.GaussianBlur(v, (0, 0), 1.6); wh = np.float32((.30, .36, .17)) * (1 - .5 * np.clip((r - .6) / .4, 0, 1))[..., None]; wh = wh * (1 - v[..., None]) + np.float32((.34, .03, .01)) * v[..., None]; e = np.clip((r - R0) / .03 + .5, 0, 1)[..., None]; c = c * (1 - e) + wh * e; cv2.imwrite('eye.png', (np.clip(c, 0, 1)[..., ::-1] ** (1 / 2.2) * 255).astype(np.uint8))
# iris mask for the glow
cv2.imwrite('eyeg.png', (np.clip(1 - e, 0, 1)[..., 0] * np.clip(1.15 - .8 * q, 0, 1) * 255).astype(np.uint8))
i = Image.new('RGB', (1000, 1000), (225, 220, 205)); d = ImageDraw.Draw(i); K = (28, 24, 20); d.ellipse((20, 20, 980, 980), outline=K, width=26)
for h in range(60): a = math.radians(h * 6); r0 = 360 if h % 5 == 0 else 410; d.line((500 + r0 * math.sin(a), 500 - r0 * math.cos(a), 500 + 450 * math.sin(a), 500 - 450 * math.cos(a)), K, 22 if h % 5 == 0 else 8)
d.pieslice((120, 120, 880, 880), -90, -90 + 53 * 6, (190, 60, 40)); d.ellipse((470, 470, 530, 530), K); i.save('clock.png')
i = Image.new('RGB', (900, 1200), (232, 226, 208)); d = ImageDraw.Draw(i); d.rectangle((30, 30, 870, 1170), outline=K, width=26); t(d, 450, 300, 'مات', 260, (150, 20, 14)); [d.line((140, 560 + 90 * k, 760 - 60 * (k % 3), 560 + 90 * k), (90, 86, 80), 16) for k in range(6)]; i.save('letter.png')
