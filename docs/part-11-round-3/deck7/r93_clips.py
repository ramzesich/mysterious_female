"""Row 93's stage tech's clips in place (2026-12-06): the balcony from the renderer (she out of sight), the ladder, the
lamp and his frames (assets/source/people/stagetech/work, flinch; cut by stagetech-raw/clips/cut.py) at the still's
approved place, on a proposed round of 3.5 s as deck 4's board: his work (8 frames a loop at 8 a second); the tell, 0.8 s:
his flinch (frames 1..3 in 0.25 s, then 3..6 held), sparks out of the lamp; the discharge, 1.2 s (AT made over: two thin
bolts, `at2_look` of r93_discharge.py), his hands still at his chest; then 7..8 back to the lamp and his work.
Into docs/part-11-round-3/deck7/r93-clips.gif (15 a second) and r93-clips.png (his two clips' frames, enlarged).

    python docs/part-11-round-3/deck7/r93_clips.py"""
import importlib.util
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r93d", HERE / "r93_discharge.py")
r93d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r93d)

SRC = ROOT / "assets/source/people/stagetech-raw/ladder"
CLIPS = ROOT / "assets/source/people/stagetech"
S = "window.__ship"
SEAT_MID = 11373
BOX = (SEAT_MID - 90, D7 - 150, SEAT_MID + 90, D7 + 4)
FPS, PERIOD, TELL, BURST = 15, 3.5, 0.8, 1.2


def shoot():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(222.0)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({SEAT_MID}, {D7 - 72}); }})()")
        b.advance(0.3, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    return img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGBA")


def frame_at(t):
    """His clip and frame at time t of the round."""
    t %= PERIOD
    if t < TELL + BURST:
        k = int(t / (0.25 / 3)) + 1
        if k <= 3:
            return "flinch", k
        return "flinch", 3 + int((t - 0.25) * 6) % 4      # (3..6 over and over while the lamp sparks)
    t -= TELL + BURST
    if t < 0.2:
        return "flinch", 7 + int(t / 0.1)
    return "work", int((t - 0.2) * 8) % 8


def main():
    shot = shoot()
    ladder, lamp = (Image.open(SRC / f"{n}.png").convert("RGBA") for n in ("ladder", "lamp"))
    man0 = Image.open(SRC / "man.png").convert("RGBA")
    lb, mb = ladder.getbbox(), man0.getbbox()
    mid = (min(lb[0], mb[0]) + max(lb[2], mb[2])) // 2
    ox, oy = SEAT_MID - mid - BOX[0], (D7 - 136) - BOX[1]
    pb = lamp.getbbox()
    lx, y0, fy = ox + (pb[0] + pb[2]) // 2, oy + pb[3], D7 - BOX[1]
    clips = {c: [Image.open(CLIPS / c / f"{i}.png").convert("RGBA") for i in range(9)] for c in ("work", "flinch")}
    rnd, sparks, out = random.Random(7), r93d.Sparks(11, ((255, 150, 40), (255, 245, 200))), []
    Z = 3
    for f in range(int(PERIOD * FPS * 2)):
        t = f / FPS
        ph = t % PERIOD
        fr = shot.copy()
        fr.alpha_composite(ladder, (ox, oy))
        fr.alpha_composite(lamp, (ox, oy))
        c, k = frame_at(t)
        fr.alpha_composite(clips[c][k], (ox, oy))
        d = ImageDraw.Draw(fr)
        ov = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        sparks.step(d, lx, y0, fy, emit=ph < TELL)
        if TELL <= ph < TELL + BURST:
            r93d.at2_look(rnd, d, ov, lx, y0, fy, f)
        fr.alpha_composite(ov)
        out.append(fr.convert("RGB").resize((fr.width * Z, fr.height * Z), Image.NEAREST))
    out[0].save(HERE / "r93-clips.gif", save_all=True, append_images=out[1:], duration=1000 // FPS, loop=0)
    # his frames on the wall's colour with the ladder and the lamp, enlarged
    cw, ch = 50, 82
    sheet = Image.new("RGB", (9 * (cw + 2), 2 * (ch + 2)), (255, 255, 255))
    for r, c in enumerate(("work", "flinch")):
        for i in range(9):
            bg = Image.new("RGBA", (88, 136), (36, 34, 62, 255))
            for p in (ladder, lamp, clips[c][i]):
                bg.alpha_composite(p)
            sheet.paste(bg.crop((18, 0, 18 + cw, ch)).convert("RGB"), (i * (cw + 2), r * (ch + 2)))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(HERE / "r93-clips.png")


if __name__ == "__main__":
    main()
