from PIL import Image, ImageDraw
import numpy as np
exec(open('wash1.py',encoding='utf8').read().split("f2=ImageFont")[0])
o=np.array(Image.open('lady-cut1.png').convert('RGBA'))
o[62:71,63:67][(o[62:71,63:67,:3].sum(2)<40)]=0      # the sofa's own foot, not hers
o[69,72]=(11,5,6,255)
L=Image.fromarray(o); L.save('lady.png'); print(L.getbbox(), 'top over the floor', 70-L.getbbox()[1])
def set_lady(im,l=L): im.paste(l,(142-33-8,FL-70),l)      # the sofa's left edge at 8 in her canvas
if __name__=='__main__':
    im=washed(.2); set_lady(im); paste(im,hf(HM['anims']['stand'][0]),210-42,FL-83)
    c=im.crop((90,56,240,146)); c.resize((150*8,90*8),0).save('lady-in-room.png')
