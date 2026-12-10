"""The flamingo dad's approved pictures into his people folder `../flamingo/` (row 62; the user, 2026-12-10, every picture and
clip approved one by one: README.md), laid out as tools/build_people.py reads them. Stills: his stand (east, the left half of
the user's `east-west-by-hand.png`), his back (`north.png`, turned from a load); one-frame clips: west (the right half), the three-quarter backs
he turns through to and from his door. Clips: each PixMiniMax job's frame 0 is its input and its last frame the pinned end
(the input again): a loop takes 0 to 7, a clip from and back to a still takes 1 to the end.

    python flamingo-raw/setup.py      (from assets/source/people)
"""
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
DST = HERE.parent / "flamingo"
# clip: (raw clip folder, frames)
CLIPS = {"walk": ("walk-r", range(0, 8)), "walk-l": ("stride-l-5", range(0, 8)),
         # (At his door, half turned to it: his hand into his side pocket, a look down, the fumble; the user, 2026-12-10: "It is
         # unclear that he is fumbling for keys. Let's try to use the half-turned versions at the door"; 121 both ways.)
         "pocket": ("pocket-r-121", range(1, 17)), "pocket-l": ("pocket-l-121", range(1, 17)),
         "hug": ("hug-r-91", range(1, 9)), "hug-l": ("hug-l-91", range(1, 9)),
         "glance": ("back-r-93", range(1, 9)), "glance-l": ("back-l-93", range(1, 9)),
         "ring": ("ring-r-111", range(1, 9)), "ring-l": ("ring-l-111", range(1, 9))}


def half(i):
    """A half of the user's Paint file, magenta empty."""
    im = Image.open(HERE / "east-west-by-hand.png").convert("RGB")
    px = im.load()
    out = Image.new("RGBA", (64, 64))
    for y in range(64):
        for x in range(64):
            if px[i * 64 + x, y] != (255, 0, 255):
                out.putpixel((x, y), px[i * 64 + x, y] + (255,))
    return out


def main():
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir()
    half(0).save(DST / "stand.png")
    shutil.copy(HERE / "north.png", DST / "back.png")
    for name, pic in (("stand-l", half(1)), ("turn", Image.open(HERE / "north-east.png")), ("turn-l", Image.open(HERE / "north-west.png"))):
        (DST / name).mkdir()
        pic.convert("RGBA").save(DST / name / "0.png")
    for clip, (src, picks) in CLIPS.items():
        (DST / clip).mkdir()
        for i, k in enumerate(picks):
            shutil.copy(HERE / "clips" / src / f"{k}.png", DST / clip / f"{i}.png")
    print("wrote", DST)


if __name__ == "__main__":
    main()
