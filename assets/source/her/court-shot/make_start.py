"""Her shot at the court's hoop (the court's secret, deck 12; the user, 2026-12-05): the start picture. The running game's
own picture of the spot (`snap-with.png`: her standing at the court's ball, 14 px aft of it, facing the hoop; the court's
players and their balls hidden; `snap-without.png`: the same with her and the ball hidden; both the renderer's snapshot
at game px, the camera's view at x 7448, y 252) cut to 128 x 128 (`BOX`), and a green copy of the place (its lightness
kept) with her and the ball on it in their own colours, for cutting her out by colour."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
BOX = (199, 48, 327, 176)


def green(img):
    a = np.asarray(img.convert("RGB")).astype(int)
    l = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    out = np.stack([l * 30 // 255, 60 + l * 195 // 255, l * 30 // 255], -1).astype(np.uint8)
    return Image.fromarray(out)


if __name__ == "__main__":
    with_ = Image.open(HERE / "snap-with.png").convert("RGB").crop(BOX)
    bare = Image.open(HERE / "snap-without.png").convert("RGB").crop(BOX)
    diff = np.abs(np.asarray(with_).astype(int) - np.asarray(bare).astype(int)).sum(2) > 0
    diff[:, :30] = False   # (only her and the ball: the sky's gulls moved between the two shots)
    diff[:, 80:] = False
    with_.save(HERE / "start.png")
    bare.save(HERE / "set.png")
    g = green(bare)
    ga = np.asarray(g).copy()
    ga[diff] = np.asarray(with_)[diff]
    g.save(HERE / "set-green.png")
    Image.fromarray(ga).save(HERE / "start-green.png")
    Image.fromarray((diff * 255).astype(np.uint8)).save(HERE / "start-mask.png")
    print("ok", diff.sum())
