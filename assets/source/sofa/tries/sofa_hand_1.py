import sys,numpy as np; from PIL import Image
from scipy import ndimage as N
t=sys.argv[1]
def cutg(n):
    a=np.array(Image.open(f'{t}/{n}.png').convert('RGB')).astype(int); m=~((a[...,1]>a[...,0]+45)&(a[...,1]>a[...,2]+45)); l,k=N.label(m,np.ones((3,3))); m=l==1+np.argmax(N.sum(m,l,range(1,k+1)))
    o=np.zeros((64,64,4),np.uint8); o[...,:3]=a; o[...,3]=m*255; return Image.fromarray(o)
e=cutg('old-e3'); e.save(t+'/old-scratch.png')
g=Image.new('RGBA',(160,136)); g.alpha_composite(e.crop((0,2+0,64,64)),(92-20,0)) if False else None
ox,oy=92-20,10-16-6
c=e.crop(e.getbbox()); bx=e.getbbox(); g.alpha_composite(c,(ox+bx[0],oy+bx[1])); print('head top at',oy+bx[1])
g.alpha_composite(Image.open(t+'/sofa-tilt-16.png'),(214-176,61-36)); y=Image.open(t+'/cut-young-done.png'); g.alpha_composite(y.crop((0,0,152,134)),(8,2)); g.save(t+'/sofa-still.png')
