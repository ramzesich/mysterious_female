"""Cagney's made again (deck 12, 164 to 174 m; the user, 2026-12-18: "It makes zero sense now", 12AV, 12AZ: washed 8%): one restaurant round its open kitchen, the roof ladder in the kitchen's service shaft. Its back as one picture, 480 x 128, into
assets/ship/cagneys/ with cagneys.json (the window's panes empty: the live sea and sky show), as Le Bistro's and Los Lobos' (tools/build_restaurants.py; src/world/roompicture.js). Sources and jobs: assets/source/cagneys/README.md."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from build_atrium import washed
ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/cagneys", ROOT / "assets/ship/cagneys"
sys.path.insert(0, str(SRC))
WASH, GLASS = 0.08, (143, 204, 242)
def room():
    k, w = (np.array(Image.open(SRC / f"tries/{n}.png").convert("RGB")) for n in ("kitchen-s3", "walls-s3"))
    k = k.copy()
    for x in range(184, 242):                                  # (the hood's vents, smeared like writing: its plain steel from over them, darker down)
        for y in range(22, 34):
            if 24 <= y <= 33 and abs(x - 212) < 12 + (y - 14) * 1.15: k[y, x] = (k[21, x].astype(int) * (34 - y) + k[34, x].astype(int) * 0 + np.array((150, 158, 168)) * (y - 21)) // 13
    a = np.zeros((128, 480, 3), np.uint8); a[:, :122] = w[:, :122]; a[:, 354:] = w[:, 122:]; a[:, 112:366] = k[:, :254]
    a[127, 112:366] = a[126, 112:366]                           # (a grey line along its foot)
    for x0, x1, x in ((104, 113, 100), (364, 371, 374)): a[:9, x0:x1] = a[:9, x:x + 1]; a[9:13, x0:x1] = np.where((np.arange(x0, x1) < 111)[None, :, None] if x0 < 200 else (np.arange(x0, x1) > 366)[None, :, None], a[9:13, x:x + 1], a[9:13, x0:x1])
    import sign
    a = sign.letter(a, 19, 23, 103, 44)
    up, rods = a[17:53, 13:106].copy(), a[9:13, 13:106].copy(); a[13:53, 13:111] = a[54:74, 13:111].repeat(2, 0)[::-1]; a[13:49, 18:111] = up; a[9:13, 18:111] = rods; a[9:13, 13:18] = a[9:13, 60:61]
    # (4 px up and 5 aft: the checkpoint's lamp under it, the doorway's edge forward of it.)
    # The shaft's middle on the game's ladder (152): 10 columns out of its plates forward of it, the pillar aft by as much, the wall's stile wider; its steel darker, the pale ladder to be seen on it.
    b = a.copy(); b[:, 122:137] = a[:, 112:127]; b[:, 112:122] = a[:, 108:109]; b[13:77, 112:122] = a[13:77, 371:381]; b[9:120, 137:169] = a[9:120, 137:169]; a = b
    z = (slice(12, 119), slice(136, 170)); a[z] = (a[z] * np.array((0.50, 0.53, 0.60))).astype(np.uint8)
    return a
def panes(a):
    c = a.astype(int); return (np.abs(c - np.array(GLASS)).sum(-1) < 60) & (np.arange(480)[None] > 380)
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a = room(); g = panes(a); im = np.array(washed(Image.fromarray(a).convert("RGBA"), WASH) if WASH else Image.fromarray(a).convert("RGBA")); im[g] = 0
    ys, xs = np.where(g); Image.fromarray(im).save(OUT / "room.png"); json.dump(dict(width=480, height=128, wash=WASH, front=[[170, 81, 184, 47]], panes=[[int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]]), open(OUT / "cagneys.json", "w")); print(open(OUT / "cagneys.json").read())
