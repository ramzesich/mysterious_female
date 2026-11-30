"""The eating hand in each frame of the new clips (hold/clip-<who>/0..8): the skin (the cleaner's glove) that is not where
the standing picture has it, its biggest lump; the hand is that lump's end furthest up and forward."""
from PIL import Image
import json, math
from trace import hand, comps
EAT = ['atriumwoman', 'railman', 'res_pacer', 'line_a', 'line_b', 'line_c', 'cleaner', 'tourist']
res = {}
for n in EAT:
    st = Image.open(f'{n}-start.png').convert('RGBA')
    fr = [Image.open(f'hold/clip-{n}/{i}.png').convert('RGBA') for i in range(9)]
    top = st.getbbox()[1]; out = []
    for f in fr:
        pts = [(x, y) for y in range(top + 6, top + 44) for x in range(68)
               if f.getpixel((x, y))[3] > 128 and hand(n, f.getpixel((x, y)))
               and not (st.getpixel((x, y))[3] > 128 and hand(n, st.getpixel((x, y))))]
        c = comps(pts)[0]
        tip = max(c, key=lambda p: p[0] - p[1])
        near = [p for p in c if math.hypot(p[0] - tip[0], p[1] - tip[1]) <= 3]
        out.append([round(sum(p[0] for p in near) / len(near)), round(sum(p[1] for p in near) / len(near))])
    res[n] = out; print(n, out)
json.dump(res, open('hold/fists.json', 'w'))
