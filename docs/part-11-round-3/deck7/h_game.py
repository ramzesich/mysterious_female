"""Row H in the running game (2026-12-06): she by the hammock at the walkway's forward end with two books, E (getting in,
the row), E (the book opens, its page), a key (back to the row), Space (getting out). Shots from the renderer at each
moment, the place cropped, into docs/part-11-round-3/deck7/h-game.png (3x); her state printed at each.

    python docs/part-11-round-3/deck7/h_game.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
L, R = int(X(99.0)), int(X(105.5))


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&cards=all&books=3,7", start=None)
        pt.wait(1.0)
        seat = b.eval(f"{S}.world.things.find(t => t.id === 'src_hammock_7').x")
        b.eval(f"{S}.spawnAt({{x: {seat + 14}, y: {D7}, route: 'promenade'}})")
        pt.wait(1.0)
        def shot(tag):
            b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D7 - 60}); }})()")
            b.advance(0.05, draw=False)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            img = walk.snap(b).crop((int(L - v[0]), int(D7 - 110 - v[1]), int(R - v[0]), int(D7 + 6 - v[1])))
            st = b.state()
            print(tag, st["mode"], st["x"], st["y"], "reading", b.eval(f"!!{S}.world.library.reading"))
            shots.append((img, tag))
        shot("by it")
        b.tap("e"); pt.wait(0.5); shot("getting in")
        pt.wait(1.5); shot("the row")
        b.tap("e"); pt.wait(1.6); shot("the page")
        b.tap("e"); pt.wait(1.5); shot("back to the row")
        b.tap("space"); pt.wait(0.6); shot("getting out")
        pt.wait(1.5); shot("out")
        b.hold(["right"], 0.6); shot("walks on")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = shots[0][0].width * Z, shots[0][0].height * Z
    cols = 4
    sheet = Image.new("RGB", (cols * (w + 6), ((len(shots) + cols - 1) // cols) * (h + 14)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (im, tag) in enumerate(shots):
        x, y = (k % cols) * (w + 6), (k // cols) * (h + 14)
        sheet.paste(im.convert("RGB").resize((w, h), Image.NEAREST), (x, y))
        d.text((x + 2, y + h + 1), tag, fill=(0, 0, 0))
    sheet.save(OUT / "h-game.png")


if __name__ == "__main__":
    main()
