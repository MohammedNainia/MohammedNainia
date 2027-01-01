"""contact sheets of every shot, one process per part"""
import sys, subprocess
from PIL import Image
import anim
if len(sys.argv) > 2:
    i, n = int(sys.argv[1]), int(sys.argv[2])
    for j, (a, s) in enumerate(anim.SHOTS):
        if j % n == i:
            for q, f in ((0, .3), (1, .82)):
                try: anim.frame(a + anim.DUR[s] * f).resize((480, 270)).save(f'out/check/s_{j:03d}_{q}.jpg', quality=88)
                except Exception as e: print(s, q, repr(e))
else:
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', 'allshots.py', str(i), '14']) for i in range(14)]; [p.wait() for p in ps]
    from PIL import ImageDraw
    N = len(anim.SHOTS)
    for k in range(0, N, 20):
        S = Image.new('RGB', (4 * 484, 10 * 274))
        for q, j in enumerate(range(k, min(N, k + 20))):
            for z in (0, 1): im = Image.open(f'out/check/s_{j:03d}_{z}.jpg'); ImageDraw.Draw(im).text((4, 4), anim.SHOTS[j][1] + ' %.1f' % anim.SHOTS[j][0], fill=(255, 255, 0)); S.paste(im, (((q % 2) * 2 + z) * 484, (q // 2) * 274))
        S.save(f'out/check/all{k // 20}.jpg', quality=85)
