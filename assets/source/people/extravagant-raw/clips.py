"""The three ladies' sips (tries/<name>-s5) mended and cut out of the green, 80 x 80 each, their table's middle the picture's, the floor
its foot: clean/<name>/<0..15>.png, 0 the glass held up. The beehive lady, who sits in Le Bistro, goes to ../beehive/ for the people's
sheet (stand.png, hold/0.png, sip/); the turban and the hat wait for a place of their own (the user, 2026-12-18: "We'll find
appropriate places for the other two").

By rule: the green's tints gone; the teal in the glasses made pale glass; specks."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from clean import cleaned, ground
H = Path(__file__).resolve().parent


def cut(im):
    a = np.array(cleaned(im)).astype(int); on = ~ground(a); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    Y, X = np.mgrid[:88, :88]
    glass = on & (b > r + 12) & (g > r + 8) & (X > 28) & (X < 52) & (Y > 22) & (Y < 50)
    a[glass] = (206, 216, 222)
    n = sum(np.roll(on, s, (0, 1)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)))
    on &= ~((n == 0) & (Y < 50))
    out = np.zeros((88, 88, 4), np.uint8); out[..., :3] = a; out[..., 3] = on * 255; out[~on] = 0
    return Image.fromarray(out).crop((4, 4, 84, 84))


if __name__ == "__main__":
    shutil.rmtree(H / "clean", ignore_errors=True)
    for n in ("beehive", "turban", "hat"):
        (H / "clean" / n).mkdir(parents=True)
        for i in range(16): cut(Image.open(H / f"tries/{n}-s5/{i:02d}.png")).save(H / "clean" / n / f"{i}.png")
    out = H.parent / "beehive"; shutil.rmtree(out, ignore_errors=True); (out / "hold").mkdir(parents=True)
    shutil.copytree(H / "clean" / "beehive", out / "sip"); shutil.copy(out / "sip" / "0.png", out / "stand.png"); shutil.copy(out / "sip" / "0.png", out / "hold" / "0.png")
