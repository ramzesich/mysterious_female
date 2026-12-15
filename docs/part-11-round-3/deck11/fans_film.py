"""The three waiting fans moving, in the running game's picture of deck 11's aft lobby (nothing built): fans-wait.gif (100 ms a picture).
    python docs/part-11-round-3/deck11/fans_film.py"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets/source/people/fans-raw/clips"
S = "window.__ship"
F = floor_y(11)
FOOT = 10032
WHO = {"c": (FOOT - 89, F - 101, "s.DEPTH.playerBehind + 0.02"), "a": (X(200.6) - 48, F - 77, "s.DEPTH.props"), "b": (X(201.3) - 48, F - 76, "s.DEPTH.props")}
# A picture each 100 ms: 72 of them (7.2 s), each one's own round.
ROUND = {"a": [0] * 14 + [1, 2, 3, 4] + [5] * 4 + [6] * 10 + [10, 11] + [0] * 2,      # 36
         "b": [0] * 12 + [1, 2, 3] + [4] * 9 + [6, 7, 8, 9, 10, 11] + [0] * 6,        # 36
         "c": [0] * 8 + list(range(12)) + [0] * 4}                                    # 24
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=buffet", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(197.2)}, y: {F}, route: 'inside'}})")
    b.wait(1.2)
    for n, (x, y, depth) in WHO.items():
        for i in range(12):
            buf = io.BytesIO()
            palettize(Image.open(SRC / n / f"{i}.png").convert("RGBA")).save(buf, "PNG")
            b.eval(f"{S}.textures.addBase64('w:{n}{i}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')")
    b.wait(0.5)
    for n, (x, y, depth) in WHO.items():
        b.eval(f"(() => {{ const s = {S}, i = s.add.image({int(x)}, {int(y)}, 'w:{n}0').setOrigin(0).setDepth({depth}); s.world.add([i]); (window.__w ??= {{}}).{n} = i; }})()")
    b.eval(f"""(() => {{ const s = {S}; s.progress.blockDrawings.filter(d => d.id === 'fans').forEach(d => d.items.forEach(i => i.setAlpha(0)));
        s.world.people.list.filter(p => p.sprite && Math.abs(p.sprite.y - {F}) < 8 && [{X(199.75)}, {X(200.55)}].some(x => Math.abs(p.sprite.x - x) < 6)).forEach(p => p.sprite.setAlpha(0)); }})()""")
    pics = []
    for t in range(72):
        for n, r in ROUND.items():
            b.eval(f"window.__w.{n}.setTexture('w:{n}{r[t % len(r)]}')")
        b.advance(0.1 - 1 / 60, draw=False)
        pics.append(walk.snap(b))
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
big = [p.crop((190, 60, 475, 185)).resize((285 * 4, 125 * 4), 0) for p in pics]
big[0].save(OUT / "fans-wait.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
sheet = Image.new("RGB", (285 * 3 * 2, 125 * 3 * 2))
for k, t in enumerate((0, 16, 22, 11)):
    sheet.paste(pics[t].crop((190, 60, 475, 185)).resize((285 * 3, 125 * 3), 0), ((k % 2) * 855, (k // 2) * 375))
sheet.save(OUT / "fans-wait.png")
