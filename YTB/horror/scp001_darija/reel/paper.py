import arabic_reshaper, numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T=lambda s:get_display(arabic_reshaper.reshape(s)); W,H=1050,1400
im=Image.new('RGB',(W,H),(190,166,122)); d=ImageDraw.Draw(im); F=lambda n:ImageFont.truetype('C:/Windows/Fonts/tahomabd.ttf',n); ink=(38,24,18); red=(130,14,8)
d.rectangle((50,50,W-50,H-50),outline=ink,width=6); t=lambda y,s,n,c=ink:d.text((W/2,y),T(s),font=F(n),fill=c,anchor='mm')
t(165,'رسالة',100); d.line((140,255,W-140,255),fill=ink,width=5); t(410,'العملاق مشى.',128); t(600,'الباب تحل.',128); d.line((140,735,W-140,735),fill=ink,width=5); t(895,'من: ياسين',128,red); t(1180,'التاريخ: غدا',122,red)
n=np.random.default_rng(1); a=np.asarray(im).astype(float); a*=1+.12*np.asarray(Image.fromarray((n.random((70,52))*255).astype('uint8')).resize((W,H),3)).astype(float)[...,None]/255-.06; a+=n.normal(0,5,a.shape); Image.fromarray(a.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)).save('paper.png')
