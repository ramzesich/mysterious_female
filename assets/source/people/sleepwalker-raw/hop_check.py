"""Row 86: is he hoppable by the look of it? Each try's side view on the corridor's floor colour, and her at the top of
her jump right over him (her apex frame, her feet 65 px over the floor: the jump's real top, `PLAYER.jumpVelocity`),
at the game's px. -> hop-check.png (4x)"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
m = json.loads((ROOT / "assets/sprites/her.json").read_text(encoding="utf8"))
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
cw, ch = m["cell"] if isinstance(m["cell"], list) else (m["cell"], m["cell"])
cols = m["cols"]
k = m["anims"]["apex"][0]
apex = sheet.crop(((k % cols) * cw, (k // cols) * ch, (k % cols + 1) * cw, (k // cols + 1) * ch))
apex = apex.crop(apex.getbbox())
FLOOR, W = 150, 110
row = []
for c in "abc":
    f = Image.open(HERE / "tries" / c / "east.png").convert("RGBA")
    f = f.crop(f.getbbox())
    im = Image.new("RGBA", (W, FLOOR + 6), (232, 222, 202, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, FLOOR, W, FLOOR + 6), fill=(70, 75, 120, 255))
    im.alpha_composite(f, ((W - f.width) // 2, FLOOR - f.height))
    im.alpha_composite(apex, ((W - apex.width) // 2, FLOOR - 65 - apex.height))
    d.line((0, FLOOR - 65, W, FLOOR - 65), fill=(0, 160, 255, 255))
    d.text((3, 3), f"{c}: {f.height} px; her feet at 65", fill=(0, 0, 0, 255))
    row.append(im)
out = Image.new("RGBA", (len(row) * (W + 4), FLOOR + 6), (255, 255, 255, 255))
for n, im in enumerate(row):
    out.alpha_composite(im, (n * (W + 4), 0))
out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(HERE / "hop-check.png")
