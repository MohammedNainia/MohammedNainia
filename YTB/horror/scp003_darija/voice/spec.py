import fetch as F, numpy as np, subprocess, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S=[('raw/p1.mp3',4.3,5.4,'OLD tbred'),('raw/t1.mp3',1.45,2.4,'t1'),('raw/t2.mp3',1.45,2.4,'t2'),('raw/t3.mp3',1.45,2.45,'t3'),('raw/p12.mp3',1.5,2.5,'OLD nbred'),('raw/n1.mp3',1.45,2.45,'n1'),('raw/n2.mp3',1.45,2.45,'n2'),('raw/n3.mp3',1.45,2.45,'n3'),('takes/m1b_107.wav',.7,1.8,'OLD mom'),('takes/m1d_207.wav',.5,1.35,'d207'),('takes/m1c_207.wav',.5,1.25,'c207'),('takes/m1e_207.wav',.5,1.25,'e207')]
fig,ax=plt.subplots(3,4,figsize=(22,15))
for a,(f,s,e,n) in zip(ax.flat,S):
    x=np.frombuffer(subprocess.run([F.M.FF,'-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32); y=x[int(s*16000):int(e*16000)]
    a.specgram(y+1e-6,NFFT=160,noverlap=144,Fs=16000,cmap='magma',vmin=-130,vmax=-40); a.set_ylim(0,5000); a.set_title(n); a.set_xticks(np.arange(0,e-s,.1))
plt.tight_layout(); plt.savefig('raw/spec.png',dpi=65)
