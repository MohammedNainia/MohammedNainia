"""EXR -> finished frames with the Darija words.  py post.py [shot,shot]  -> fin/0001.png ... (global frame numbers, 12 fps)"""
import os, sys, math, numpy as np, cv2, arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
from grade import grade
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 1080, 1920; exec(open(H + '/shots.py', encoding='utf8').read())
L_ = [(0, 'هاد الكرسي كان بنادم'), (1.6, 'سميتو كريم'), (2.8, 'وكان صاحبي'), (4.2, 'من السما طاحت واحد الكورة ديال اللحم'), (6.5, 'قد الدار'), (7.4, 'فيها باب ديال الحديد'), (8.8, 'ومورا الباب'), (9.7, 'كاين بيت'), (10.6, 'تلفازة'), (11.4, 'زربية'), (12.2, 'وضو شاعل'), (13.0, 'فيه كلشي'), (14.0, 'غير الراديو اللي ما كاينش'), (15.5, 'وفيه شرجم'), (16.6, 'ولكن من برا'), (17.6, 'ما كاين حتى شرجم'), (19.4, 'سبعة ديال الناس دخلو'), (20.9, 'حتى واحد ما خرج'), (22.2, 'وكل مرة كيغبر شي واحد'), (24.0, 'كتزاد فالبيت شي حاجة جديدة'), (25.8, 'جربو يدخلو ليه الفيران'), (27.3, 'والقرودة'), (28.2, 'والو'), (28.9, 'هاد البيت باغي غير بنادم'), (30.9, 'وباغيه حي'), (32.1, 'كريم كان هو السابع'), (33.8, 'وفديك الليلة'), (34.8, 'بان الكرسي', 35.9), (36.2, 'عندنا قانون واحد'), (37.6, 'ما تطلقش من يد صاحبك'), (39.1, 'حيت لداخل'), (40.1, 'عينيك كيكدبو عليك'), (41.5, 'شديت فيد سعيد'), (42.8, 'ودخلنا', 43.7), (44.2, 'البيت كان سخون'), (45.8, 'والحيوط كيتنفسو'), (47.3, 'قسيت الزربية'), (48.6, 'ماشي صوف'), (49.5, 'شعر ديال بنادم'), (50.9, 'وفالقنت'), (51.9, 'كاينين ربعة ديال اللعب ديال الدراري الصغار'), (54.4, 'وحنا...'), (55.2, 'عمرنا ما دخلنا شي دري'), (57.1, 'قسيت الكرسي'), (58.2, 'ماشي خشب'), (59.0, 'عظم'), (59.8, 'وفيه الخاتم ديال كريم', 61.6), (62.0, 'سعيد...'), (63.0, 'هادا كريم', 64.2), (65.2, 'حمزة!', None, 1), (66.3, 'فين نتا؟', 67.1, 1), (67.3, 'أنا حداك'), (68.4, 'شاد فيدك', 69.5), (70.1, 'حمزة...', None, 1), (71.0, 'أنا برا', 72.0, 1), (72.4, 'نتا طلقتي من يدي قدام الباب', 74.7, 1), (76.6, 'واليد اللي شاد...'), (78.1, 'زيرات عليا', 79.5), (80.9, 'جريت للباب'), (82.3, 'الباب ما بقاش'), (83.5, 'بقا غير الشرجم'), (84.8, 'ومنو بان ليا سعيد'), (86.3, 'كنضرب فالزاج'), (87.3, 'وكنغوت'), (88.5, 'كيشوف فيا...'), (89.5, 'وما كيشوفنيش', 90.8), (92.6, 'فالصباح، حليت الباب', None, 2), (94.3, 'حمزة ما كاينش', 95.7, 2), (96.0, 'ولكن فالبيت', None, 2), (97.6, 'كاين واحد الراديو جديد', 99.3, 2), (100.6, 'هاد الكرسي كان بنادم', None, 1), (102.2, 'سميتو كريم', None, 1), (103.3, 'وكان صاحبي', 104.5, 1)]
CAP = [(l[0], l[2] if len(l) > 2 and l[2] else L_[i + 1][0], l[1], l[3] if len(l) > 3 else 0) for i, l in enumerate(L_)]
COL = {0: (.99, .94, .84), 1: (1, .62, .24), 2: (.62, .93, .90)}                                  # Hamza cream, through the radio amber, Said teal
BIG = ('عظم', 'زيرات عليا', 'حمزة!'); YP = {'whisper': 1480, 'call3': 1620, 'call1': 1570, 'chair3': 1560, 'table': 1620, 'dial': 1640}; FB = 'C:/Windows/Fonts/tahomabd.ttf'; CC = {}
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
