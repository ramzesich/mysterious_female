"""The couple at the Great Outdoors' last table (deck 11, 241 m), drawn new from scratch in the terrace's own patio chairs (the user, 2026-12-15): she with the sun hat, he
asleep. rough.png, 144 x 80 on green: the floor on row 72, the table's middle at x 72, the chairs at 52 and 92 (as `around()` sets them in tools/build_ship_map.py); in both
the husband's approved sit, his turned, for PixelLab to make into them. bare.png, bare-arm.png: the furniture alone, for the cutting."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "reader11-raw"))   # (after this folder: both have a sets.py)
import rough as R
W, GREEN = 144, (0, 177, 64, 255)


def half(him, table=False, arm=False, ground=True):
    """One chair with its sitter on 144 x 80, facing the table at x 72."""
    im = Image.new("RGBA", (W, 80), GREEN if ground else (0, 0, 0, 0))
    h = R.people["people"]["husband"]
    if him == "husband":
        R.put(im, R.trousers(R.cell(h["anims"]["far"][0])), R.CHAIR + 7)
    R.put(im, R.piece("patio-chair"), R.CHAIR)
    if table:
        R.put(im, R.piece("patio-table"), R.TABLE)
    if him == "husband":
        R.put(im, R.trousers(R.cell(h["anims"]["idle"][0])), R.CHAIR + 7)
    if him or arm:
        R.put(im, R.piece("patio-chair-arm"), R.CHAIR + 3)
    return im


def scene(her="husband", him="husband", arm=False):
    im = Image.new("RGBA", (W, 80), GREEN)
    R.put(im, R.piece("patio-table"), R.TABLE)
    # (the table's middle at 72 = the canvas's: turned about it, whole px)
    im.alpha_composite(half(him, False, arm, False).transpose(Image.FLIP_LEFT_RIGHT))
    im.alpha_composite(half(her, False, arm, False))
    return im


if __name__ == "__main__":
    scene().convert("RGB").save(HERE / "rough.png")
    scene(None, None).convert("RGB").save(HERE / "bare.png")
    scene(None, None, True).convert("RGB").save(HERE / "bare-arm.png")
