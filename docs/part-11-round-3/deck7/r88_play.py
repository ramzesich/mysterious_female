"""Row 88 as built, played with real keys (2026-12-05): from `cork7` she runs forward at Magnum's bar (the barman pops aft
at her), and, moved to the atrium at 104 m, aft at it (popped forward); each recorded through the hit and what follows
(her "Bonk!", the built dizzy sit, her checkpoint), 20 frames a second from the renderer's snapshot, cut round the bar.

    python docs/part-11-round-3/deck7/r88_play.py
Into docs/part-11-round-3/deck7/r88-play-<way>.gif (2x) and r88-play-<way>.png (every 4th frame, 2x).
"""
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
BOX = (int(X(108.0)), D7 - 110, int(X(118.0)), D7 + 6)


def play(way):
    b = pt.Browser(stepped=True)
    frames, tags = [], []
    try:
        b.open("?play&at=cork7", start=None)
        pt.wait(1.0)
        if way == "aft":
            b.eval(f"{S}.spawnAt({{x: {X(104)}, y: {D7}, route: 'inside'}})")
            pt.wait(0.5)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 65}); }})()")
        due, t0 = [b.now()], b.now()

        def grab(st):
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
            tags.append(f"{b.now() - t0:.2f} s {st}")

        def each(b, s):
            if b.now() >= due[0]:
                due[0] += 0.05
                grab(s["mode"])

        # (pt.walk_to: real keys, E at the doors across the deck, as walk.py's record; it stops at a hit.)
        why = pt.walk_to(b, 7, 104 if way == "forward" else 119, each=each)
        hit_at = len(frames) if why else None
        for _ in range(90 if why else 0):
            b.advance(0.05, draw=False)
            grab(b.eval(f"{S}.mode"))
        print(way, "hit at frame", hit_at, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r88-play-{way}.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    pick = list(range(max(0, (hit_at or 0) - 40), len(frames), 4))
    cols = 3
    sheet = Image.new("RGB", (cols * (w * 2 + 4), ((len(pick) + cols - 1) // cols) * (h * 2 + 14)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        x, y = (n % cols) * (w * 2 + 4), (n // cols) * (h * 2 + 14)
        sheet.paste(big[i], (x, y))
        d.text((x + 2, y + h * 2 + 1), tags[i], fill=(0, 0, 0))
    sheet.save(OUT / f"r88-play-{way}.png")


if __name__ == "__main__":
    for way in ("aft", "forward"):
        play(way)
