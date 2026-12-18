"""The clips' start and end pictures, flat on the magenta: starts/<name>.png. His: 128 x 128, the counter the game's own; hers: 96 x 96, feet's row 91 (cell 84 at 6, 8)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[3]; G = (230, 0, 230); O = H / "starts"; O.mkdir(exist_ok=True)
def flat(f, counter=True):
    o = np.array(Image.open(f).convert("RGB")); c = o.astype(int); o[(np.minimum(c[..., 0], c[..., 2]) - c[..., 1]) > 110] = G
    if counter: o[82:] = np.array(Image.open(H / "set.png").convert("RGB"))[82:]
    return o
def blender(o, n="base"):
    """The blender's foot and glass at one place in all: its own from base.png, but for what the drink in it shows."""
    b = np.array(Image.open(H / "base.png").convert("RGB")); o[76:82, 68:81] = b[76:82, 68:81]; return o
if __name__ == "__main__":
    for n, f in (("press", "tries/press-2"), ("toss", "tries/toss-1"), ("burst", "tries/burst-1"), ("green", "tries/green-1")):
        Image.fromarray(flat(H / f"{f}.png")).save(O / f"{n}.png")
    Image.open(H / "base.png").save(O / "base.png"); Image.fromarray(flat(H / "tries/her-1.png", False)).save(O / "her-green.png")
    sh = Image.open(R / "assets/sprites/her.png").convert("RGBA"); A = json.load(open(R / "assets/sprites/her.json"))["anims"]
    def her(k, dx, name):
        h = Image.new("RGBA", (96, 96), (*G, 255)); h.alpha_composite(sh.crop((k % 48 * 84, k // 48 * 84, k % 48 * 84 + 84, k // 48 * 84 + 84)), (max(0, 6 + dx), 8), (max(0, -6 - dx), 0)); h.convert("RGB").save(O / f"{name}.png")
    her(A["stand"][0], 0, "her-stand")
    for n in (1, 3, 5, 7): her(A["run"][n], -12, f"her-run{n}")
