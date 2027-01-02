# py strip.py out.jpg cols f1,f2,... | a-b:step   contact sheet of finished frames
import cv2,numpy as np,sys
fs=[]
for q in sys.argv[3].split(','):
    if '-' in q: r,s=q.split(':'); a,b=map(int,r.split('-')); fs+=range(a,b+1,int(s))
    else: fs.append(int(q))
n=int(sys.argv[2]); im=[]
for f in fs: i=cv2.imread('fin/%04d.png'%f); i=np.zeros((1920,1080,3),np.uint8) if i is None else i; i=cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA).copy(); cv2.putText(i,str(f),(5,18),0,.5,(0,255,255),1); im.append(i)
while len(im)%n: im.append(np.zeros_like(im[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[k:k+n]) for k in range(0,len(im),n)]))
