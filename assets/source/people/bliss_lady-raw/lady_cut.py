from PIL import Image
import numpy as np
from scipy import ndimage as nd
p=np.array(Image.open('gen/ladyb1.png').convert('RGBA')); s=np.array(Image.open('sofa-set.png').convert('RGBA'))
d=np.abs(p.astype(int)-s.astype(int)).sum(2)>48; d&=p[...,3]>0
lab,c=nd.label(d); sz=nd.sum(d,lab,range(1,c+1)); m=lab==(1+int(np.argmax(sz))); m=nd.binary_fill_holes(m)
# the glass is a piece of its own where its stem meets the hand: pieces of 6 px or more near her
for j,z in enumerate(sz,1):
    ys,xs=np.where(lab==j)
    if z>=5 and xs.min()>=36: m|=lab==j
m=nd.binary_fill_holes(m)
o=np.zeros_like(p); o[m]=p[m]
# loose pixels off
lab,c=nd.label(o[...,3]>0,np.ones((3,3))); sz=nd.sum(o[...,3]>0,lab,range(1,c+1)); print('pieces',sorted(map(int,sz)))
for j,z in enumerate(sz,1):
    if z<6: o[lab==j]=0
Image.fromarray(o).save('lady-cut0.png')
k=10; im=Image.new('RGB',(2*46*k,52*k),(90,150,90)); a=Image.fromarray(o).crop((34,20,80,72)).resize((46*k,52*k),0); im.paste(a,(0,0),a)
b=Image.fromarray(s).copy(); b.alpha_composite(Image.fromarray(o)); b=b.crop((34,20,80,72)).resize((46*k,52*k),0); im.paste(b,(46*k,0),b); im.save('lady-cut0-10x.png')
