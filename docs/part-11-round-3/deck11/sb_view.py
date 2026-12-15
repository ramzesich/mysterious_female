"""The Sports Bar's two states tried in the game's full view (nothing built): closed with the waiting fans at its door, open with the three inside.
sb-view.png, sb-view-closed.png, sb-view-open.png.    python docs/part-11-round-3/deck11/sb_view.py"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
BAR = ROOT / "assets/source/ship/sports-bar/tries"
FANS = ROOT / "assets/source/people/fans-raw/clips"
S = "window.__ship"
F = floor_y(11)
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
WAIT = (("c", 10032 - 89, F - 101, "s.DEPTH.playerBehind + 0.02"), ("a", X(200.6) - 48, F - 77, "s.DEPTH.props"), ("b", X(201.3) - 48, F - 76, "s.DEPTH.props"))
b = pt.Browser(stepped=True)


def add(key, im, x, y, depth):
    buf = io.BytesIO(); im.save(buf, "PNG")
    b.eval(f"{S}.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')")
    b.wait(0.2)
    b.eval(f"(() => {{ const s = {S}, i = s.add.image({int(x)}, {int(y)}, '{key}').setOrigin(0).setDepth({depth}); s.world.add([i]); }})()")


shots = {}
try:
    for state, extra, at in (("closed", "", 203.6), ("open", "&regions=1,2,3,4,5,6,7,8", 203.0)):
        b.open("?reset&play&at=buffet" + extra, start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(at)}, y: {F}, route: 'inside'}})")
        b.wait(1.2)
        room = Image.open(BAR / f"{state}.png").convert("RGB").crop((7, 0, 372, 128))
        people = b.eval(f"{S}.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.y - {F}) < 8 && p.sprite.x > {X(199)} && p.sprite.x < {X(210)}).map(p => [p.sprite.x, p.sprite.depth, p.sprite.visible])")
        print(state, "people there:", people)
        add("bar:" + state, room, X(202) + 7, F - 128, "s.DEPTH.props + 0.01" if not extra else str(min(p[1] for p in people) - 0.01))
        if state == "closed":
            for n, x, y, d in WAIT:
                add("w:" + n, palettize(Image.open(FANS / n / "0.png").convert("RGBA")), x, y, d)
            b.eval(f"""(() => {{ const s = {S}; s.progress.blockDrawings.filter(d => d.id === 'fans').forEach(d => d.items.forEach(i => i.setAlpha(0)));
                s.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.y - {F}) < 8 && p.sprite.x > {X(199)} && p.sprite.x < {X(202)}).forEach(p => p.sprite.setAlpha(0)); }})()""")
        else:
            # The third of them in from the bench, before the crate, facing the screen.
            b.eval(f"{S}.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.x - {X(208.5)}) < 4 && Math.abs(p.sprite.y - {F}) < 8).forEach(p => p.sprite.x = {X(207.5)})")
        b.wait(0.1)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(205.1)}, {F - 60}); }})()")
        b.wait(0.1)
        shots[state] = walk.snap(b)
        shots[state].resize((1440, 810), 0).save(OUT / f"sb-view-{state}.png")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
out = Image.new("RGB", (1440, 2 * 600), "white")
d = ImageDraw.Draw(out)
for i, (k, t) in enumerate((("closed", "CLOSED (until she has been on deck 12)"), ("open", "OPEN (after that)"))):
    d.text((10, i * 600 + 8), t, font=font, fill="black")
    out.paste(shots[k].crop((0, 48, 480, 228)).resize((1440, 540), 0), (0, i * 600 + 50))
out.save(OUT / "sb-view.png")
