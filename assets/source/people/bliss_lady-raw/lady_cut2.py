from PIL import Image
import numpy as np
from scipy import ndimage as nd
o=np.array(Image.open('lady-cut0.png').convert('RGBA')); n=0
for y in range(39,72):
    for x in range(84):
        r,g,b,a=map(int,o[y,x])
        if a and 55<r<165 and g<62 and b<85 and b>g+6 and r-g>45: o[y,x]=0; n+=1
lab,c=nd.label(o[...,3]>0,np.ones((3,3))); sz=nd.sum(o[...,3]>0,lab,range(1,c+1)); print('burgundy px off',n,'pieces',sorted(map(int,sz)))
for j,z in enumerate(sz,1):
    if z<4: o[lab==j]=0
for y in range(66,71): print(y,[(x,tuple(o[y,x][:3])) for x in range(62,76) if o[y,x,3]])
Image.fromarray(o).save('lady-cut1.png')
