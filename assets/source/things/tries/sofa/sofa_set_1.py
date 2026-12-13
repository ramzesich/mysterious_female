import sys,numpy as np
from PIL import Image,ImageDraw
t,root=sys.argv[1:3]; G=(0,200,60,255); P=root+'/assets/source/people/'; W=(176,36,336,172)
g=Image.new('RGBA',(160,136),G); d=ImageDraw.Draw(g)
TR=[(round(180+9.72*n),156-8*n) for n in range(16)]
for x0,y in TR:
    a,b=x0-W[0],y-W[1]
    d.rectangle((a,b,a+9,min(127,b+13)),fill=(220,208,186,255)); d.rectangle((a,b,a+8,b+2),fill=(24,118,130,255))
g.save(t+'/sofa-steps.png')
s=Image.open(t+'/sofa-tilt-16.png'); A=np.array(s); M=A[...,3]>0; ly=np.nonzero(M.any(1))[0][-1]+1; lx=int(np.nonzero(M[ly-2])[0].mean()); rx=np.nonzero(M.any(0))[0][-1]-2; ry=np.nonzero(M[:,rx])[0][-1]+1; print(s.size,'left foot',lx,ly,'right',rx,ry)
n=4; X0=TR[n][0]+4-lx; Y0=TR[n][1]-ly; print('sofa at',X0,Y0,'right foot lands',X0+rx,Y0+ry,[q for q in TR if q[0]<=X0+rx][-1])
g.alpha_composite(s,(X0-W[0],Y0-W[1])); g.save(t+'/sofa-set-empty.png')
def put(i,x,foot): i=i.crop(i.getbbox()); g.alpha_composite(i,(round(x-i.width/2)-W[0],max(0,round(foot-i.height)-W[1])),(0,max(0,-(round(foot-i.height)-W[1]))))
put(Image.open(P+'sofa_young-raw/rotations/east.png').convert('RGBA'),TR[1][0]+5,TR[1][1]+1)
put(Image.open(P+'sofa_old-raw/rotations/west.png').convert('RGBA'),TR[10][0]+6,TR[8][1]+1)
g.save(t+'/sofa-set.png'); g.resize((960,816),0).convert('RGB').save(t+'/sofa-set-x.png')
