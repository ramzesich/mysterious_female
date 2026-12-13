"""The place for the hand that takes the pillows at a cabin door (deck 9, the steward's round): the door a little open, the trolley
and the pile as they stand at it, 96 x 96 px, with no one; `grip-set` with the bottom lot already 6 px over to the door. The masks: where an arm may be drawn."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / "docs/part-11-round-3/deck9"), str(ROOT / "tools")]
import r18_scene as r
d = r.DOORS[0]; cart = d + r.STOP
def place(dx):
    im = r.bare.copy()
    im.alpha_composite(r.ajar, (d - 17 - r.XO, r.FY - r.ajar.height))
    for n in (2, 1, 0):
        mx, foot, h = r.LOTS[n]; lot = r.lots[n]
        im.alpha_composite(lot, (round(cart + mx - lot.width / 2 - (dx if n == 0 else 0)) - r.XO, r.FY - r.RAIL - foot - lot.height))
    im.alpha_composite(r.troll, (round(cart - 21.5) - r.XO, r.FY - r.troll.height))
    x = d - 34 - r.XO; return im.crop((x, r.FY - 108, x + 96, r.FY - 12)).convert("RGB")
place(0).save(HERE / "reach-set.png"); place(0).save(HERE / "grip-set.png")
# (In the crop: the door's middle at 34, the gap's forward edge at 22, the bottom lot's near edge about 38, its rows 30 to 55.)
for n, box in (("reach", (22, 36, 42, 54)), ("grip", (22, 34, 50, 54))):
    m = Image.new("L", (96, 96), 0); m.paste(255, box); m.save(HERE / f"{n}-mask.png")
s = Image.new("RGB", (200, 96)); s.paste(Image.open(HERE / "reach-set.png"), (0, 0)); g = place(0); g.paste((255, 0, 255), (22, 34, 50, 54)); s.paste(g, (104, 0))
s.resize((1200, 576), Image.NEAREST).save(HERE / "sets.png")
