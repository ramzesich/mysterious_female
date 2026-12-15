from PIL import Image
import numpy as np
p=np.array(Image.open('gen/lady1.png').convert('RGBA')); s=np.array(Image.open('sofa-set.png').convert('RGBA'))
dif=np.abs(p.astype(int)-s.astype(int)).sum(2)>70
from scipy import ndimage as nd
lab,c=nd.label(dif,np.ones((3,3))); sz=nd.sum(dif,lab,range(1,c+1)); m=lab==(1+int(np.argmax(sz))); m=nd.binary_fill_holes(m)
ys,xs=np.where(m); print('lady',xs.min(),xs.max(),ys.min(),ys.max())
her=np.zeros_like(p); her[m]=p[m]
out=s.copy(); N=8
# the lower part (from row 45) as it is, the upper one 8 px lower over it: 8 rows of her trunk gone
low=her.copy(); low[:46]=0
up=np.zeros_like(her); up[N:]=her[:-N]; up[47:]=0 if False else up[47:]
cut=her.copy(); cut[38:]=0; up=np.zeros_like(her); up[N:]=cut[:-N]
for L in (low,up):
    a=L[...,3]>0; out[a]=L[a]
im=Image.fromarray(out); im.save('lady-rough2.png'); z=Image.new('RGB',(84*7,72*7),(54,38,60)); q=im.resize((84*7,72*7),0); z.paste(q,(0,0),q); z.save('lady-rough2-7x.png'); print(im.getbbox())
