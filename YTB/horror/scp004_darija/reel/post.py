"""EXR -> finished frames with the Darija words.  py post.py [shot,shot]  -> fin/0001.png ... (global frame numbers, 12 fps)"""
import os, sys, math, numpy as np, cv2, arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
from grade import grade
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 1080, 1920; exec(open(H + '/shots.py', encoding='utf8').read())
L_ = [(0, 'ولادي دفنوني'), (1.4, 'عامين هادي'), (2.45, 'وأنا باقي حي', 3.95), (4.1, 'كلشي بدا من هاد الباب'), (5.45, 'عندو طناش ديال السوارت'), (7.1, 'عشرة'), (7.5, 'كيقطعوك طراف'), (8.62, 'وحدة'), (9.3, 'كتخرج ليك العقل'), (10.62, 'ووحدة...'), (11.4, 'كتدخلك لهنا', 12.6), (12.75, 'بيت ما فيه لا حيوط'), (14.2, 'لا سقف'), (14.85, 'غير الظلام'), (15.65, 'ساكنين فيه عشرة ديال الناس'), (17.55, 'وأنا معاهم'), (18.5, 'ممنوع نخرجو'), (19.7, 'قالو لعائلاتنا بلي متنا'), (21.45, 'وعطاوهم جثث مصنوعة'), (23.05, 'باش يدفنوها', 24.0), (24.3, 'وعندنا قانون واحد'), (25.75, 'ما تخرجش من الضو'), (27.2, 'أنا خرجت منو مرة وحدة'), (28.9, 'طارت ليا تصويرة ديال ولادي'), (30.35, 'وتبعتها'), (31.3, 'طفا ليا البيل'), (32.38, 'ورجعت', 33.2), (33.3, 'ومن داك النهار'), (34.37, 'حتى واحد ما بقا كيهضر معايا', 36.5), (36.68, 'وواحد الليلة'), (37.75, 'طفاو اللامبات كاملين', 39.6), (39.9, 'حتى واحد ما يتحرك!', None, 1), (41.2, 'حسبو!', 42.15, 1),
    (42.29, 'واحد', None, 2), (43.13, 'جوج', None, 2), (43.864, 'تلاتة', None, 2), (44.664, 'ربعة', None, 2), (45.288, 'خمسة', None, 2), (45.9, 'ستة', None, 2), (46.5, 'سبعة', None, 2), (47.088, 'تمنية', None, 2), (47.888, 'تسعود', None, 2), (48.45, 'عشرة', 49.5, 2), (50.62, 'حضاش', 52.2, 3), (53.05, 'شكون...', None, 1), (53.8, 'شكون قال حضاش؟', 55.4, 1), (55.6, '53 دقيقة فالظلام'), (57.55, 'وهوما كيحسو'), (58.7, 'بشي حد واقف حداهم', 60.4), (60.78, 'رجع الضو'), (61.72, 'وعاودو حسبو'), (62.75, 'عشرة', 63.4), (63.45, 'وأنا كنغوت'), (64.5, 'حضاش!'), (65.25, 'أنا هو حضاش!'), (66.65, 'وحتى واحد ما دار عندي', 68.7), (68.98, 'داك الساعة عرفت'), (70.5, 'الجثة اللي دفنو ولادي...'), (72.3, 'ما كانتش مصنوعة', 74.2), (74.5, 'هوما ماشي خايفين من الظلام'), (76.35, 'خايفين مني أنا', 78.4), (79.15, 'وأنا...'), (80.05, 'خايف'), (80.6, 'من هادا اللي ورايا', 82.3)]
CAP = [(l[0], l[2] if len(l) > 2 and l[2] else L_[i + 1][0], l[1], l[3] if len(l) > 3 else 0) for i, l in enumerate(L_)]
COL = {0: (.99, .94, .84), 1: (1, .62, .24), 2: (1, .30, .20), 3: (.60, .90, 1)}                # Youssef cream, the Chief amber, the count red, the eleventh voice ice blue
BIG = ('واحد', 'جوج', 'تلاتة', 'ربعة', 'خمسة', 'ستة', 'سبعة', 'تمنية', 'تسعود', 'عشرة', 'حضاش', 'حضاش!', 'حسبو!'); YP = {'grave': 1620, 'corpse': 1640, 'turn': 1690, 'letter': 1560, 'photo': 1560, 'know': 1600, 'mind': 1600}; FB = 'C:/Windows/Fonts/tahomabd.ttf'; CC = {}
def caption(s, k):
    if s not in CC:
        fs = 150 if s in BIG else 92; f = ImageFont.truetype(FB, fs); wd = s.split(); sh = lambda q: get_display(arabic_reshaper.reshape(q)); lines = [s] if f.getlength(sh(s)) < 930 else [' '.join(wd[:(len(wd) + 1) // 2]), ' '.join(wd[(len(wd) + 1) // 2:])]
        im = Image.new('L', (W_, 420)); ed = Image.new('L', (W_, 420)); y0 = 210 - (len(lines) - 1) * fs * .66
        for i, l in enumerate(lines): p = (W_ / 2, y0 + i * fs * 1.32); ImageDraw.Draw(im).text(p, sh(l), font=f, fill=255, anchor='mm'); ImageDraw.Draw(ed).text(p, sh(l), font=f, fill=255, anchor='mm', stroke_width=10, stroke_fill=255)
        CC[s] = (np.asarray(im, np.float32) / 255, np.maximum(np.asarray(ed, np.float32) / 255, np.asarray(ed.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255 * .8))
    a, e = CC[s]; z = .86 + .14 * k; M = cv2.getRotationMatrix2D((W_ / 2, 210), 0, z); return cv2.warpAffine(a, M, (W_, 420)) * min(1, k * 1.5), cv2.warpAffine(e, M, (W_, 420)) * min(1, k * 1.5)
def job(a):
    sh, f, g = a; t = (g - 1) / 12; i = grade(f'{H}/exr/{sh}_{f:03d}.exr', sh, g)
    for a0, a1, s, c in CAP:
        if a0 - .05 <= t < a1 - .05:
            al, ed = caption(s, min(1, (t - a0 + .13) / .17)); y = YP.get(sh, 1400); R = i[y - 210:y + 210]; i[y - 210:y + 210] = (R * (1 - ed[..., None] * .92)) * (1 - al[..., None]) + np.float32(COL[c]) * al[..., None]
    cv2.imwrite(f'{H}/fin/{g:04d}.png', (np.clip(i, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); return g
if __name__ == '__main__':
    os.makedirs(H + '/fin', exist_ok=True); only = sys.argv[1].split(',') if len(sys.argv) > 1 else [s[0] for s in SHOTS]; J = []
    for n, a, b, *_ in SHOTS:
        if n in only: J += [(n, k + 1, round(a * 12) + 1 + k) for k in range(round(b * 12) - round(a * 12)) if os.path.exists(f'{H}/exr/{n}_{k + 1:03d}.exr')]
    with Pool(8) as p: print(len(list(p.imap_unordered(job, J))), 'frames')
