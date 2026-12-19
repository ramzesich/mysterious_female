"""The two's clips, 80 x 80, the table's middle column 40, the floor's line the foot, into ../seas_turban/ and ../seas_burgundy2/. He: tries/nod-s21 (PixMiniMax from man.png back to it), each frame the
still's own pixels but for what moves. She: the sip of ../extravagant-raw/clean/turban/. After a change: clips.py, tools/build_people.py, tools/build_heads.py, tools/build_ship_map.py; the rates are in tools/cast.py too."""
import shutil
import numpy as np
from PIL import Image
from cut import H, lady, man
STILL = np.array(Image.open(H / "man.png").convert("RGB")).astype(int)
# who: clip: (its frames, frames a second in the game)
CLIPS = {"man": {"hold": ([0], 0.35), "drowse": ([2, 5, 6, 7, 8], 4), "sleep": ([10, 13], 0.8), "start": ([17, 18, 19], 10), "settle": ([20, 21, 22, 23], 5)},
         "lady": {"hold": ([0], 0.2), "sip": (list(range(16)), 8)}}
CYCLE = {"man": [("hold", 1), ("drowse", 1), ("sleep", 2), ("start", 1), ("settle", 1)], "lady": [("hold", 1), ("sip", 1)]}
OUT = {"man": "seas_burgundy2", "lady": "seas_turban"}
def cell(who, i):
    if who == "lady": return lady(i)
    a = np.array(Image.open(H / f"tries/nod-s21/{i:02d}.png").convert("RGB")).astype(int); a[a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 60] = (0, 200, 60)
    d = np.abs(a - STILL).sum(-1) > 54; d[66:] = False; d[:, :68] = False; o = STILL.copy(); o[d] = a[d]; return man(Image.fromarray(o.astype(np.uint8)))
if __name__ == "__main__":
    for who, L in CLIPS.items():
        out = H.parent / OUT[who]; shutil.rmtree(out, ignore_errors=True); out.mkdir()
        for n, (fr, _) in L.items():
            (out / n).mkdir()
            for k, i in enumerate(fr): cell(who, i).save(out / n / f"{k}.png")
        shutil.copy(out / "hold/0.png", out / "stand.png")
