"""The gym as it is (81.5 to 103 m), without her, at the game's px from several views: gym-empty.png, and enlarged in three rows with metres: gym-now.png."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11); X0 = round(pt.exact_x(81)); W = round(pt.exact_x(103.5)) - X0
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=gym11", start=None); b.wait(0.8); o = Image.new("RGB", (W, 150))
    for m in (84.0, 89.5, 94.8, 101.6):
        b.teleport(pt.exact_x(m), Y); b.wait(1.6); b.eval(f"{S}.player.setVisible(false); {S}.player.setAlpha(0)"); b.wait(0.02); im = walk.snap(b).convert("RGB")
        v = b.eval(f"(() => {{ const c = {S}.cameras.main; return [c.worldView.x, c.worldView.y]; }})()"); print(m, v, im.size)
        o.paste(im.crop((0, round(Y - 140 - v[1]), 480, round(Y + 10 - v[1]))), (round(v[0]) - X0, 0)); b.eval(f"{S}.player.setVisible(true); {S}.player.setAlpha(1)")
    o.save(HERE / "gym-empty.png"); F = ImageFont.truetype("arialbd.ttf", 18)
    part = 380; rows = (W + part - 1) // part; big = Image.new("RGB", (part * 4, rows * 640), "white"); d = ImageDraw.Draw(big)
    for r in range(rows):
        big.paste(o.crop((r * part, 0, r * part + part, 150)).resize((part * 4, 600), 0), (0, r * 640 + 30))
        for m in range(81, 104):
            x = (pt.exact_x(m) - X0 - r * part) * 4
            if 0 <= x < part * 4: d.text((x, r * 640 + 6), f"{m} m", fill="black", font=F); d.line((x, r * 640 + 22, x, r * 640 + 30), fill="black")
    big.save(HERE / "gym-now.png")
    print(b.eval(f"""{S}.worldLayer.list.filter(o => o.visible && o.x > {X0} && o.x < {X0} + {W} && Math.abs(o.y - {Y}) < 150 && o.frame).map(o => [o.texture.key, o.frame.name, Math.round(o.x), Math.round(o.y), o.width, o.height, +o.depth.toFixed(2)].join(' ')).join('\\n')"""))
finally:
    b.close()
