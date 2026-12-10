"""Her bounce off the flamingo dad's ring into the gags sheet's cells (tools/build_gags.py, 128 px, the floor row 121): the
approved raw clips (README.md) from the frame where she meets the ring (the user, 2026-12-10: "The bounce animation has to
be seamless. Now it has a weird delay before she is bounced back": no steps into it; walked into, the frame she is pressed
into the ring, thrown the next; jumped into, already thrown as she lands), each 128 x 140 frame moved 4 px down so that her
standing feet (row 117) are on row 121; `walk/` (103, frames 5 to 12: walked or run into him), `jump/` (104, 4 to 12: a jump
into him, played where she lands). His middle in these frames is column 131 (103) and 132 (104): she meets his ring's front
(`gags.json`'s `flamingo`).

    python cut.py      (from this folder)
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
for name, raw, picks in (("walk", "raw-103", range(5, 13)), ("jump", "raw-104", range(4, 13))):
    out = HERE / name
    out.mkdir(exist_ok=True)
    for i, k in enumerate(picks):
        im = Image.open(HERE / raw / f"{k}.png").convert("RGBA")
        cell = Image.new("RGBA", (128, 128))
        cell.alpha_composite(im.crop((0, 0, 128, 124)), (0, 4))
        cell.save(out / f"{i}.png")
    print(name, len(picks))
