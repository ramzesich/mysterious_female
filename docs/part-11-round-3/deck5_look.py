"""Deck 5's new things in the running game, her beside each (part 11's third round, the method's first pass): the
game's own full view at each spot, at its pixels. Run from the repo's root:
    python docs/part-11-round-3/deck5_look.py
Into docs/part-11-round-3/deck5-look.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, exact_x  # noqa: E402

HERE = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
mv = lambda mid: f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"
b = pt.Browser(stepped=True)
shots = []


def at(m, label, until=None, secs=10, settle=0.6):
    b.teleport(exact_x(m), D5)
    b.wait(settle)
    if until:
        pt.wait_js(b, until, secs)
    shots.append((label, walk.snap(b)))


try:
    b.open("?reset&play&at=atrium-floor", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => null; {S}.world.carryBox.spill = () => null")     # (nothing touches her: she only stands by)
    shots.append(("the start place, the cafe, the bag", walk.snap(b)))
    fl5 = f"{S}.world.story.flashOf[1]"
    at(87.2, "the flash's tell: its glow between the camera and the couple", f"{fl5}.at - {S}.time.now < 250 && {fl5}.at - {S}.time.now > 0")
    at(95.3, "the two strolling (deck 6's couple)", settle=2.5)
    at(102.8, "the wet floor's tell: the cleaner turned to the strip", f"{mv('haz_mop_5')}.state === 'tell' && {mv('haz_mop_5')}.phase({S}.time.now)[1] > 0.6")
    at(102.8, "the wet floor, wet", f"{mv('haz_mop_5')}.state === 'wet'")
    at(117.6, "the four along the posters: at a picture their backs to us, walking in her way", settle=3.5)
    at(126.4, "the trunk's lamp lit, the boy, his car", f"{mv('haz_car_5')}.x > {exact_x(128.6)} && {mv('haz_car_5')}.way > 0")
    at(146.9, "the wine by La Cucina's door")
    at(155.0, "La Cucina: the waiter's flourish, the tell", f"{mv('haz_flare_5')}.phase({S}.time.now)[0] === 'tell' && {mv('haz_flare_5')}.phase({S}.time.now)[1] > 0.5")
    at(155.0, "La Cucina: the flame", f"{mv('haz_flare_5')}.phase({S}.time.now)[0] === 'on' && {mv('haz_flare_5')}.phase({S}.time.now)[1] > 0.3")
    cols = 2
    sheet = Image.new("RGB", (cols * 484, ((len(shots) + 1) // cols) * 286), (20, 20, 28))
    d = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(shots):
        x, y = (i % cols) * 484, (i // cols) * 286
        sheet.paste(im, (x, y + 14))
        d.text((x + 3, y + 1), f"{i + 1}. {label}", fill=(255, 255, 0))
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    sheet.save(HERE / "deck5-look.png")
    print(HERE / "deck5-look.png", sheet.size, "errors:", b.errors[-2:])
finally:
    b.close()
