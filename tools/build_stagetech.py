"""The Stardust balcony's stage tech on his ladder (row 93, the user, 2026-12-06): "an electrician on a ladder, fixing a
lamp above? Sparks flying down, and an electricity discharge from above shocks us"; his look the theatre's stage tech,
try B; the ladder the user's own Paint edit; the lamp made better at its size. Every picture is in one frame of 88 x 136
(the still's: row 135 on the floor's row, rows 0..7 the ceiling's), so that the game places them all at one point.

From `assets/source/people/stagetech-raw/ladder/` (`compose.py`: ladder.png, lamp.png) and
`assets/source/people/stagetech/` (work/0..8, flinch/0..8, cut by `stagetech-raw/clips/cut.py`), in their own colours
washed 10% toward the corridor wall as every wash is (`WASH`; the user, 2026-12-06: "Add him a little bit of wash. Let me
see a few versions", of none, 6, 10 and 14%: "BG"), into `assets/ship/stagetech.png`, a sheet of 88 x 136 frames: 0 the ladder, 1 the lamp, 2..9 his work (a loop of 8: the
clip's 0..7, its 8 is its 0), 10..18 his flinch (0..8). Played by `LampSparker` in src/world/movers.js (`LAMPS` in
tools/population.py).

    python tools/build_stagetech.py"""
from pathlib import Path

from PIL import Image

from build_people import washed

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets/source/people/stagetech-raw/ladder"
CLIPS = ROOT / "assets/source/people/stagetech"
OUT = ROOT / "assets/ship/stagetech.png"
W, H = 88, 136
WORK, FLINCH = 8, 9
WASH = 0.10                 # (him, his ladder and the lamp alike)


def frames():
    yield Image.open(RAW / "ladder.png")
    yield Image.open(RAW / "lamp.png")
    for i in range(WORK):
        yield Image.open(CLIPS / "work" / f"{i}.png")
    for i in range(FLINCH):
        yield Image.open(CLIPS / "flinch" / f"{i}.png")


def main():
    fr = [washed(f.convert("RGBA"), WASH) for f in frames()]
    assert all(f.size == (W, H) for f in fr)
    sheet = Image.new("RGBA", (W * len(fr), H), (0, 0, 0, 0))
    for i, f in enumerate(fr):
        sheet.alpha_composite(f, (i * W, 0))
    sheet.save(OUT)
    print(OUT.relative_to(ROOT), sheet.size, len(fr), "frames")


if __name__ == "__main__":
    main()
