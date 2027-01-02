"""whole film as three contact sheets"""
import cv2, numpy as np
for p, (a, b) in enumerate(((1, 336), (337, 672), (673, 1008))):
    g = list(range(a, b + 1, 8)); ims = [cv2.putText(cv2.resize(cv2.imread(f'fin/{k:04d}.png'), (180, 320)), str(k), (4, 14), 0, .45, (0, 255, 255), 1) for k in g]
    ims += [np.zeros_like(ims[0])] * (-len(ims) % 11); cv2.imwrite(f's{p}.jpg', np.vstack([np.hstack(ims[i:i + 11]) for i in range(0, len(ims), 11)]))
