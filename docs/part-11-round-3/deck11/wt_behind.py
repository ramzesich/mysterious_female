"""The waitress behind the counter once the bar is open, the crate gone (nothing built), wiping a mug: wt-film-6-open.gif, wt-behind.png.    python docs/part-11-round-3/deck11/wt_behind.py"""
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
S = "window.__ship"
F = floor_y(11)
LIFT = 4            # she stands that much over the floor behind it (a duckboard): her chest clear of the counter
AT = 136            # px from the room's forward end: between the beer tap and the aft stool
comp = ROOT / "assets/source/ship/sports-bar/compose.py"
g = {"__file__": str(comp), "__name__": "compose"}
text = comp.read_text(encoding="utf8")
keep = {n: (comp.parent / "tries" / n).read_bytes() for n in ("open.png", "closed.png")}
assert text.count("op.crate()\n") == 1
exec(compile(text.replace("op.crate()\n", ""), str(comp), "exec"), g)
for n, v in keep.items():
    (comp.parent / "tries" / n).write_bytes(v)
ns = {"__file__": str(ROOT / "tools/build_sportsbar.py"), "__name__": "b"}
src = (ROOT / "tools/build_sportsbar.py").read_text(encoding="utf8")
exec(compile(src[:src.index("made = ")], "build_sportsbar", "exec"), ns)
room = ns["tone"](g["bare_open"].crop((0, 0, 384, 128)))[0].convert("RGBA")
front = room.copy()


def with_her(k):
    im = Image.open(ROOT / f"assets/source/people/barwaitress-raw/tries/polish1/{k}.png").convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 * (v > 127)))
    her = palettize(im)
    one = room.copy()
    one.alpha_composite(her, (AT - 48, 128 - 86 - LIFT))
    # In front of her again: the counter from its top down, the beer tap, the aft stool's back and its beer.
    for box in ((34, 92, 190, 128), (104, 78, 121, 92), (152, 82, 163, 92)):
        one.paste(front.crop(box), box[:2])
    return one


b = pt.Browser(stepped=True)
try:
    b.open("?play&at=bar11&did=bb5&regions=1,2,3,4,5,6,7,8", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(203.4)}, y: {F}, route: 'inside'}})")
    b.wait(1.2)
    for k in range(16):
        buf = io.BytesIO(); with_her(k).save(buf, "PNG")
        b.eval(f"{S}.textures.addBase64('barO{k}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')")
    b.wait(0.4)
    b.eval(f"(() => {{ const s = {S}; window.__o = s.add.image({X(202)}, {F}, 'barO0').setOrigin(0, 1).setDepth(s.DEPTH.decor + 0.006); s.world.add([window.__o]); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(205.6)}, {F - 60}); }})()")
    pics = []
    for k in [0] * 4 + list(range(16)) + [0] * 4 + list(range(16)):
        b.eval(f"window.__o.setTexture('barO{k}')"); b.advance(0.11 - 1 / 60, draw=False)
        pics.append(walk.snap(b).crop((60, 64, 440, 206)).resize((1140, 426), 0))
    pics[0].save(OUT / "wt-film-6-open.gif", save_all=True, append_images=pics[1:], duration=110, loop=0)
    pics[18].save(OUT / "wt-behind.png")
finally:
    b.close()
