"""clean giant frame for the Facebook cover: same look as post.py, no words"""
import post, shutil, cv2, os
post.CAP.clear(); real = post.H + '/fin'; keep = {}
im = []
w = cv2.imwrite; cv2.imwrite = lambda p, i: w(p.replace('/fin/', '/cover/'), i)
for f in (6, 10, 12, 15): post.job(('face', f, 644 + f)); im.append(cv2.resize(cv2.imread(f'{post.H}/cover/{644+f:04d}.png'), (405, 720)))
w(post.H + '/check/cover4.jpg', cv2.hconcat(im))
