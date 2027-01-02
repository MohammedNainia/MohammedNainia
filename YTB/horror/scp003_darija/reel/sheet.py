import cv2,numpy as np,sys,os,glob
from grade import grade
im=[]; o=sys.argv[1]; n=int(sys.argv[2])
for x in sys.argv[3:]:
    s=x.split(':')[0]
    for f in x.split(':')[1].split(','):
        p=f'test/{s}_{int(f):03d}.exr'
        if not os.path.exists(p): im.append(np.zeros((640,360,3),np.uint8)); cv2.putText(im[-1],f'MISSING {s} {f}',(6,320),0,.6,(0,0,255),2); continue
        i=(np.clip(grade(p,s,1,540,960),0,1)[...,::-1]*255).astype(np.uint8); i=cv2.resize(i,(360,640),interpolation=cv2.INTER_AREA).copy(); cv2.putText(i,f'{s} {f}',(6,20),0,.55,(0,255,255),2); im.append(i)
while len(im)%n: im.append(np.zeros_like(im[0]))
cv2.imwrite(o,np.vstack([np.hstack(im[k:k+n]) for k in range(0,len(im),n)]))
