"""The towel war's still in its place (11A, 11B: the ship's towel in two tries), the game's own view at its own pixels, she
beside them from the game, the sunbathers out, deck 12's long lounger behind. Into docs/part-11-round-3/deck11/vs-place.png
(the whole view of 11B) and vs-close.png (both, 4x)."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/towelwar-raw"
S = "window.__ship"
F = floor_y(11)
MID = X(116.2)


def still(k):
    """The two ladies as the first tug drew them (their faces hold there), the towel and the fists from try k."""
    base = Image.open(RAW / "tries/tug2.png").convert("RGBA")
    t = Image.open(RAW / f"tries/ship{k}.png").convert("RGBA")
    for y in range(28, 52):
        for x in range(32, 98):
            base.putpixel((x, y), t.getpixel((x, y)))
    return base


b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&cards=all", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    b.eval(f"""(() => {{ const s = {S}; for (const t of s.world.things) if (/^amb_sun_[12]$/.test(t.id)) (t.items || []).forEach(i => i.setAlpha(0));
        const im = s.add.image({MID}, {F}, 'shipart', 'sunlounger-long-w20').setOrigin(0.5, 1).setDepth(3); window.__l = [im.width, im.height, im.frame.name]; s.worldLayer?.add(im); }})()""")
    print(walk.js(b, "window.__l"))
    b.eval(f"{S}.spawnAt({{x: {X(113.6)}, y: {F}, route: 'inside'}})")
    b.wait(1.0)
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(115.6)}, {F - 40}); }})()")
    b.advance(0.2, draw=False)
    bg = walk.snap(b).convert("RGBA")
    v = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally:
    b.close()
vx, fy = round(v[0]), F - round(v[1])
font = ImageFont.truetype("arialbd.ttf", 30)
parts = []
if "tones" in sys.argv:
    NAMES, FILE = ("11C", "11D", "11E"), "vs-tones"        # (assets/source/people/towelwar-raw/tone.py)
elif "longer" in sys.argv:
    NAMES, FILE = ("11C", "11F", "11G"), "vs-longer"      # (longer.py)
else:
    NAMES, FILE = ("11A", "11B"), "vs-close"
    for k, name in ((1, "11A"), (2, "11B")):
        still(k).save(RAW / f"still-{name}.png")
for name in NAMES:
    im = bg.copy()
    pic = Image.open(RAW / f"still-{name}.png").convert("RGBA")
    im.alpha_composite(pic, (MID - vx - pic.width // 2, fy - 70))
    im.convert("RGB").resize((960, 540), Image.NEAREST).save(OUT / f"vs-place-{name}.png")
    c = im.crop((MID - vx - 190, fy - 76, MID - vx + 100, fy + 10)).convert("RGB")
    c = c.resize((c.width * 4, c.height * 4), Image.NEAREST)
    ImageDraw.Draw(c).text((10, 8), name, fill=(20, 20, 40), font=font)
    parts.append(c)
sheet = Image.new("RGB", (parts[0].width, parts[0].height * len(parts) + 8 * (len(parts) - 1)), (20, 20, 28))
for i, c in enumerate(parts):
    sheet.paste(c, (0, i * (c.height + 8)))
sheet.save(OUT / f"{FILE}.png")
