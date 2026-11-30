import sys
from PIL import Image, ImageDraw
from fists import PICK
n = sys.argv[1]; S = 8
fr = [Image.open(f'{PICK[n]}/{i}.png').convert('RGBA') for i in range(1, 9)]
bb = Image.open(f'{PICK[n]}/0.png').getbbox()
x0, y0, x1, y1 = bb[0] - 4, bb[1] - 1, bb[2] + 8, bb[1] + 36
W, H = x1 - x0, y1 - y0
out = Image.new('RGB', (4 * (W * S + 30), 2 * (H * S + 20)), (255, 255, 255))
d0 = ImageDraw.Draw(out)
for k, f in enumerate(fr):
    g = Image.new('RGBA', f.size, (232, 223, 204, 255)); g.alpha_composite(f)
    big = g.crop((x0, y0, x1, y1)).resize((W * S, H * S), Image.NEAREST).convert('RGB'); d = ImageDraw.Draw(big)
    for x in range(x0, x1):
        if x % 2 == 0: d.line([((x - x0) * S, 0), ((x - x0) * S, H * S)], fill=(255, 0, 0) if x % 10 == 0 else (235, 200, 200))
    for y in range(y0, y1):
        if y % 2 == 0: d.line([(0, (y - y0) * S), (W * S, (y - y0) * S)], fill=(0, 0, 255) if y % 10 == 0 else (200, 200, 235))
    ox, oy = (k % 4) * (W * S + 30), (k // 4) * (H * S + 20)
    out.paste(big, (ox + 26, oy + 16))
    d0.text((ox + 26, oy + 2), f"f{k+1}  x{x0}..{x1} (red=10s)", fill=(0, 0, 0))
    for y in range(y0, y1):
        if y % 10 == 0: d0.text((ox, oy + 16 + (y - y0) * S - 5), str(y), fill=(0, 0, 255))
    for x in range(x0, x1):
        if x % 10 == 0: d0.text((ox + 26 + (x - x0) * S - 4, oy + 16 + H * S + 2), str(x), fill=(255, 0, 0))
out.save(f'grid8-{n}.png'); print(out.size)
