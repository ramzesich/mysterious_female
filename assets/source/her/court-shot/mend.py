"""Her shot at the court's hoop (the user, 2026-12-05), from try s7 (seed 7): all 17 frames. Green pixels the cut kept
inside her outline (her sleeves in frames 12 and 13) take the colour of her nearest pixel that is not green; the last
frame is her own standing frame (her sheet's frame 0), so the clip ends on it exactly. Writes clip/NN.png (128 x 128,
as on the court) and east/NN.png, her sheet's sources: her 84 px cell, at the canvas's (8, 33), where her standing frame
matches the start picture pixel for pixel (her feet on the cell's bottom row). The ball is hers from frame 0 (lying at
her toes, where the world's lies) to frame 10 (over her head); from frame 11 the game's ball flies from where frame 10
held it: 13 px in front of her middle, 46 px over her feet (`COURT_SHOT` in src/config.js)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
TRY = "s7"
CELL = (8, 33)


def mended(i):
    a = np.asarray(Image.open(HERE / f"cut/{TRY}/{i:02d}.png").convert("RGBA")).copy()
    c = a[..., :3].astype(int)
    on = a[..., 3] > 0
    green = on & (c[..., 1] > c[..., 0] + 12) & (c[..., 1] > c[..., 2] + 12)
    if green.any():
        good = on & ~green
        _, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
        a[green] = a[iy[green], ix[green]]
    return Image.fromarray(a), int(green.sum())


if __name__ == "__main__":
    out, east = HERE / "clip", HERE / "east"
    for d in (out, east):
        d.mkdir(exist_ok=True)
        for f in d.glob("*.png"):
            f.unlink()
    for i in range(16):
        img, n = mended(i)
        img.save(out / f"{i:02d}.png")
        if n:
            print("frame", i, "green px mended", n)
    stand = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    last = Image.new("RGBA", (128, 128))
    last.alpha_composite(stand, CELL)
    last.save(out / "16.png")
    x, y = CELL
    for i in range(17):
        img = Image.open(out / f"{i:02d}.png")
        al = np.asarray(img)[..., 3] > 0
        assert not al[:y].any() and not al[y + 84:].any() and not al[:, :x].any() and not al[:, x + 84:].any(), i
        img.crop((x, y, x + 84, y + 84)).save(east / f"{i:02d}.png")
    print("17 frames")
