"""The aerobics studio as it is (65 to 74 m): the whole of it at the game's px from two views, ("empty": without her): aerobics-now.png."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
EMPTY = "empty" in sys.argv; OUT = "aerobics-empty" if EMPTY else "aerobics-now"
S = "window.__ship"; Y = pt.floor_y(11)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=salon11", start=None); b.wait(0.8); x0 = round(pt.exact_x(64.5)); o = Image.new("RGB", (480, 150))
    for m in (66.0, 73.4):
        b.teleport(pt.exact_x(m), Y); b.tap("right", 0.05); b.wait(1.8); b.eval(f"{S}.player.setVisible(false); {S}.player.setAlpha(0)") if EMPTY else None; b.wait(0.02) if EMPTY else None; im = walk.snap(b).convert("RGB")
        v = b.eval(f"(() => {{ const c = {S}.cameras.main; return [c.worldView.x, c.worldView.y]; }})()"); print(m, v)
        o.paste(im.crop((0, round(Y - 140 - v[1]), 480, round(Y + 10 - v[1]))), (round(v[0]) - x0, 0))
    o.save(HERE / f"{OUT}.png"); o.resize((1440, 450), 0).save(HERE / f"{OUT}-3x.png")
    print(b.eval(f"""{S}.worldLayer.list.filter(o => o.visible && o.x > {x0} && o.x < {x0} + 470 && Math.abs(o.y - {Y}) < 150 && o.frame).map(o => [o.texture.key, o.frame.name, Math.round(o.x), Math.round(o.y), o.width, o.height, +o.depth.toFixed(2)])"""))
finally:
    b.close()
