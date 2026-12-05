"""Her ride down the kids' pool's slide (the secrets' refinement 11, 2026-12-05): the start picture. The running game's
own picture of the spot (`spot-with.png`: her standing at x 3544, at the ladder's foot, facing forward; `spot-without.png`:
her hidden; `spot-bare.png`: the slide hidden too; the renderer's snapshots at game px, the camera's view at x 3284,
y 251.5), cut to 128 x 128 (`BOX`: world x 3436 to 3564, the floor on row 112); a green copy of the place with the slide
(its lightness kept, so its shape stays) and her standing frame (her sheet's frame 0, turned to face forward) laid whole
over it where the game has her, for cutting her out by colour."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
BOX = (152, 52, 280, 180)


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    return Image.fromarray(np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8))


if __name__ == "__main__":
    with_ = Image.open(HERE / "spot-with.png").convert("RGB").crop(BOX)
    without = Image.open(HERE / "spot-without.png").convert("RGB").crop(BOX)
    with_.save(HERE / "start.png")
    without.save(HERE / "set.png")
    her = Image.open(HERE.parents[3] / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)).transpose(Image.FLIP_LEFT_RIGHT)
    H = np.asarray(her)
    W = np.asarray(with_).astype(int)
    ys, xs = np.nonzero(H[..., 3] > 0)
    best = max(((((np.abs(W[ys + dy, xs + dx] - H[ys, xs, :3].astype(int)).sum(1) < 10).sum()), dx, dy)
                for dx in range(0, 100) for dy in range(0, 45)
                if (ys + dy).max() < 128 and (xs + dx).max() < 128 and (xs + dx).min() >= 0))
    _, dx, dy = best
    print("her cell at", (dx, dy), "matched px", best[0], "of", len(xs))
    g = green(without).convert("RGBA")
    g.save(HERE / "set-green.png")
    g.alpha_composite(her, (dx, dy))
    g.convert("RGB").save(HERE / "start-green.png")
