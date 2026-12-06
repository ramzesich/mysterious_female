"""The whole round in the game's full view (the user, 2026-12-06: "Do both, show me both version, full animation, in
game"): her stood under the photo (the renderer's snapshot, she and the old photo hidden: `full.png`), her back to us
(her sheet's `back`); in the photo, his approved game clips and the new yawn (seed 11, `raw-yawn-s11/`), every frame
cut from one fixed box (all his clips share their canvas and floor row) and shrunk the same way: he sits, yawns, gets
up (`stand-up`), strolls out to the right (`walk`, 10 frames a second, 9 px a second), cut at the photo's inner edge; a
beat on the empty photo, then she turns to us and shrugs (her `shrug`). One GIF per way of shrinking, 2x."""
import json
import os
from pathlib import Path
import importlib.util

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("t", HERE / "test.py"); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
pv = t.pv
T = Path(pv.T)
BOX = (8, 21, 56, 57)               # every clip's frames, on their shared 64 px canvas (floor row 56)
K = 2.4                             # 48 x 36 to 20 x 15: his still's 36 px to the photo cat's 15
FPS, SPEED = 10, 9


def frames(clip, n=None, d=None):
    d = d or (t.B / "clips" / clip)
    n = n or len(os.listdir(d))
    return [Image.open(Path(d) / f"{i}.png").convert("RGBA").crop(BOX) for i in range(n)]


def main():
    full = Image.open(T / "full.png").convert("RGBA")
    info = json.load(open(T / "full.json"))
    a = np.array(full)
    px, py = round(info["photo"]["x"] - info["scroll"][0]), round(info["photo"]["y"] - info["scroll"][1])
    col = a[:, px + 13, :3].astype(int)
    floor = next(y for y in range(140, 200) if col[y][0] > 150 and col[y][1] < 120)       # the floor's red first row
    wall = tuple(a[py + 12, px - 4])
    base = full.copy()
    base.paste(Image.new("RGBA", (28, 30), wall), (px - 1, py - 3))
    back, shrug = pv.her(127), [pv.her(i) for i in range(525, 533)]
    mid = px + 13
    yawn = frames(None, d=HERE / "raw-yawn-s11")
    sat, up, walk = frames("sat", 1), frames("stand-up"), frames("walk")
    for name, fn in (("majority", t.majority), ("box", t.box)):
        sm = lambda fs: [fn(f, K) for f in fs]
        Y, U, W, S0 = sm(yawn), sm(up), sm(walk), sm(sat)[0]
        low = max(np.nonzero(np.array(S0)[:, :, 3])[0])        # his floor row in the shrunk box
        oy = 16 - low                                            # on the photo's deck (its sitting cat's row)
        ox = -1
        seq = []                                                 # (his picture, x in the photo, her picture, ms)
        seq += [(S0, ox, back, 600)]
        seq += [(f, ox, back, 100) for f in Y[1:]]
        seq += [(S0, ox, back, 400)]
        seq += [(f, ox, back, 100) for f in U]
        x = float(ox)
        for i in range(60):
            x += SPEED / FPS
            if x >= 20:
                break
            seq.append((W[i % 16], round(x), back, 1000 // FPS))
        seq += [(None, 0, back, 600)] + [(None, 0, s, 100) for s in shrug] + [(None, 0, shrug[-1], 1500)]
        out, durs = [], []
        for cat, cx, her, ms in seq:
            c = Image.new("RGBA", (20, 20))
            if cat is not None:
                c.alpha_composite(cat, (cx, oy)) if cx >= 0 else c.alpha_composite(cat.crop((-cx, 0, cat.width, cat.height)), (0, oy))
            im = base.copy()
            im.alpha_composite(pv.photo(c), (px, py))
            im.alpha_composite(her, (mid - 42, floor - 83))
            out.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST))
            durs.append(ms)
        out[0].save(T / f"round-{name}.gif", save_all=True, append_images=out[1:], duration=durs, loop=0)
        # One still of the moment of his yawn, the photo enlarged beside it.
        k = 1 + len(Y) // 2
        out[k].save(T / f"round-{name}-yawn.png")
    print(T, "floor", floor, "photo", px, py)


if __name__ == "__main__":
    main()
