for x in "$@"; do s=${x%%:*}; fr=${x#*:}; "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P reel.py -- --shot $s --frames $fr --res 540 960 --spp 20 --out test > t_$s.log 2>&1; echo "$s $(grep -a 'Error' t_$s.log | grep -v HIP | head -3) $(grep -ac FRAME t_$s.log)"; done
py - "$@" <<'P'
import cv2,numpy as np,sys,os
im=[]
for x in sys.argv[1:]:
    s,fr=x.split(':')
    for f in fr.split(','):
        p=f'test/{s}_{int(f):03d}.png'; i=cv2.imread(p) if os.path.exists(p) else np.zeros((960,540,3),np.uint8); i=cv2.resize(i,(324,576),interpolation=cv2.INTER_AREA); cv2.putText(i,f'{s} {f}',(6,22),0,.6,(0,255,255),2); im.append(i)
while len(im)%8: im.append(np.zeros_like(im[0]))
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(im[k:k+8]) for k in range(0,len(im),8)]))
P
