"""The couple's dance at Bliss as the game plays it (her husband's book given: `?did=...,table`), recorded from the running
game on the stepped clock, a frame every twelfth of a second from her standing on the dance spot until he has run off:
the game's own picture (renderer snapshot), cropped round them, into a GIF with no dithering (a GIF of 256 colours
dithered speckled her pale colours) and a strip.

    python docs/part-11-round-3/deck6/couple_record.py
Into docs/part-11-round-3/deck6/couple-game.gif (3x), couple-game-strip.png.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
H = f"{S}.world.blissHusband"


def main():
    x = exact_x(117.2 + 113 / 48)
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift,table", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        pt.wait_js(b, f"{S}.mode === 'scripted'", 5)
        cam = None
        for i in range(12 * 22):
            b.advance(1 / 12, draw=True)
            if cam is None:
                cam = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            sx, fy = round(x - v[0]), round(D6 - v[1])
            shots.append(walk.snap(b).convert("RGB").crop((sx - 120, fy - 100, sx + 220, fy + 12)))
            if i > 12 * 12 and b.eval(f"{S}.mode") == "play" and b.eval(f"!{H} || {H}.gone"):
                break
        print("frames", len(shots), "mode", b.eval(f"{S}.mode"), "errors", b.errors[-3:])
    finally:
        b.close()
    pal = shots[len(shots) // 2].quantize(255, method=Image.Quantize.MEDIANCUT)
    big = [s.resize((s.width * 3, s.height * 3), Image.NEAREST).quantize(palette=pal, dither=Image.Dither.NONE) for s in shots]
    big[0].save(OUT / "couple-game.gif", save_all=True, append_images=big[1:], duration=[80, 80, 90] * (len(big) // 3 + 1), loop=0)
    sel = shots[::6]
    w, h = shots[0].size
    strip = Image.new("RGB", (6 * w, ((len(sel) + 5) // 6) * h), (24, 24, 24))
    for i, f in enumerate(sel):
        strip.paste(f, ((i % 6) * w, (i // 6) * h))
    strip.save(OUT / "couple-game-strip.png")


if __name__ == "__main__":
    main()
