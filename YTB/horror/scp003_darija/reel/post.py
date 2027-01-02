"""EXR -> finished frames with the Darija words.  py post.py [shot,shot]  -> fin/0001.png ... (global frame numbers, 12 fps)"""
import os, sys, math, numpy as np, cv2, arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
from grade import grade
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 1080, 1920; exec(open(H + '/shots.py', encoding='utf8').read())
L_ = [(0, 'هاد اللوحة'), (.72, 'مصنوعة من الضفار'), (1.85, 'والشعر'), (2.8, 'وأهم حاجة...'), (3.95, 'ما تبردش', 5.2), (5.4, 'قدم من أي كمبيوتر فالعالم'), (7.3, 'وما صاوبها حتى واحد'), (8.9, 'كبرات بوحدها', 9.95), (10.05, 'إلا نزلات الحرارة على 35'), (11.85, 'كتفيق'), (12.7, 'وكتبدا تاكل'), (14.0, 'الحديد'), (14.9, 'الحجر'), (15.55, 'كلشي', 16.3), (16.5, 'أنا كنعس عليها بالليل'), (18.0, 'وعندنا قانون واحد', 19.1), (20.4, 'حط عليها يدك'), (21.4, 'وما تحيدهاش'), (22.45, 'حيت إلا قاست شي حاجة حية'), (24.05, 'كتوقف الماكلة'), (25.25, 'وكتبدا تقراها'), (26.25, 'بحال شي كتاب', 27.3), (27.7, 'وواحد الليلة...'), (28.9, 'تقطع الضو', 29.95), (30.05, '40'), (30.72, '37'), (31.8, '35', 33.2), (33.5, 'سمعتها كتاكل فالطبلة'), (35.1, 'جريت'), (35.9, 'وحطيت عليها يدي'), (37.1, 'اليد اللي فيها واحد الجرح قديم', 39.3), (40.1, 'وقفات', 41.0), (41.3, 'ومن بعد'), (42.1, 'الشعر بدا كيطلع مع صباعي', 44.2), (44.95, 'وليدي...', None, 2), (45.9, 'واش بردتي؟', 47.3, 2), (47.5, 'هادا صوت الوالدة'), (48.9, 'والوالدة...'), (50.0, 'ميتة هادي عشر سنين', 51.7), (51.95, 'ما تحيدش يدك', None, 2), (53.3, 'قربت نكمل', 54.8, 2), (55.2, 'ومن وسط اللوحة'), (56.35, 'خرجات يد'), (57.45, 'بحال يدي'), (58.5, 'غير ما فيهاش الجرح', 59.9), (62.55, 'عادل!', None, 1), (63.2, 'صافي، الضو رجع', None, 1), (64.25, 'حيد يدك', 65.3, 1), (65.5, 'حيدت يدي'), (66.75, 'كلشي عادي'), (67.7, 'ومشيت للدار'), (68.75, 'غسلت يدي...'), (69.9, 'والجرح ما كاينش', 71.5), (71.95, 'عاد فهمت'), (73.1, 'عادل الحقيقي...'), (74.35, 'باقي تما', 76.0), (77.45, 'دابا أنا ساكن فدارو'), (79.0, 'مع بنتو', 79.95), (80.15, 'بابا!', None, 3), (80.8, 'علاش يدك باردة هاكا؟', 82.6, 3), (83.2, 'وأهم حاجة...'), (84.6, 'ما نبردش', 86.08)]
CAP = [(l[0], l[2] if len(l) > 2 and l[2] else L_[i + 1][0], l[1], l[3] if len(l) > 3 else 0) for i, l in enumerate(L_)]
COL = {0: (.99, .94, .84), 1: (1, .62, .24), 2: (.60, .90, 1), 3: (1, .66, .70)}                # Adil cream, radio amber, the voice ice blue, the girl pink
BIG = ('ما تبردش', 'ما نبردش', '40', '37', '35', 'وقفات', 'باقي تما', 'تقطع الضو'); YP = {'sign': 1670, 'kid': 1500, 'last': 1630}; FB = 'C:/Windows/Fonts/tahomabd.ttf'; CC = {}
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
