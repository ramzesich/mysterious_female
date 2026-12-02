import sys, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from build_things import majority_shrink
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('arial.ttf', 20)
cu = Image.open('t3-keyed.png'); cu = cu.crop(cu.getbbox()); cu.save('closeup.png')
sp = json.load(open('spot.json')); vx, vy = sp['view']; cx, by = vx + sp['box'][2] / 2, vy + sp['box'][3]
bare = Image.open('spot-bare.png').convert('RGBA'); withp = Image.open('spot-with.png').convert('RGBA')
tiles = [('now', withp)]
for h in (16, 18, 20):
    w = round(cu.width * h / cu.height); s = majority_shrink(cu, w, h); s = s.crop(s.getbbox()); s.save(f'world-{h}.png')
    v = bare.copy(); v.alpha_composite(s, (round(cx - s.width / 2), round(by - s.height))); tiles.append((f'height {h} ({s.width}x{s.height})', v))
box = (int(cx) - 110, int(by) - 75, int(cx) + 50, int(by) + 15)
S = 4; cw, ch = (box[2] - box[0]) * S, (box[3] - box[1]) * S
sheet = Image.new('RGB', (2 * cw + 30, 2 * (ch + 40) + 10), (28, 30, 38)); d = ImageDraw.Draw(sheet)
for i, (t, v) in enumerate(tiles):
    x, y = 10 + (i % 2) * (cw + 10), 10 + (i // 2) * (ch + 40)
    sheet.paste(v.crop(box).resize((cw, ch), Image.NEAREST), (x, y + 30)); d.text((x, y), t, fill=(255, 230, 150), font=F)
sheet.save('sizes-x4.png')
