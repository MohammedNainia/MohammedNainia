"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P scene.py -- --stills $1 --res ${2:-540 960} --samples ${3:-24} --out test > t.log 2>&1; grep -a "Error\|line " t.log | head; grep -ac STILL t.log
py -c "
import cv2,numpy as np
cv2.imwrite('sheet.jpg',np.hstack([cv2.imread('test/still_%04d.png'%int(i)) for i in '$1'.split(',')]))"
