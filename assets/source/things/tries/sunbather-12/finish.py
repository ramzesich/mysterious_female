"""12Z: deck 12's sunbather, made again at full size (the user, 2026-12-17). From the raw redraw: the man and his towel cut off the lounger the
generator redrew, its white specks on his trunks and under the towel taken out, washed 20% as deck 12's props, laid on the game's own washed lounger
(`sunlounger-long-w20`, the old lady's beside him). -> 12Z.png, 82 px wide, its feet on the bottom row."""
import json
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
R = H.parents[4]
WALL, K = (0xE9, 0xDF, 0xCC), 0.20
f = json.load(open(R / "assets/ship/ship.json", encoding="utf8"))["frames"]
sheet = Image.open(R / "assets/ship/ship.png").convert("RGBA")
def fr(n):
    d = f[n]["frame"]; return sheet.crop((d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]))
raw = Image.open(H / "12Z-raw.png").convert("RGBA")
greys = {p[:3] for p in fr("sunlounger-long").get_flattened_data() if p[3]}
near = lambda c: min(sum(abs(a - b) for a, b in zip(c, g)) for g in greys) < 14
man = Image.new("RGBA", raw.size, (0, 0, 0, 0))
for y in range(raw.height):
    for x in range(raw.width):
        p = raw.getpixel((x, y))
        if not p[3] or y >= 60: continue
        r, g, b = p[:3]
        if 42 <= x <= 51 and 53 <= y <= 56 and g > 70: p = (0x9E, 0x1C, 0x22, 255)   # the trunks' specks
        elif (near(p[:3]) and not (12 <= x <= 33 and y < 37)) or (min(r, g, b) > 180): continue                           # the lounger's
        elif y >= 38 and abs(r - g) < 22 and abs(g - b) < 26 and max(r, g, b) > 70: continue
        man.putpixel((x, y), p)
man.putdata([(*(round(c + (w - c) * K) for c, w in zip(p[:3], WALL)), 255) if p[3] else p for p in man.get_flattened_data()])
out = Image.new("RGBA", raw.size, (0, 0, 0, 0))
out.alpha_composite(fr("sunlounger-long-w20"), (7, 40))
out.alpha_composite(man)
box = out.getbbox(); print(box)
out.crop((box[0], box[1], box[2], 72)).save(H / "12Z.png")
