"""Teppanyaki made again (deck 12, 182 to 194 m; the user, 2026-12-18, 12BO): the ship's own of today: dark panels, two grills under hoods with a lit lattice band, blossom panels, its sign of light tubes. Its back as one picture, 576 x 128, into
assets/ship/teppanyaki/ with teppanyaki.json (no window; `front`: the two counters over their chefs), as the Sushi Bar's (tools/build_sushi.py; src/world/roompicture.js). One redrawn grill serves both, 240 px apart. Sources and jobs: assets/source/teppanyaki/README.md."""
import importlib.util, json
from pathlib import Path
import numpy as np
from PIL import Image
from build_atrium import washed
ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/teppanyaki", ROOT / "assets/ship/teppanyaki"
WASH, GRILLS = 0.12, (163, 403)                   # the grills' middles, where the flames stand (`haz_flare`)
LOW = 7                                           # the counters' height, px taken out of their wood (the user, 2026-12-18: the people too big; 36 px were a bar's, 29 a table's beside her)
def lowered(a):
    for c in GRILLS:
        o = a[:, c - 54:c + 54].copy(); n = o.copy(); n[92:92 + LOW] = o[92 - LOW:92]; n[92 + LOW:108 + LOW] = o[92:108]; a[:, c - 54:c + 54] = n
    return a
def room():
    s = importlib.util.spec_from_file_location("tube_sign", ROOT / "assets/source/sushi/sign.py"); sign = importlib.util.module_from_spec(s); s.loader.exec_module(sign)
    g, m = (np.array(Image.open(SRC / f"tries/{n}.png").convert("RGB")).astype(float) for n in ("grill-s3", "middle-s3"))
    slate = (m.max(-1) < 125) & (m.max(-1) - m.min(-1) < 40); m[slate] *= np.median(g[60:85, 100:118].reshape(-1, 3), 0) / np.median(m[60:85, 96:108].reshape(-1, 3), 0)      # the middle in the grill's own tones: its slate, its ceiling
    for y in range(10): m[y] *= np.median(g[y], 0) / np.median(m[y], 0)
    m = m.clip(0, 255); m[126:] = m[125]; a = np.concatenate((g[:, :232], m[:, :108], g[:, 100:232], m[:, 116:220]), 1).round().astype(np.uint8)
    a[16:36, 8:94] = np.median(a[50:60, 96:100].reshape(-1, 3), 0); a[16:35, 10:93] = (26, 28, 36); a[[16, 34], 10:93] = (238, 222, 184)                                      # the sign's board by rule
    a = lowered(a)
    return sign.light(a, "TEPPANYAKI", 51.5, 21, 1, (11, 18, 91, 32))
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); washed(Image.fromarray(room()).convert("RGBA"), WASH).save(OUT / "room.png")
    json.dump(dict(width=576, height=128, wash=WASH, front=[[c - 45, 94 + LOW, 92, 34 - LOW] for c in GRILLS], panes=[]), open(OUT / "teppanyaki.json", "w")); print(open(OUT / "teppanyaki.json").read())
