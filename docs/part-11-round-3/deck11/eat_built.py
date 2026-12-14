"""The four diners in the game, 12%: both ends of the cafe (eat-built.png) and her walk past the new two (eat-built.gif)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT, S, F = Path(__file__).resolve().parent, "window.__ship", floor_y(11)
FONT = ImageFont.truetype("arialbd.ttf", 20)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=washie11&did=bb1,washie", start=None)
    b.wait(1.0)
    print("errors", b.eval("window.__errors || []"), b.eval(f"JSON.stringify({S}.world.movers.filter(m => /amb_diner/.test(m.def?.id)).map(m => [m.def.id, m.def.x, m.first, m.img.flipX, m.img.alpha]))"))
    sheet = Image.new("RGB", (960, 2 * 574), (24, 24, 34))
    for i, (m, name) in enumerate(((165.5, "BUILT: the boy and the dieter, 12%"), (190.4, "BUILT: the thin lady and the big man, 12% (20% before)"))):
        b.eval(f"{S}.spawnAt({{x: {X(m)}, y: {F}, route: 'inside'}})")
        b.wait(3.5)
        ImageDraw.Draw(sheet).text((10, i * 574 + 5), name, font=FONT, fill=(255, 224, 120))
        sheet.paste(walk.snap(b).resize((960, 540), 0), (0, i * 574 + 34))
    sheet.save(OUT / "eat-built.png")
    b.eval(f"{S}.spawnAt({{x: {X(162.8)}, y: {F}, route: 'inside'}})")
    b.wait(3.0)
    frames = []
    for t in range(90):
        if t == 35: b.key("right", True)
        if t == 50: b.key("right", False)
        frames.append(walk.snap(b).crop((0, 30, 480, 190)).resize((1440, 480), 0))
        b.advance(0.08 - 1 / 60, draw=False)
    frames[0].save(OUT / "eat-built.gif", save_all=True, append_images=frames[1:], duration=80, loop=0)
finally:
    b.close()
