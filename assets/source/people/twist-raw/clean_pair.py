import os
from PIL import Image
import numpy as np
from scipy import ndimage as nd
SRC={'twist':[('up5',i) for i in range(6)],'down':[('dn31',i) for i in range(1,8)],'low':[('lo5',i) for i in range(12)]}
def frames():
    out={}
    for k,v in SRC.items():
        out[k]=[]
        for n,i in v:
            a=np.array(Image.open(f'gen/{n}/{i}.png').convert('RGBA')); m=a[...,3]>0
            lab,c=nd.label(m,np.ones((3,3))); sz=nd.sum(m,lab,range(1,c+1))
            for j,s in enumerate(sz,1):
                if s<12: print(k,n,i,'speck',int(s),np.argwhere(lab==j)[0]); a[lab==j]=0
            out[k].append(Image.fromarray(a))
    return out
