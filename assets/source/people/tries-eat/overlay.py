"""The fruit's middle on each frame's fist (fists3.json), drawn over the hand, at 6x, for review."""
import sys, json
from PIL import Image, ImageDraw
from fists import PICK, fruit
F = json.load(open('fists3.json'))
names = sys.argv[1:] or list(F)
S = 6; rows = []
for n in names:
    fr = [Image.open(f'{PICK[n]}/{i}.png').convert('RGBA') for i in range(1, 9)]
    bb = Image.open(f'{PICK[n]}/0.png').getbbox()
    box = (bb[0] - 6, bb[1] - 1, bb[2] + 10, bb[1] + 40); W, H = box[2] - box[0], box[3] - box[1]
    row = Image.new('RGB', (8 * (W * S + 4), H * S + 14), (255, 255, 255)); d0 = ImageDraw.Draw(row)
    for k, f in enumerate(fr):
        g = Image.new('RGBA', f.size, (232, 223, 204, 255)); g.alpha_composite(f)
        x, y = F[n][k]
        g.alpha_composite(fruit, (x - 5, y - 5))
        row.paste(g.crop(box).resize((W * S, H * S), Image.NEAREST).convert('RGB'), (k * (W * S + 4), 14))
        d0.text((k * (W * S + 4) + 2, 1), f"{n} f{k+1} {x},{y}", fill=(0, 0, 0))
    rows.append(row)
Wm = max(r.width for r in rows); out = Image.new('RGB', (Wm, sum(r.height for r in rows)), (255, 255, 255)); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save('overlay-' + ('all' if not sys.argv[1:] else '-'.join(names)) + '.png'); print(out.size)
