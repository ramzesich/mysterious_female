"""Step 3's first build in the running game: what is placed, each spot at the game's size with her beside it.
Run from the repo's root:   python docs/part-11-round-3/step3_look.py     Into docs/part-11-round-3/step3-look.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from build_ship_map import floor_y  # noqa: E402
from playtest import exact_x  # noqa: E402

HERE = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
SPOTS = [
    ("the photographer and the lady, in her way (the gentleman gone)", 5, 89.15),
    ("the cleaner, in her way, by her wet floor", 5, 104.6),
    ("35: the husband paces with his phone; the wife and the clerk talk forward of the desk; all three in her way", 5, 133.4),
    ("37: the swan's puddle", 5, 176.4),
    ("38: table linen on a dolly", 5, 196.8),
    ("the Seven Seas' host, in her way", 5, 206.6),
    ("40, 41: bags for the porter, water for the cabins (deck 4)", 4, 81.4),
    ("the boy's car passes in front of him", 5, 127.2),
]
b = pt.Browser(stepped=True)
shots = []
try:
    b.open("?play&at=atrium-floor", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => null")
    for label, deck, m in SPOTS:
        b.teleport(exact_x(m), floor_y(deck))
        b.wait(1.3)
        pt.wait_js(b, f"({W}.story.flashOf ?? []).every(q => !q || !q.at || q.at - {S}.time.now > 1500 && q.at - {S}.time.now < 4500)", 8)
        if "car" in label:
            car = f"{W}.movers.find(m => m.def && m.def.id === 'haz_car_5')"
            pt.wait_js(b, f"Math.abs({car}.x - {W}.people.byId.amb_rc_boy.x) < 5", 12)
        img = walk.snap(b)
        cam = walk.js(b, f"{S}.cameras.main.worldView.y")
        y0 = int(round(floor_y(deck) - cam)) - 112
        shots.append((label, img.crop((0, y0, 480, y0 + 128))))
    print(b.errors[-2:])
finally:
    b.close()
out = Image.new("RGB", (480 * 2 + 6, 4 * 142), (20, 20, 28))
d = ImageDraw.Draw(out)
for i, (label, im) in enumerate(shots):
    x, y = (i % 2) * 486, (i // 2) * 142
    d.text((x + 3, y + 1), label, fill=(255, 255, 0))
    out.paste(im, (x, y + 13))
out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
out.save(HERE / "step3-look.png")
print(HERE / "step3-look.png", out.size)
