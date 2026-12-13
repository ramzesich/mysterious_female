import sys,numpy as np
from PIL import Image
from scipy import ndimage as N
t=sys.argv[1]
def load(n): return np.array(Image.open(f'{t}/{n}.png').convert('RGB')).astype(int)
def hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; mx=a.max(2); mn=a.min(2); return r,g,b,mx,mn
def cut(a,box,own):
    r,g,b,mx,mn=hsv(a); green=(g>r+50)&(g>b+50)&(g>130); yellow=(r>140)&(g>95)&(b<95)&(r-b>90)&(g-b>45); teal=(np.abs(r-24)<22)&(np.abs(g-118)<26)&(np.abs(b-130)<26); cream=(mn>165)&(r-b>15)&(r>205)
    m=~green&~yellow&~cream
    if own!='old': m&=~teal
    B=np.zeros(m.shape,bool); B[box[1]:box[3],box[0]:box[2]]=True; m&=B
    l,n=N.label(m,np.ones((3,3))); k=1+np.argmax(N.sum(m,l,range(1,n+1))); m=l==k
    return m
def save(a,m,n):
    o=np.zeros(a.shape[:2]+(4,),np.uint8); o[...,:3]=a; o[...,3]=m*255; i=Image.fromarray(o); i.save(f'{t}/{n}.png'); return i
y=load('sofa-pose5'); my=cut(y,(0,45,43,112),'young'); o=load('sofa-pose1'); mo=cut(o,(88,8,120,56),'old')
iy=save(y,my,'cut-young'); io=save(o,mo,'cut-old'); s=Image.new('RGBA',(1500,700),(200,120,160,255))
for k,i in enumerate((iy,io)):
    c=i.crop(i.getbbox()); print(i.getbbox()); s.alpha_composite(c.resize((c.width*10,c.height*10),0),(20+k*600,10))
s.convert('RGB').save(t+'/cut-men.png')
# --- cleaned by hand-set boxes (each crop's own px) and put on one blue
def clean(a,m,drop,greens=True):
    x0,y0=np.nonzero(m.any(0))[0][0],np.nonzero(m.any(1))[0][0]; m=m.copy()
    for (x,y,X,Y,f) in drop:
        s=np.s_[y0+y:y0+Y+1,x0+x:x0+X+1]; sel=np.ones(m[s].shape,bool) if f is None else f(a[s]); m[s]&=~sel
    h=N.binary_fill_holes(m)&~m; r,g,b,mx,mn=hsv(a); bad=(g>r+25)&(g>b+25)
    l,n=N.label(h)
    for k in range(1,n+1):
        q=l==k
        if bad[q].mean()<.5: m|=q
    m&=~bad|N.binary_erosion(m,np.ones((3,3)))&False; l,n=N.label(m,np.ones((3,3))); m=l==1+np.argmax(N.sum(m,l,range(1,n+1))); return m
pale=lambda p:(p.min(2)>150); 
my2=clean(y,my,[(34,0,60,3,None),(29,21,60,33,None),(23,47,60,60,pale),(26,46,60,48,lambda p:(p[...,0]>80)&(p[...,1]>70)&(p[...,2]<60)),(0,53,1,55,None)])
mo2=clean(o,mo,[(26,20,40,24,lambda p:(p[...,2]>p[...,0]+60)&(p[...,1]>95)),(15,33,20,40,lambda p:(p[...,1]>p[...,0]+20)&(p[...,0]<60)&(p[...,2]<90)&(p[...,1]>p[...,2]-20)),(0,38,5,45,lambda p:p.max(2)-p.min(2)<25)])
ref=np.array(Image.open(sys.argv[2]+'/assets/source/people/sofa_young-raw/rotations/south.png').convert('RGBA')).astype(int); R=ref[ref[...,3]>0][:,:3]; R=R[(R[:,2]>R[:,0]+25)]; ramp=np.unique(R,axis=0); ramp=ramp[np.argsort(ramp.sum(1))]
def blues(a,m):
    a=a.copy(); r,g,b=a[...,0],a[...,1],a[...,2]; k=m&(b>r+18)&(b>=g-25)&((g>r+8)); L=a.sum(2); 
    for yy,xx in zip(*np.nonzero(k)): a[yy,xx]=ramp[np.argmin(np.abs(ramp.sum(1)-L[yy,xx]*(.97)))]
    return a
def yel(p): return ((p[...,0]>140)&(p[...,1]>100)&(p[...,2]<120)&(p[...,0]-p[...,2]>70)&(p[...,1]-p[...,2]>40))|((p[...,1]>p[...,0]+8))
yb=(51+12,51+17,30,36); q=np.zeros(my2.shape,bool); q[yb[0]:yb[1],yb[2]:yb[3]]=yel(y[yb[0]:yb[1],yb[2]:yb[3]]); my2&=~q
l,n=N.label(my2,np.ones((3,3))); my2=l==1+np.argmax(N.sum(my2,l,range(1,n+1)))
mo2[10+38:10+40,91:93]=False
y2,o2=blues(y,my2),blues(o,mo2); iy=save(y2,my2,'cut-young'); io=save(o2,mo2,'cut-old'); s=Image.new('RGBA',(1200,700),(200,120,160,255))
for k,i in enumerate((iy,io)):
    c=i.crop(i.getbbox()); print(i.getbbox()); s.alpha_composite(c.resize((c.width*10,c.height*10),0),(20+k*550,10))
s.convert('RGB').save(t+'/cut-men.png')
