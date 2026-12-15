"""Where the waitress walks, tried in the game's picture of the bar, closed and open (nothing built): her two stops and the way between; one stool and the
three fans a little along for her. wt-where.png.    python docs/part-11-round-3/deck11/wt_where.py"""
import base64
import io
import runpy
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
SRC = ROOT / "assets/source/people/barwaitress-raw/tries"
S = "window.__ship"
F = floor_y(11)
BAR, CRATE = 202 + 87 / 48, 202 + 280 / 48
FANS = {205.9: 202 + 176 / 48, 206.75: 202 + 212 / 48, 207.5: 202 + 241 / 48}
big = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
small = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)

# The closed room with its second stool aft of the beer tap: the composer's own list changed here only.
comp = ROOT / "assets/source/ship/sports-bar/compose.py"
text = comp.read_text(encoding="utf8")
assert text.count("for x in (42, 66, 154):") == 1
g = {"__file__": str(comp), "__name__": "compose"}
keep = {n: (comp.parent / "tries" / n).read_bytes() for n in ("open.png", "closed.png")}
exec(compile(text.replace("for x in (42, 66, 154):", "for x in (42, 126, 154):"), str(comp), "exec"), g)
for n, v in keep.items():
    (comp.parent / "tries" / n).write_bytes(v)
tone = {}
src = (ROOT / "tools/build_sportsbar.py").read_text(encoding="utf8")
exec(compile(src[:src.index("made = ")], str(ROOT / "tools/build_sportsbar.py"), "exec"), tone | {"__file__": str(ROOT / "tools/build_sportsbar.py")}, ) if False else None
ns = {"__file__": str(ROOT / "tools/build_sportsbar.py"), "__name__": "b"}
exec(compile(src[:src.index("made = ")], "build_sportsbar", "exec"), ns)
closed = ns["tone"](g["bare_closed"].crop((0, 0, 384, 128)))[0]

b = pt.Browser(stepped=True)


def tex(key, im):
    buf = io.BytesIO(); im.save(buf, "PNG")
    b.eval(f"{S}.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')"); b.wait(0.1)


shots, view = {}, {}
try:
    for state, extra in (("closed", ""), ("open", "&regions=1,2,3,4,5,6,7,8")):
        b.open("?play&at=bar11&did=bb5" + extra, start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(203.0)}, y: {F}, route: 'inside'}})")
        b.wait(1.2)
        b.eval(f"{S}.player.setAlpha(0)")
        for d in ("north", "east"):
            im = palettize(Image.open(SRC / f"b-{d}.png").convert("RGBA")); tex("wt" + d, im)
        if state == "closed":
            tex("barC", closed)
            b.eval(f"(() => {{ const s = {S}; s.world.add([s.add.image({X(202)}, {F}, 'barC').setOrigin(0, 1).setDepth(s.DEPTH.decor + 0.006)]); }})()")
        else:
            for a, z in FANS.items():
                b.eval(f"{S}.world.people.list.filter(p => p.sprite && p.sprite.visible && Math.abs(p.sprite.y - {F}) < 8 && Math.abs(p.sprite.x - {X(a)}) < 4).forEach(p => p.sprite.x = {round(X(z))})")
        for m, d, alpha in ((BAR, "north", 1), ((BAR + CRATE) / 2, "east", 1), (CRATE, "north", 1)):
            b.eval(f"(() => {{ const s = {S}; s.world.add([s.add.image({round(X(m))} - 32, {F + 1 - 62 + (1 if d == 'east' else 0)}, 'wt{d}').setOrigin(0).setDepth(s.DEPTH.player - 0.1).setAlpha({alpha})]); }})()")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(205.6)}, {F - 60}); }})()")
        b.wait(0.2)
        shots[state] = walk.snap(b)
        view[state] = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
finally:
    b.close()
out = Image.new("RGB", (1440, 2 * 570), "white")
d = ImageDraw.Draw(out)
for k, (st, t) in enumerate((("closed", "CLOSED"), ("open", "OPEN"))):
    y = k * 570
    d.text((10, y + 6), f"{t}: her two stops, and her on the way between them", font=big, fill="black")
    out.paste(shots[st].crop((0, 50, 480, 222)).resize((1440, 516), 0), (0, y + 48))
    a, z = ((X(m) - view[st][0]) * 3 for m in (BAR, CRATE))
    ly = y + 48 + (F + 14 - view[st][1] - 50) * 3
    d.line((a, ly, z, ly), fill="#ffd23c", width=5)
    for x, dd in ((a, 1), (z, -1)):
        d.polygon(((x, ly), (x + 18 * dd, ly - 11), (x + 18 * dd, ly + 11)), fill="#ffd23c")
    for x, w in ((a, "at the bar"), (z, "at the crate"), ((a + z) / 2, "walking: 4 m")):
        d.text((x - d.textlength(w, font=small) / 2, ly + 14), w, font=small, fill="#ffd23c")
out.save(OUT / "wt-where.png")
print("stops", round(BAR, 2), round(CRATE, 2), "apart", round(CRATE - BAR, 2), "m")
