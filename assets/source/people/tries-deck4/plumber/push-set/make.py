"""46's push, its set: the plumber's side view and the valve as they stand in the game (the preview's strip: the valve's
piece left 10 px forward of his middle... aft of it, their feet on one row), on a flat green none of his colours is near,
96 x 96, the valve's lower part only (its pipe runs on up out of the picture). PixMiniMax from it, pinned to it: a loop."""
from pathlib import Path
from PIL import Image
H = Path(__file__).parent
ROOT = H.parents[5]
GREEN = (40, 190, 80, 255)
pl = Image.open(H.parent / "east.png").convert("RGBA")
pb = pl.getbbox()
piece = Image.open(ROOT / "assets/source/things/tries/deck4/pipe/piece.png").convert("RGBA")
im = Image.new("RGBA", (96, 96), GREEN)
foot = 90                                  # their lowest row
cx = 34                                    # his middle
# the valve: its piece's last row on `foot`, its left 10 px aft of his middle (as in the preview, deck4b/preview/pv-46-x4)
im.alpha_composite(piece.crop((0, piece.height - (foot + 1), piece.width, piece.height)), (cx + 10, 0))
im.alpha_composite(pl.crop(pb), (cx - (pb[2] - pb[0]) // 2, foot + 1 - (pb[3] - pb[1])))
im.save(H / "start.png")
im.resize((384, 384), Image.NEAREST).save(H / "start-x4.png")
print(H / "start-x4.png")
