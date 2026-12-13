import sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
t,root=sys.argv[1:3]; W=(176,36)
def finish(n):
    a=np.array(Image.open(f'{t}/{n}.png')); m=a[...,3]>0
    nb=N.convolve(m.astype(int),np.array([[0,1,0],[1,0,1],[0,1,0]]),mode='constant'); m&=~((nb<=1)&(a[...,:3].sum(2)>60))     # (loose single px)
    r,g,b=[a[...,i].astype(int) for i in range(3)]
    if n=='cut-old':                                # (blue specks in his moustache and collar)
        k=m&(b>r+20); k[34-0:]=False; k[:, :93+0]=k[:, :93]; ys,xs=np.nonzero(k)
        for y,x in zip(ys,xs):
            if y<27 and x<107 and not (x>101 and y>19): v=int((r[y,x]+g[y,x]+b[y,x])/3); a[y,x,:3]=(v,v,v)
    dark=a[...,:3].sum(2)<150; out=N.binary_dilation(m&~dark,[[0,1,0],[1,1,1],[0,1,0]])&~m
    a[out]=(14,10,18,255); a[~(m|out)]=0; i=Image.fromarray(a); i.save(f'{t}/{n}-done.png'); return i
young,old=finish('cut-young'),finish('cut-old'); sofa=Image.open(t+'/sofa-tilt-16.png')
bg=Image.open(t+'/sofa-bare.png').convert('RGBA')
def at(i,dx,dy): bg.alpha_composite(i,(W[0]+dx,W[1]+dy))
at(old,0,-6); bg.alpha_composite(sofa,(204+10,69-8)); at(young,8,2)
H=Image.open(root+'/assets/sprites/her.png').convert('RGBA').crop((0,0,84,84)); bg.alpha_composite(H,(150-42,164-84+1))
bg.crop((105,30,405,180)).resize((1200,600),0).convert('RGB').save(t+'/10ad-sofa-art.png')
bg.crop((175,32,320,172)).resize((1160,1120),0).convert('RGB').save(t+'/10ad-sofa-art-close.png')
