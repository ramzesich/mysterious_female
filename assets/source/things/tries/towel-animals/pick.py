import sys,numpy as np,os
from PIL import Image,ImageDraw
from scipy import ndimage as N
d=sys.argv[1]; root=sys.argv[2]; W=sys.argv[3]
P=[('elephant',23,0,[(15,8),(20,8)]),('bear',54,0,[(10,6),(16,6)]),('swan',50,0,[]),('turtle',5,1,[(25,15)]),('dragon',5,0,[(32,5)]),('anteater',17,0,[(32,6)]),('alligator',3,0,[(29,6)])]
out={}
for n,k,f,E in P:
    a=np.array(Image.open(f'{d}/tries/{n}2/{k:02d}.png')); m=a[...,3]>127
    l,c=N.label(m,np.ones((3,3))); m=l==1+np.argmax(N.sum(m,l,range(1,c+1)))
    while m[np.nonzero(m.any(1))[0][-1]].sum()<5: m[np.nonzero(m.any(1))[0][-1]]=False
    g=a[...,:3].mean(2)
    edge=m&~N.binary_erosion(m,[[0,1,0],[1,1,1],[0,1,0]]); inn=m&~edge
    v=np.clip(g,0,255); v=np.where(inn&(v<118),118,v); v=np.where(v>232,255,v)   # (whites pure white)
    t=(255-v); o=np.zeros(m.shape+(4,),np.uint8)
    for i,s in enumerate((1.08,.98,.80)): o[...,i]=np.clip(255-t*s,0,255)
    o[edge,:3]=(74,84,107); o[...,3]=m*255
    im=Image.fromarray(o); im=im.crop(im.getbbox())
    if f: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    for e in E: im.putpixel(e,(30,30,44,255))
    im.save(f'{d}/pick/{n}.png'); out[n]=im
z=9; s=Image.new('RGBA',(1300,740),(222,205,180,255)); x=20;y=0; dr=ImageDraw.Draw(s)
for n,im in out.items():
    b=im.resize((im.width*z,im.height*z),0)
    if x+b.width>1290: x=20; y+=370
    s.alpha_composite(b,(x,y+320-b.height)); dr.text((x,y+326),n,fill='black'); x+=b.width+30
s.convert('RGB').save(d+'/picks.png')
# in the corridor, beside her, at the game's px (x3)
st=Image.open(W+'/deck10end-strip.png').convert('RGBA'); X=lambda m:int((m-226)*48)
bg=st.crop((X(232.6),30,X(242),165)); H=Image.open(root+'/assets/sprites/her.png').convert('RGBA').crop((0,0,84,84))
floor=120
def put(im,cx): bg.alpha_composite(im,(int(cx-im.width/2),floor-im.height))
clean=st.crop((X(236.1),30,X(237.0),165))   # bare wall over the kid, the carts
for xx in (0,43,86): pass
x=30; bg.alpha_composite(H,(x-42,floor-84)); x=62
for n,im in out.items(): put(im,x+im.width/2); x+=im.width+12
print(x,bg.size); bg=bg.resize((bg.width*3,bg.height*3),0); bg.convert('RGB').save(d+'/picks-corridor.png')
