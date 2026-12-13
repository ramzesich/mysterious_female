import sys,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
d=sys.argv[1]; W=sys.argv[2]; o=d+'/fold/cut'; os.makedirs(o,exist_ok=True)
ref=np.array(Image.open(d+'/her-carry-back.png')); pal=np.unique(ref[ref[...,3]>0][:,:3],axis=0).astype(int)
hair=ref[40,41,:3]; fs=[]
for i in range(17):
    a=np.array(Image.open(f'{d}/fold/D/{i:02d}.png')).astype(int); g=(a[...,1]>a[...,0]+50)&(a[...,1]>a[...,2]+50); m=~g
    l,n=N.label(m,np.ones((3,3))); m=l==1+np.argmax(N.sum(m,l,range(1,n+1)))
    q=pal[np.argmin(((a[:,:,None,:]-pal[None,None])**2).sum(-1),-1)]
    f=np.zeros((96,96,4),np.uint8); f[...,:3]=q; f[...,3]=m*255
    # navy specks over the skirt are hair (the skirt starts at its first row 12 px wide)
    navy=(np.abs(q-np.array([50,51,83])).sum(-1)<12)&m
    ln,nn=N.label(navy); big=1+np.argmax(N.sum(navy,ln,range(1,nn+1))); skirt=ln==big; ytop=np.nonzero(skirt.any(1))[0][0]
    sp=navy&~skirt&(np.arange(96)[:,None]<ytop+2); f[sp,:3]=hair
    f=f[4:88,6:90]
    if i==11:
        A_=f[...,3]>0; c=N.binary_closing(A_,np.ones((5,1)))&~A_; c[:24]=0; c[36:]=0; f[c]=(*hair,255); print('mended',int(c.sum()))
    im=Image.fromarray(f); im.save(f'{o}/{i:02d}.png'); fs.append(im); print(i,int(sp.sum()),im.getbbox(),end=' ')
print()
ex=open(d+'/../cart_side_0.py').read(); ex=ex[:ex.index("N=Image.open")].replace("sys.argv[1:4]","('%s','.','%s')"%(d,W)).replace("int(sys.argv[4])","112")
G={}; exec(ex,G); X=G['X']; bg=G['bg']; im=G['im']; cx=X(241.0); foot=G['foot']; G['put'](bg,im,cx)
def scene(f): 
    s=bg.copy(); s.alpha_composite(f,(cx-7-42+ (0),foot-84)); return s.crop((X(238.7),44,X(242.3),164))
A=[scene(f) for f in fs]; big=[a.resize((a.width*4,a.height*4),0).convert('RGB') for a in A]
seq=[0]*4+list(range(1,15))+[16]*4
big_=[big[i] for i in seq]; big_[0].save(d+'/../10u-folding.gif',save_all=True,append_images=big_[1:],duration=110,loop=0)
z=3; b=(X(240.2)-X(238.7),20,X(241.8)-X(238.7),112); w,h=(b[2]-b[0])*z,(b[3]-b[1])*z
s=Image.new('RGB',(6*w,3*(h+12)),'white'); dr=ImageDraw.Draw(s)
for i,a in enumerate(A): x,y=i%6*w,i//6*(h+12); s.paste(a.convert('RGB').crop(b).resize((w,h),0),(x,y+12)); dr.text((x+2,y),str(i),fill='black')
s.save(d+'/../10u-folding-strip.png'); print(s.size)
