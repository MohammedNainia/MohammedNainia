py post.py $1; py - "$2" <<'P'
import cv2,numpy as np,sys
fs=[int(x) for x in sys.argv[1].split(',')]; im=[]
for f in fs: i=cv2.imread('fin/%04d.png'%f); im.append(cv2.resize(i,(324,576),interpolation=cv2.INTER_AREA) if i is not None else np.zeros((576,324,3),np.uint8))
while len(im)%8: im.append(np.zeros_like(im[0]))
cv2.imwrite('sheet4.jpg',np.vstack([np.hstack(im[k:k+8]) for k in range(0,len(im),8)]))
P
