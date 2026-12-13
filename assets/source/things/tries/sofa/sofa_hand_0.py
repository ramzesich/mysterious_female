import sys; from PIL import Image
t=sys.argv[1]; i=Image.open(t+'/cut-old-done.png'); x0,y0,_,_=i.getbbox(); K=(6,5,10,255); N=(0,0,0,0)
def s(xs,y,c):
    for x in xs: i.putpixel((x0+x,y0+y),c)
for y in (18,19,20,21): s(range(0,8),y,N); s([8],y,K)
s([3],17,N); s(range(0,5),22,N); s(range(5,9),22,K)
s(range(0,4),23,N); s([4],23,K); s(range(0,3),24,N); s([3],24,K); s(range(0,3),25,N); s([3],25,K); s(range(0,2),26,N); s([2],26,K); s([0],27,N); s([1,2],27,K)
i.save(t+'/cut-old-two.png')
c=i.crop(i.getbbox()); o=Image.new('RGBA',(c.width*16,c.height*16),(200,120,160,255)); o.alpha_composite(c.resize(o.size,0)); o.convert('RGB').save(t+'/old-two.png')
# the three on one canvas, the window's (world 5437, 576)
g=Image.new('RGBA',(160,136)); g.alpha_composite(Image.open(t+'/cut-old-two.png').crop((0,6,160,136)),(0,0)); g.alpha_composite(Image.open(t+'/sofa-tilt-16.png'),(214-176,61-36)); y=Image.open(t+'/cut-young-done.png'); g.alpha_composite(y.crop((0,0,152,134)),(8,2)); g.save(t+'/sofa-still.png')
