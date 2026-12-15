"""Her clips, every frame, in two sheets: wt-clips-1.png, wt-clips-2.png.    python docs/part-11-round-3/deck11/wt_clips.py"""
from PIL import Image, ImageDraw, ImageFont
R = 'assets/source/people/barwaitress-raw/tries/'
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 14)
Z, W, H = 3, 38, 66
for sheet, names in ((1, ('walk-load1', 'walk-load2', 'walk-free1', 'walk-free2', 'blow-load1')), (2, ('blow-free1', 'kick-load1', 'kick-free1', 'bar1', 'crate1'))):
    s = Image.new('RGB', (17 * W * Z, 5 * (H * Z + 16)), (214, 214, 222)); d = ImageDraw.Draw(s)
    for r, n in enumerate(names):
        for k in range(17):
            try: i = Image.open(f'{R}{n}/{k}.png').convert('RGBA')
            except FileNotFoundError: continue
            i.putalpha(i.getchannel('A').point(lambda v: 255 * (v > 127)))
            c = i.crop((32, 22, 32 + W, 22 + H)).resize((W * Z, H * Z), 0)
            s.paste(c, (k * W * Z, r * (H * Z + 16) + 16), c); d.text((k * W * Z + 3, r * (H * Z + 16)), f'{n if k == 0 else k}', font=f, fill='black')
    s.save(f'docs/part-11-round-3/deck11/wt-clips-{sheet}.png')
