"""Each eater's fist, frame by frame: the skin (the cleaner's glove) that is new against the standing frame, its biggest
lump; the fist is that lump's end furthest from the shoulder. Written to fists2.json; a review sheet with a cross on it."""
from PIL import Image, ImageDraw
import json, colorsys, math
from fists import PICK
EAT = ['atriumwoman', 'railman', 'res_pacer', 'line_a', 'line_b', 'line_c', 'cleaner', 'tourist']
def hand(n, c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c[:3]))
    if n == 'cleaner': return 0.11 < h < 0.19 and s > 0.55 and v > 0.6
    return (h < 0.11 or h > 0.97) and 0.18 < s < 0.8 and v > 0.3
def comps(pts):
    pts = set(pts); out = []
    while pts:
        st = [pts.pop()]; c = []
        while st:
            p = st.pop(); c.append(p)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (p[0] + dx, p[1] + dy)
                    if q in pts: pts.remove(q); st.append(q)
        out.append(c)
    return sorted(out, key=len, reverse=True)
res = {}
for n in EAT:
    fr = [Image.open(f'{PICK[n]}/{i}.png').convert('RGBA') for i in range(9)]
    bb = fr[0].getbbox(); top = bb[1]; sh = ((bb[0] + bb[2]) / 2, top + 16)
    f0 = fr[0]; out = []
    for i in range(1, 9):
        f = fr[i]
        pts = [(x, y) for y in range(top + 6, top + 44) for x in range(68)
               if f.getpixel((x, y))[3] > 128 and hand(n, f.getpixel((x, y)))
               and not (f0.getpixel((x, y))[3] > 128 and hand(n, f0.getpixel((x, y))))]
        cs = comps(pts)
        if not cs: out.append(None); continue
        c = cs[0]
        tip = max(c, key=lambda p: math.hypot(p[0] - sh[0], p[1] - sh[1]))
        near = [p for p in c if math.hypot(p[0] - tip[0], p[1] - tip[1]) <= 2.5]
        out.append((round(sum(p[0] for p in near) / len(near)), round(sum(p[1] for p in near) / len(near)), len(c)))
    res[n] = out
    print(n, out)
json.dump(res, open('fists2.json', 'w'))
S = 6
rows = []
for n in EAT:
    fr = [Image.open(f'{PICK[n]}/{i}.png').convert('RGBA') for i in range(1, 9)]
    bb = Image.open(f'{PICK[n]}/0.png').getbbox()
    box = (bb[0] - 10, bb[1] - 2, bb[2] + 12, bb[1] + 46)
    W, H = box[2] - box[0], box[3] - box[1]
    row = Image.new('RGB', ((W * S + 4) * 8, H * S), (255, 255, 255))
    for k, f in enumerate(fr):
        g = Image.new('RGBA', f.size, (232, 223, 204, 255)); g.alpha_composite(f)
        big = g.crop(box).resize((W * S, H * S), Image.NEAREST).convert('RGB'); d = ImageDraw.Draw(big)
        if res[n][k]:
            x, y, _ = res[n][k]; cx, cy = (x - box[0] + 0.5) * S, (y - box[1] + 0.5) * S
            d.line([(cx - 9, cy), (cx + 9, cy)], fill=(0, 160, 255), width=2); d.line([(cx, cy - 9), (cx, cy + 9)], fill=(0, 160, 255), width=2)
        row.paste(big, (k * (W * S + 4), 0))
    rows.append(row)
Wm = max(r.width for r in rows)
sheet = Image.new('RGB', (Wm, sum(r.height + 4 for r in rows)), (255, 255, 255)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 4
sheet.save('trace-sheet.png'); print(sheet.size)
