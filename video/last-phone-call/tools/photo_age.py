from PIL import Image, ImageFilter, ImageDraw
import numpy as np
im=Image.open('/opt/tlpc/work/photo_raw.jpg').convert('RGB'); W,H=im.size; h=int(W*.90*1008/720); y=int(H*.13); im=im.crop((int(W*.06),y,int(W*.96),y+h)).resize((720,1008),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1))
a=np.asarray(im).astype(float)/255; r=np.random.default_rng(4)
g=a.mean(2,keepdims=True); a=a*.62+g*np.array([1.10,.93,.70])*.38; a=.09+a*.92
n=np.asarray(Image.fromarray((r.random((16,12))*255).astype('uint8')).resize((720,1008),Image.BICUBIC))/255.; a*=(.86+.24*n[...,None])
Y,X=np.mgrid[0:1008,0:720]; e=np.minimum(np.minimum(X,719-X),np.minimum(Y,1007-Y)); a+=np.exp(-e/40.)[...,None]*np.array([.16,.10,.03])
a+=r.normal(0,.018,a.shape); im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
for _ in range(26):
    x,y=r.integers(0,720),r.integers(0,1008); l=r.integers(20,160); an=r.normal(1.5,.5); d.line([(x,y),(x+l*np.cos(an),y+l*np.sin(an))],fill=(235,225,200,int(r.integers(30,90))),width=1)
d.line([(0,640),(240,628),(720,652)],fill=(240,228,200,110),width=2)
o=Image.new('RGB',(720,1008),(214,202,174)); o.paste(im.resize((656,944)),(32,32)); o.save('/home/user/Claude/video/last-phone-call/assets/photo.webp',quality=90)
