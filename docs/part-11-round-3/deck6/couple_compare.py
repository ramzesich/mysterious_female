"""The couple's together-parts before and after the frame-by-frame clean-up (the user, 2026-12-02: stray pixels and
pixels that suddenly change colour), side by side over Bliss's dance spot in the game's own picture, frame for frame in
step: 97 frames over 9 s, as the game plays them. Each frame of the GIF on its own palette, no dithering.

    python docs/part-11-round-3/deck6/couple_compare.py <before clips folder>
Into docs/part-11-round-3/deck6/couple-compare.gif.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

S = "window.__ship"
AFTER = ROOT / "assets/source/people/husband-raw/dance/clips"


def frames(root):
    out = []
    for k, part in enumerate(("twirl", "disco", "hands")):
        out += [Image.open(Path(root) / part / f"{i}.png").convert("RGBA") for i in range(0 if k == 0 else 1, 33)]
    return out


def main():
    before = frames(sys.argv[1])
    after = frames(AFTER)
    x = exact_x(117.2 + 113 / 48)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(0.3)
        b.eval(f"{S}.player.setAlpha(0); {S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x}, {D6 - 50})")
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        bg = walk.snap(b).convert("RGBA")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    sx, fy = round(x - v[0]), round(D6 - v[1])
    box = (sx - 70, fy - 82, sx + 100, fy + 6)
    w, h = box[2] - box[0], box[3] - box[1]
    out = []
    for f0, f1 in zip(before, after):
        pair = Image.new("RGB", (w * 2 + 4, h + 12), (255, 230, 0))
        for k, f in enumerate((f0, f1)):
            g = bg.copy()
            g.alpha_composite(f, (sx - 52, fy - 93))
            pair.paste(g.crop(box).convert("RGB"), (k * (w + 4), 12))
        d = ImageDraw.Draw(pair)
        d.text((4, 0), "before", fill=(0, 0, 0))
        d.text((w + 8, 0), "after", fill=(0, 0, 0))
        out.append(pair.resize((pair.width * 3, pair.height * 3), Image.NEAREST).quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    acc, ms = 0.0, []
    for i in range(len(out)):
        acc += 9000 / len(out)
        ms.append(round(acc, -1) - sum(ms))
    out[0].save(Path(__file__).resolve().parent / "couple-compare.gif", save_all=True, append_images=out[1:], duration=ms, loop=0)
    print(len(out), "frames", sum(ms) / 1000, "s")


if __name__ == "__main__":
    main()
