"""EXR -> finished picture: haze, bloom, tone, clay grade, Darija words.  py post.py [shot,shot]  -> fin/0001.png ... (global frame numbers)"""
import os, sys, glob, math, numpy as np, cv2, OpenEXR, arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 1080, 1920; exec(open(H + '/shots.py', encoding='utf8').read())
YY, XX = np.mgrid[0:H_, 0:W_].astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
EXPO = {'hear': .95, 'scare': .95, 'resist': .95, 'forget': .95, 'radio': .95, 'ask': .95, 'radio2': .95, 'dread': .95, 'letter': .85, 'name': .85, 'date': .85, 'launcher': .75, 'post': 1.5, 'bowed': .85, 'gate': .62, 'open': .72, 'turn': .62, 'face': .72, 'scope': .62}
HAZE = {'post': 1500}
CAP = [(0, 2.1, 'هاد العملاق عمرو ما تحرك'), (2.2, 3.1, 'واللي قرب ليه'), (3.2, 3.95, 'كيموت'), (4.0, 5.2, 'واقف وسط الصحرا'), (5.3, 6.75, 'قدام واحد الباب كبير'), (6.82, 7.7, 'راسو هابط'), (7.8, 9.6, 'وفيدو سيف شاعلة فيه العافية'), (9.74, 11.05, 'صيفطو ليه مية درون'), (11.05, 12.15, 'تحرقو كاملين'), (12.28, 13.3, 'ضربوه بصاروخ'), (13.42, 15.4, 'تحرقات البلاصة اللي خرج منها الصاروخ'), (15.97, 17.4, 'ولكن اللي كيخلع كتر'), (17.52, 18.4, 'هو الصوت'), (18.5, 19.6, 'اللي شاف العملاق'), (19.7, 21.25, 'كيسمع كلمة وحدة فراسو'), (21.4, 22.2, 'وكيديرها'), (22.32, 23.3, 'بزز منو'), (23.72, 25.3, 'نسا!'), (26.69, 27.82, 'وكينسا كلشي'), (27.92, 29.2, 'ياسين كيعس عليه'), (29.3, 29.95, 'بوحدو'), (30.02, 31.3, 'من عشرة كيلومتر'), (31.6, 32.5, 'إلا تحرك'), (32.58, 33.25, 'عيط لينا'), (33.48, 34.72, 'وإلا ما تحركش؟'), (34.92, 36.3, 'عمرو ما تحرك'), (36.75, 37.6, 'واحد الليلة'), (37.6, 38.65, 'وصلاتو رسالة'), (40.85, 41.85, 'شاف فالمنظار'), (41.94, 43.35, 'العملاق باقي فبلاصتو'), (43.5, 44.6, 'ولكن الرسالة'), (44.7, 45.83, 'فيها سميتو هو'), (46.0, 46.98, 'والتاريخ ديالها'), (47.8, 48.55, 'عاود شاف'), (48.55, 49.35, 'وهاد المرة'), (49.45, 50.4, 'سمع الكلمة'), (50.78, 52.0, 'هرب!'), (53.88, 55.17, 'العملاق هز راسو'), (55.28, 56.42, 'ودار جيهة الباب'), (56.52, 58.1, 'عمرو ما كان كيمنعنا ندخلو'), (58.25, 59.66, 'كان كيمنع شي حاجة تخرج')]
BIG = ('نسا!', 'هرب!'); FB = 'C:/Windows/Fonts/tahomabd.ttf'; CC = {}
def caption(s, k):
    "one phrase: cream letters, dark edge, soft shadow; k 0..1 pop-in"
    if s not in CC:
        big = s in BIG; fs = 250 if big else 88; f = ImageFont.truetype(FB, fs); wd = s.split(); lines = [s] if f.getlength(get_display(arabic_reshaper.reshape(s))) < 930 else [' '.join(wd[:(len(wd) + 1) // 2]), ' '.join(wd[(len(wd) + 1) // 2:])]
        im = Image.new('L', (W_, 420)); ed = Image.new('L', (W_, 420)); y0 = 210 - (len(lines) - 1) * fs * .66
        for i, l in enumerate(lines):
            t = get_display(arabic_reshaper.reshape(l)); p = (W_ / 2, y0 + i * fs * 1.32); ImageDraw.Draw(im).text(p, t, font=f, fill=255, anchor='mm'); ImageDraw.Draw(ed).text(p, t, font=f, fill=255, anchor='mm', stroke_width=9 if not big else 14, stroke_fill=255)
        CC[s] = (np.asarray(im, np.float32) / 255, np.maximum(np.asarray(ed, np.float32) / 255, np.asarray(ed.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255 * .8))
    a, e = CC[s]; z = .86 + .14 * k; M = cv2.getRotationMatrix2D((W_ / 2, 210), 0, z); return cv2.warpAffine(a, M, (W_, 420)) * min(1, k * 1.5), cv2.warpAffine(e, M, (W_, 420)) * min(1, k * 1.5)
def job(a):
    sh, f, g = a; p = f'{H}/exr/{sh}_{f:03d}.exr'; out = f'{H}/fin/{g:04d}.png'
    F = OpenEXR.File(p, separate_channels=True); ch = {}
    for q in F.parts: ch.update({k.split('.', 1)[1]: v.pixels.astype(np.float32) for k, v in q.channels.items()})
    c = np.minimum(np.dstack([ch['Combined.' + k] for k in 'RGB']), 14); z = ch['Depth.Z']; big = 'giant' in next(s for s in SHOTS if s[0] == sh)[3]; t = (g - 1) / 12
    if sh == 'scope': c = np.roll(c, 360, 0); z = np.roll(z, 360, 0); c[:360] = 0                                                            # lift the view to his face
    if big:                                                                                                                     # air between us and him: this is what makes him kilometres high
        d = np.where(z > 1e4, 900, z); k = (1 - np.exp(-np.maximum(d - 40, 0) / HAZE.get(sh, 1100)))[..., None]; lo = smooth(.25, 1.0, YY / H_)[..., None]; c = c * (1 - .75 * k) + k * .75 * (np.float32([.016, .034, .060]) * (1 - lo) + np.float32([.085, .050, .030]) * lo)
    if sh == 'open': c = c * (1 - smooth(2.15, 2.6, t - 59.667)) 
    b = cv2.resize(np.maximum(c - .9, 0), (270, 480), interpolation=cv2.INTER_AREA); gl = sum(cv2.GaussianBlur(b, (0, 0), s) * w for s, w in ((3, .5), (10, .38), (34, .30))); c = c + cv2.resize(gl, (W_, H_)) * .5
    x = c * EXPO.get(sh, .58 if big else 1.0); i = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2); l = i.mean(2, keepdims=True); i = np.clip(l + (i - l) * 1.12, 0, 1); i = i * (1 - .35 * smooth(.45, 1.15, np.hypot((XX / W_ - .5) * 1.25, (YY / H_ - .5) * 1.5))[..., None])
    if sh == 'scope': sx, sy = W_ / 2 + 10 * math.sin(t * 2.1), 900 + 8 * math.sin(t * 2.9); r = np.hypot(XX - sx, YY - sy); i = i * smooth(508, 486, r)[..., None]; i += (smooth(486, 500, r) * smooth(516, 502, r))[..., None] * np.float32([.10, .07, .03]); m = ((np.abs(XX - sx) < 1.5) | (np.abs(YY - sy) < 1.5)) & (r < 486); i[m] *= .45
    i = i + cv2.GaussianBlur(np.random.default_rng(g).normal(0, .018, (H_, W_)).astype(np.float32), (0, 0), .7)[..., None]
    for a0, a1, s in CAP:
        if a0 - .02 <= t < a1:
            al, ed = caption(s, min(1, (t - a0 + .09) / .17)); y = 1690 if sh == 'walker' else 1650 if sh == 'name' else (1400 if s not in BIG else 1330); jx = int(7 * math.sin(g * 2.3)) if s in BIG else 0; al, ed = np.roll(al, jx, 1), np.roll(ed, jx, 1); col = np.float32([1, .30, .10]) if s in BIG else np.float32([.99, .94, .84]); R = i[y - 210:y + 210]; i[y - 210:y + 210] = (R * (1 - ed[..., None] * .92)) * (1 - al[..., None]) + col * al[..., None]
    cv2.imwrite(out, (np.clip(i, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); return g
if __name__ == '__main__':
    os.makedirs(H + '/fin', exist_ok=True); only = sys.argv[1].split(',') if len(sys.argv) > 1 else [s[0] for s in SHOTS]; J = []
    for n, a, b, *_ in SHOTS:
        if n in only: J += [(n, k + 1, round(a * 12) + 1 + k) for k in range(round(b * 12) - round(a * 12)) if os.path.exists(f'{H}/exr/{n}_{k + 1:03d}.exr')]
    with Pool(8) as p: print(len(list(p.imap_unordered(job, J))), 'frames')
