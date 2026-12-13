import sys,numpy as np
from PIL import Image
from collections import Counter
t,root=sys.argv[1:3]
def epx(a):
    h,w=a.shape; P=np.pad(a,1,mode='edge'); A=P[:-2,1:-1];B=P[1:-1,2:];C=P[1:-1,:-2];D=P[2:,1:-1]; o=np.repeat(np.repeat(a,2,0),2,1)
    o[0::2,0::2]=np.where((C==A)&(C!=D)&(A!=B),A,a); o[0::2,1::2]=np.where((A==B)&(A!=C)&(B!=D),B,a); o[1::2,0::2]=np.where((D==C)&(D!=B)&(C!=A),C,a); o[1::2,1::2]=np.where((B==D)&(B!=A)&(D!=C),D,a); return o
def tilt(im,ang):
    s=Image.new('RGBA',(96,96)); s.alpha_composite(im,((96-im.width)//2,(96-im.height)//2)); a=np.array(s); a[a[...,3]<128]=0
    c,idx=np.unique(a.reshape(-1,4),axis=0,return_inverse=True); x=idx.reshape(96,96)
    for _ in range(3): x=epx(x)
    H=x.shape[0]; th=np.deg2rad(ang); yy,xx=np.mgrid[0:H,0:H]-(H-1)/2
    u=np.rint(np.cos(th)*xx-np.sin(th)*yy+(H-1)/2).astype(int); v=np.rint(np.sin(th)*xx+np.cos(th)*yy+(H-1)/2).astype(int)
    ok=(u>=0)&(u<H)&(v>=0)&(v<H); b=np.full((H,H),x[0,0]); b[ok]=x[v[ok],u[ok]]; o=np.zeros((96,96,4),np.uint8)
    for y in range(96):
        for k in range(96):
            v=b[y*8+2:y*8+6,k*8+2:k*8+6].ravel(); o[y,k]=c[Counter(v).most_common(1)[0][0]]
    r=Image.fromarray(o); return r.crop(r.getbbox())
out=Image.new('RGBA',(1000,460),(181,94,74,255)); x=10
for n in (16,12):
    im=Image.open(f'{root}/assets/source/things/tries/sofa/{n:02d}.png').convert('RGBA'); r=tilt(im,45.5); r.save(f'{t}/sofa-tilt-{n}.png'); print(n,r.size); b=r.resize((r.width*7,r.height*7),0); out.alpha_composite(b,(x,5)); x+=b.width+20
out.convert('RGB').save(t+'/sofa-tilts.png')
s=Image.new('RGBA',(8*64*3,2*64*3+0),(181,94,74,255))
for j,q in enumerate(('sofa_young-raw','sofa_old-raw')):
    for i,d in enumerate(('south','south-east','east','north-east','north','north-west','west','south-west')):
        f=Image.open(f'{root}/assets/source/people/{q}/rotations/{d}.png').convert('RGBA'); s.alpha_composite(f.resize((192,192),0),(i*192,j*192))
s.convert('RGB').save(t+'/sofa-men.png')
