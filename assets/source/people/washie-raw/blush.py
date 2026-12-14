"""Washie (11AT, the user's, 2026-12-14: "but give him back his blush"): the slimmer man's rotations with the cheeks of 11AS, whose face lies
on the same pixels, laid back where his own skin is. Into rotations/."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
T = HERE / "tries"
PINK = {(229, 120, 103), (211, 105, 93), (182, 86, 78)}          # 11AS's cheeks
ROWS = range(12, 16)                                             # the cheeks' rows: the lips, below, have the same darker two
for v in ("east", "west", "south", "north", "south-east", "south-west", "north-east", "north-west"):
    out = Image.open(T / "c/Slimmer_1/rotations" / f"{v}.png").convert("RGBA")
    of = Image.open(T / "b/Idle/rotations" / f"{v}.png").convert("RGBA")
    got = [(x, y) for y in ROWS for x in range(64) if of.getpixel((x, y))[3] and of.getpixel((x, y))[:3] in PINK
           and out.getpixel((x, y))[0] > 190]        # (never on the face's own darker edge: the user, "the blush extends outside of his cheeks")
    for q in got:
        out.putpixel(q, of.getpixel(q))
    print(v, got)
    out.save(HERE / "rotations" / f"{v}.png")
