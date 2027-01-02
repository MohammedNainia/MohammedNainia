import cv2, numpy as np
from grade import grade
for n, y in (('ph_kids', 190), ('ph_yo', 130)):
    i = np.clip(grade(f'test/{n}_001.exr', n, 1, 540, 960), 0, 1)[int(y*1.5):int(y*1.5)+695]; g = i.mean(2, keepdims=True); i = (i * .45 + g * .55) * np.float32((1.06, 1.0, .88)) if n == 'ph_kids' else g * np.float32((1.0, .97, .90)) * 1.05
    cv2.imwrite(n + '.png', (np.clip(i, 0, 1)[..., ::-1] * 255).astype(np.uint8))
