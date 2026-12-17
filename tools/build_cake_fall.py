"""The wedding cake's fall (the user, 2026-12-17: "make the cake spill look more real"): the generated clip (`assets/source/things/cake-fall/tries/fall9/`, its README has the jobs) cut out of
its flat blue ground into a strip of 96 x 80 frames, the floor's top at row 76, the tray's middle at column 36: assets/ship/cake-fall.png + .json. In its own colours."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets/source/things/cake-fall/tries/fall9"
FRAMES = list(range(2, 17))          # (0 and 1 are its start again)
FLOOR, UNDER = 76, 2                 # the floor's first row; crumbs lie up to 2 px down it


def cut(i):
    a = np.array(Image.open(SRC / f"{i:02d}.png").convert("RGBA")); c = a[..., :3].astype(int)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    blue = (b - r > 45) & (b - g > 18)           # (the ground and the floor's strip, the generator's own shades of them too)
    a[blue] = 0; a[~blue, 3] = 255; a[FLOOR + UNDER:] = 0
    # (Specks of one or two px with nothing round them, in the air before anything has broken: the generator's.)
    if i < 12:
        seen = np.zeros(blue.shape, bool)
        for y, x in zip(*np.nonzero(a[..., 3])):
            if seen[y, x]: continue
            todo, part = [(y, x)], []; seen[y, x] = True
            while todo:
                v, u = todo.pop(); part.append((v, u))
                for dv in (-1, 0, 1):
                    for du in (-1, 0, 1):
                        p, q = v + dv, u + du
                        if 0 <= p < 80 and 0 <= q < 96 and a[p, q, 3] and not seen[p, q]: seen[p, q] = True; todo.append((p, q))
            if len(part) < 6:
                for v, u in part: a[v, u] = 0
    return Image.fromarray(a)


def main():
    pics = [cut(i) for i in FRAMES]; o = Image.new("RGBA", (96 * len(pics), 80), (0, 0, 0, 0))
    for k, p in enumerate(pics): o.paste(p, (k * 96, 0))
    o.save(ROOT / "assets/ship/cake-fall.png")
    (ROOT / "assets/ship/cake-fall.json").write_text(json.dumps({"cell": [96, 80], "floor": FLOOR, "tray": 36, "frames": len(pics)}), encoding="utf8")
    print("wrote assets/ship/cake-fall.png", o.size)


if __name__ == "__main__":
    main()
