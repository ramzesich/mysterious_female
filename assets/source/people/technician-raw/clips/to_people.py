"""The technician's approved clips into the people's sources (row 83, 2026-12-03): every frame on one canvas, 80 x 64,
the chair's middle at x 42 and its wheels on row 59 (the 64 px clips moved 16 px right; `push/` as it is; `push-aft/`
its 88 px cut to 80, nothing drawn past 79), into assets/source/people/technician/ (`stand.png` his typing still, and a
folder a clip: type, turn (the swivel from typing to facing forward, hands to his knees), turnk (the swivel at the
printer, hands on his knees), push, push-aft (the push mirrored), lift (his hands from his knees to the keys), thump
(row 84: his fist on the jammed printer, `thump/thump_fix.py`)).
Built by tools/build_people.py in his own colours (`own_colours` in tools/cast.py), as the user approved them.

    python to_people.py        (from this folder)
"""
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "technician"
W, H = 80, 64
CLIPS = {"type": ("type", 16), "turn": ("turn-8", 16), "turnk": ("turnk-1", 16), "push": ("push", 0),
         "push-aft": ("push-aft", 0), "lift": ("lift", 16), "thump": ("thump/frames", 16)}


def canvas(src, dx):
    im = Image.open(src).convert("RGBA")
    if im.width > W:
        assert im.crop((W, 0, im.width, H)).getbbox() is None, src
        im = im.crop((0, 0, W, H))
    out = Image.new("RGBA", (W, H))
    out.alpha_composite(im, (dx, 0))
    return out


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    canvas(HERE / "type" / "0.png", 16).save(OUT / "stand.png")
    for name, (src, dx) in CLIPS.items():
        (OUT / name).mkdir()
        files = sorted((HERE / src).glob("*.png"), key=lambda p: int(p.stem))
        for f in files:
            canvas(f, dx).save(OUT / name / f.name)
        print(name, len(files))
