"""Item 7: the officer's first two clips on her own spot (deck 9, 56.25 m's door): her stand, the take-up of the tape
(`tape/ready-s19`), a beat in RK's pose, the walk (`tape/walk-s7`) played backward as she steps back from the door.
Frames over the bare corridor from the renderer's snapshot (her and the officer hidden), her lowest row on the officer's
own in the game: r7-take.gif and r7-take-sheet.png.

    python docs/part-11-round-3/deck9/r7_take.py"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
T = ROOT / "assets/source/people/officer_9-raw/tape"
DOOR = 56.25
CACHE = OUT / "r7-bare.png"
if not CACHE.exists():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(52.5)}, y: {D9}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(58.0)}, {D9 - 72}); }})()")
        # The officer stood at the door's middle, her frame the stand, to read her lowest row and her x in the picture.
        b.eval(f"(() => {{ const p = {S}.world.people.list.find(q => q.id === 'amb_officer_9'); p.walk = null; p.x = {X(DOOR)}; p.sprite.x = {X(DOOR)}; p.sprite.anims.stop(); p.sprite.setFrame(p.meta.stand); p.sprite.setFlipX(false); }})()")
        b.advance(0.3, draw=False)
        with_her = walk.snap(b)
        b.eval(f"(() => {{ const p = {S}.world.people.list.find(q => q.id === 'amb_officer_9'); p.sprite.setVisible(false); }})()")
        b.advance(0.1, draw=False)
        bare = walk.snap(b)
        view = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    dif = np.abs(np.array(with_her, int) - np.array(bare, int)).sum(2) > 30
    ys, xs = np.where(dif)
    bare.save(CACHE)
    (OUT / "r7-bare.json").write_text(json.dumps([view, int(ys.max()), int(xs.min()), int(xs.max())]))
bare = Image.open(CACHE).convert("RGB")
view, low, x0, x1 = json.loads((OUT / "r7-bare.json").read_text())
print("officer's lowest row", low, "cols", x0, x1)


def clip(name):
    return [Image.open(T / name / f"{i}.png").convert("RGBA") for i in range(9)]


ready, wk = clip("ready-s19"), clip("walk-s7")
# Each frame placed by its body: the first frame's columns 36..62 over the officer's own, her lowest row on hers.
FX = x0 - 36
FY = low - 78
seq = [(ready[0], 0)] * 6 + [(f, 0) for f in ready[1:]] + [(ready[8], 0)] * 5
step = 2.3                                   # the walk's planted foot slides back about 2.3 px a frame
pos = 0.0
for k in range(24):
    f = wk[8 - (k % 8)]                       # played backward: she steps back, facing the door
    pos -= step
    seq.append((f, round(pos)))
seq += [(wk[0], round(pos))] * 6
gif = []
for f, dx in seq:
    im = bare.copy()
    im.paste(f, (FX + dx, FY), f)
    crop = im.crop((int(X(DOOR) - view[0]) - 130, int(D9 - view[1]) - 100, int(X(DOOR) - view[0]) + 70, int(D9 - view[1]) + 8))
    gif.append(crop.resize((crop.width * 3, crop.height * 3), Image.NEAREST))
gif[0].save(OUT / "r7-take.gif", save_all=True, append_images=gif[1:], duration=100, loop=0)
sheet = Image.new("RGB", (9 * 120, 2 * 150), (20, 20, 28))
for i, f in enumerate(ready):
    sheet.paste(gif[6 + i - 1 if i else 0].crop((180, 0, 540, 324)).resize((120, 108)), (i * 120, 0))
sheet.save(OUT / "r7-take-sheet.png")
print(len(gif), "frames")
