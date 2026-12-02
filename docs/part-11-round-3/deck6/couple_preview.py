"""The couple's dance at Bliss (the user, 2026-12-02), composed over the dance spot in the game's own picture (renderer
snapshot, her hidden), at the game's offsets: her solo (`dance10/disco`) the first second while her husband runs in
from the screen's right edge (his `run`, mirrored), then the three together-parts (`husband-raw/dance/clips/`: twirl,
disco, hands; 97 frames over 9 s), the music's 10 s; then he runs off to the right (the hug, the kiss at his table
reused, between them in the game, is not drawn here).

    python docs/part-11-round-3/deck6/couple_preview.py
Into docs/part-11-round-3/deck6/couple-dance.gif (3x) and couple-dance-strip.png.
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
HER = ROOT / "assets/source/her/dance10/disco/south"
RUN = ROOT / "assets/source/people/husband-raw/run/east"
CLIPS = ROOT / "assets/source/people/husband-raw/dance/clips"
GAP = 28          # (his middle from hers in the together-parts: 80 - 52)


def main():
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
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y, c.worldView.width])({S}.cameras.main)")
    finally:
        b.close()
    sx, fy, right = round(x - v[0]), round(D6 - v[1]), round(v[2])
    her = [Image.open(HER / f"{i}.png").convert("RGBA") for i in range(12)]
    run = [Image.open(RUN / f"{i}.png").convert("RGBA") for i in range(8)]
    parts = [Image.open(CLIPS / p / f"{i}.png").convert("RGBA") for p in ("twirl", "disco", "hands") for i in range(33)]
    parts = parts[:33] + parts[34:66] + parts[67:]          # (each part's first frame is the last one's end)
    shots, times = [], []

    def frame(t, layers):
        f = bg.copy()
        for im, (px, py) in layers:
            f.alpha_composite(im, (px, py))
        shots.append(f)
        times.append(t)

    start, stop = right + 30, sx + GAP
    for k in range(12):                                     # the first second: her solo, he runs in
        t = k / 12
        hx = round(start + (stop - start) * t)
        r = run[int(t * 14 * 1.2) % 8].transpose(Image.FLIP_LEFT_RIGHT)
        frame(t, [(her[k], (sx - 48, fy - 77)), (r, (hx - 48, fy - 77))])
    for k, im in enumerate(parts):                          # together, 9 s
        frame(1 + 9 * k / len(parts), [(im, (sx - 52, fy - 93))])
    for k in range(14):                                     # off to the right
        t = k / 12
        hx = round(stop + (start - stop) * t)
        frame(10.5 + t, [(Image.open(ROOT / "assets/source/her/rotations/south.png").convert("RGBA"), (sx - 32, fy - 61)),
                         (run[int(t * 14) % 8], (hx - 48, fy - 77))])
    box = (sx - 120, fy - 100, sx + 180, fy + 12)
    big = [s.crop(box).convert("RGB").resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST) for s in shots]
    ms = [round((times[i + 1] - times[i]) * 1000) if i + 1 < len(times) else 900 for i in range(len(times))]
    ms[len(ms) - 15] = 500                                  # (a beat before he runs off: the hug goes there)
    acc, out = 0, []
    for m in ms:
        acc += m
        out.append(round(acc, -1) - sum(out))
    big[0].save(OUT / "couple-dance.gif", save_all=True, append_images=big[1:], duration=out, loop=0)
    sel = shots[::4]
    w, h = box[2] - box[0], box[3] - box[1]
    strip = Image.new("RGB", (8 * w, ((len(sel) + 7) // 8) * h), (24, 24, 24))
    for i, f in enumerate(sel):
        strip.paste(f.crop(box).convert("RGB"), ((i % 8) * w, (i // 8) * h))
    strip.save(OUT / "couple-dance-strip.png")
    print(len(shots), "frames", sum(out) / 1000, "s")


if __name__ == "__main__":
    main()
