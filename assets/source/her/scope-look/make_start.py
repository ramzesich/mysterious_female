"""Her look through the funnel top's telescope (the user, 2026-12-05): the start picture. The running game's own picture
of the spot (`bend-with.png`: her standing at x 9686, 11 px forward of the eyepiece's end, facing aft; `bend-without.png`: her
hidden; `bend-bare.png`: the telescope hidden too; the renderer's snapshots at game px, the camera's view at x 9424,
y -392), cut to 128 x 128 (`BOX`); a green copy of the place with the telescope (its lightness kept, so its shape
stays) and her standing frame (her sheet's frame 0) laid whole over it where the game has her (her cell's top-left at
`CELL`, found by matching her frame to the shot; the railing is drawn in front of her in the game, so the shot has her in
strips), for cutting her out by colour."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
BOX = (212, 52, 340, 180)


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    return Image.fromarray(np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8))


if __name__ == "__main__":
    with_ = Image.open(HERE / "bend-with.png").convert("RGB").crop(BOX)
    without = Image.open(HERE / "bend-without.png").convert("RGB").crop(BOX)
    with_.save(HERE / "start.png")
    without.save(HERE / "set.png")
    her = Image.open(HERE.parents[3] / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    H = np.asarray(her)
    W = np.asarray(with_).astype(int)
    ys, xs = np.nonzero(H[..., 3] > 0)
    best = max(((((np.abs(W[ys + dy, xs + dx] - H[ys, xs, :3].astype(int)).sum(1) < 10).sum()), dx, dy)
                for dx in range(-20, 60) for dy in range(0, 45)
                if (ys + dy).max() < 128 and (xs + dx).max() < 128))
    _, dx, dy = best
    print("her cell at", (dx, dy), "matched px", best[0], "of", len(xs))
    g = green(without).convert("RGBA")
    g.save(HERE / "set-green.png")
    g.alpha_composite(her, (dx, dy))
    g.convert("RGB").save(HERE / "start-green.png")
    print("ok")
