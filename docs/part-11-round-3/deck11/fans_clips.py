"""The fans' waiting clips, every frame, 3x, with what moves below the knee and the lowest row measured.    python docs/part-11-round-3/deck11/fans_clips.py"""
from PIL import Image, ImageDraw, ImageChops, ImageFont
R = 'assets/source/people/fans-raw/tries/'
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 15)
Z, W, H = 3, 48, 68
N = ('wait-a1', 'wait-a2', 'wait-b1', 'wait-b2', 'wait-c1', 'wait-c2')
s = Image.new('RGB', (13 * W * Z, 6 * (H * Z + 18)), (214, 214, 222))
d = ImageDraw.Draw(s)
for r, n in enumerate(N):
    first = None
    low, feet = [], []
    for k in range(13):
        i = Image.open(f'{R}{n}/{k}.png').convert('RGBA')
        a = i.getchannel('A').point(lambda v: 255 * (v > 127))
        low.append(a.getbbox()[3])
        g = Image.new('RGB', i.size, (0, 255, 0)); g.paste(i, (0, 0), a)
        first = first or g
        feet.append(sum(1 for p in ImageChops.difference(g, first).crop((0, 70, 96, 96)).getdata() if max(p) > 24))
        x0 = 36 if 'c' in n else 28
        c = i.crop((x0, 12, x0 + W, 12 + H)).resize((W * Z, H * Z), 0)
        s.paste(c, (k * W * Z, r * (H * Z + 18) + 18), c)
        d.text((k * W * Z + 4, r * (H * Z + 18) + 1), f'{n[5:]} {k}', font=f, fill='black')
    print(n, 'lowest row', low, 'feet px changed', feet)
s.save('docs/part-11-round-3/deck11/fans-clips.png')
