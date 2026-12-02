"""Her new dance (the user, 2026-12-02: "Let's generate a good dance animation lasting 10 seconds"): seven library moves of
her own character (PixelLab skeleton-v3, `assets/source/her/dance10/<move>/<direction>/`) in a routine of 10 s at 12
frames a second, one 12-frame cycle a second (two beats of the 120 a minute groove), composed over Bliss's dance spot in
the game's own picture (renderer snapshot, her hidden), her feet on the floor as the game stands her (row 77 of the
96 px frame; her picture a px under the floor line, `PLAYER.sink`).

    python docs/part-11-round-3/deck6/dance10_preview.py [south|east]
Into docs/part-11-round-3/deck6/dance10-<dir>.gif (3x) and dance10-size.png (her front still beside the first frame).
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
SRC = ROOT / "assets/source/her/dance10"
S = "window.__ship"
ROUTINE = [("disco", 2), ("hiphop", 2), ("spin", 1), ("robot", 2), ("salsa", 1), ("bounce", 1), ("cheer", 1)]
FEET = 77


def frames(d):
    out = []
    for move, n in ROUTINE:
        fs = sorted((SRC / move / d).glob("*.png"), key=lambda p: int(p.stem))
        ms = 1000 / len(fs)                  # (a cycle a second: the cheer's 8 frames at 8 a second)
        for _ in range(n):
            out += [(Image.open(f).convert("RGBA"), ms) for f in fs]
    return out


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "south"
    x = exact_x(117.2 + 113 / 48)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x - 200}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(0)")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x}, {D6 - 50})")
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        bg = walk.snap(b).convert("RGBA")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    sx, fy = round(x - v[0]), round(D6 - v[1])
    box = (sx - 110, fy - 100, sx + 110, fy + 14)
    shots, durs = [], []
    for im, ms in frames(d):
        f = bg.copy()
        f.alpha_composite(im, (sx - 48, fy - FEET))
        shots.append(f.crop(box).convert("RGB").resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST))
        durs.append(ms)
    # (A GIF keeps hundredths: 83.3 ms as 80, 80, 90 in turn; 125 as 120, 130.)
    acc, out = 0.0, []
    for ms in durs:
        acc += ms
        out.append(round(acc, -1) - sum(out))
    durs = out
    shots[0].save(OUT / f"dance10-{d}.gif", save_all=True, append_images=shots[1:], duration=durs, loop=0)
    print(len(shots), "frames,", sum(durs) / 1000, "s")
    # A strip of the routine: every third frame, 2x, rows of 13.
    sel = shots[::3]
    w, h = sel[0].width * 2 // 3, sel[0].height * 2 // 3
    strip = Image.new("RGB", (13 * w, ((len(sel) + 12) // 13) * h), (24, 24, 24))
    for i, f in enumerate(sel):
        strip.paste(f.resize((w, h), Image.NEAREST), ((i % 13) * w, (i // 13) * h))
    strip.save(OUT / f"dance10-{d}-strip.png")
    # Her front still (the game's) beside the dance's first frame, on the floor, 4x.
    still = Image.open(ROOT / "assets/source/her/rotations/south.png").convert("RGBA")
    first = Image.open(SRC / "disco" / d / "0.png").convert("RGBA")
    f = bg.copy()
    f.alpha_composite(still, (sx - 80 - 32, fy - 61))
    f.alpha_composite(first, (sx - 48, fy - FEET))
    c = f.crop((sx - 130, fy - 80, sx + 50, fy + 8))
    c.resize((c.width * 4, c.height * 4), Image.NEAREST).save(OUT / "dance10-size.png")


if __name__ == "__main__":
    main()
