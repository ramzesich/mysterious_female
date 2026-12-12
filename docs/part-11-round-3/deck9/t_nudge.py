"""Deck 9's aft balcony tangerine (`tan_9_balc`) moved 3 px aft and 2 px down on its table (the user, 2026-12-12):
before (the sprite put back in the page) and after, from the renderer, enlarged. Into t-nudge.png.

    python docs/part-11-round-3/deck9/t_nudge.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
T = f"{S}.tangerines.find(t => t.id === 'tan_9_balc')"


def crop(b, cx, w, h):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(cx - w // 2 - v[0]), int(D9 - h - v[1]), int(cx + w // 2 - v[0]), int(D9 + 4 - v[1])))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(236.5)}, y: {D9}, route: 'promenade'}})")
        b.wait(1.2)
        tx = b.eval(f"{T}.sprite.x")
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({tx}, {D9 - 60}); }})()")
        b.advance(0.5, draw=False)
        after = crop(b, tx, 48, 40)
        b.eval(f"(() => {{ const t = {T}; t.sprite.x -= 4; t.sprite.y -= 3; t.glint.x -= 4; t.glint.y -= 3; }})()")
        before = crop(b, tx, 48, 40)
        print("at", b.eval(f"[{T}.sprite.x + 4, {T}.sprite.y + 3]"), "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 8
    pics = [p.resize((p.width * Z, p.height * Z), Image.NEAREST) for p in (before, after)]
    out = Image.new("RGB", (pics[0].width * 2 + 16, pics[0].height + 28), (40, 40, 40))
    d = ImageDraw.Draw(out)
    for i, (p, name) in enumerate(zip(pics, ("before", "after: 4 px aft, 3 px down"))):
        out.paste(p, (i * (p.width + 16), 28))
        d.text((i * (p.width + 16) + 4, 8), name, fill=(255, 255, 255))
    out.save(OUT / "t-nudge.png")
    print(OUT / "t-nudge.png")


if __name__ == "__main__":
    main()
