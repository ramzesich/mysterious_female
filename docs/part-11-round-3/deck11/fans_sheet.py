"""The fans' waiting stills, raw, 5x, each beside what it was made from.    python docs/part-11-round-3/deck11/fans_sheet.py"""
from PIL import Image, ImageDraw, ImageFont
R = 'assets/source/people/fans-raw/tries/'
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 18)
rows = (('in-a', 'a-watch', 'a-folded'), ('in-b', 'b-peer', 'b-hip'), ('in-c', 'c-chin', 'c-mug'))
Z = 5
s = Image.new('RGB', (3 * 72 * Z, 3 * (72 * Z + 26)), (214, 214, 222))
d = ImageDraw.Draw(s)
for r, row in enumerate(rows):
    for c, n in enumerate(row):
        i = Image.open(R + n + '.png').convert('RGBA').crop((16, 14, 88, 86))
        x, y = c * 72 * Z, r * (72 * Z + 26)
        b = i.resize((72 * Z, 72 * Z), 0)
        s.paste(b, (x, y + 26), b)
        d.text((x + 6, y + 4), n, font=f, fill='black')
        print(n, Image.open(R + n + '.png').size, Image.open(R + n + '.png').convert('RGBA').getchannel('A').point(lambda v: 255 * (v > 127)).getbbox())
s.save('docs/part-11-round-3/deck11/fans-raw.png')
