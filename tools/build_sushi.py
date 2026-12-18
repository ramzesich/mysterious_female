"""The Sushi Bar made again (deck 12, 174 to 182 m; the user, 2026-12-18, 12BE, washed 12%, 12BL): the ship's own bar, its striped counter and canopy, its yellow stools, the window's round table. Its back as one picture, 384 x 128, into assets/ship/sushi/ with
sushi.json (the window's panes empty: the live sea and sky show; `front`: the glass case and the counter over the chef), as Cagney's (tools/build_cagneys.py; src/world/roompicture.js). Sources and jobs: assets/source/sushi/README.md."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from build_atrium import washed
ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets/source/sushi", ROOT / "assets/ship/sushi"
sys.path.insert(0, str(SRC))
WASH = 0.12
def room(sign_x=192, gap=5):
    import importlib.util
    sp = importlib.util.spec_from_file_location("sushi_sign", SRC / "sign.py"); sign = importlib.util.module_from_spec(sp); sp.loader.exec_module(sign)
    b, w = (np.array(Image.open(SRC / f"tries/{n}.png").convert("RGB")) for n in ("bar-s3", "window-s3"));
    b = b.copy(); b[126:] = b[125]                                                        # (a grey line along its foot)
    case = b[85:98, 52:119].copy(); b[85:98, 52:119] = b[82:83, 52:119]                    # the glass case: three rows of plain glass out, its top 40 px over the floor, as the chef's hands need it
    b[88:98, 52:119] = np.delete(case, (4, 5, 6), 0)
    for k, y in enumerate(range(102, 118)):                                                # the counter's stripes by rule: even, a lit and a shaded row each
        b[y, 25:146] = ((240, 232, 212), (214, 202, 178), (30, 32, 42), (24, 26, 34))[k % 4]
    b[118, 25:146] = (24, 26, 34); b[102:119, 25] = b[102:119, 145] = (20, 22, 30)
    for x0, x1 in ((30, 44), (128, 142)): b[90:98, x0:x1] = b[89:90, x0:x1]                # the two small red dishes out (the diners have their own plates)
    b[92:128, 0:21] = np.median(b[92:128, [21, 22]], 1)[:, None]; b[92:128, 150:165] = b[92:128, 148:149]; b[92:128, 165:173] = np.median(b[92:128, 178:192], 1)[:, None]   # the stools out: the diners' own pictures have theirs
    for y0, y1 in ((15, 65), (70, 123)):                                                   # the screen's slats straight up and down (one was broken), their grain kept faint
        q = b[y0:y1, 213:250].astype(float); b[y0:y1, 213:250] = (np.median(q, 0)[None] * 0.8 + q * 0.2).round()
    b[13:30, 13:158] = (26, 29, 34)                                # the canopy's second stripe out: the sign 3 px higher, clear of the chef's thought cloud
    w = match(w, b); a = np.concatenate((w[:, :107], b, w[:, 107:]), 1)
    return sign.light(a, "SUSHI", sign_x, 16, gap, (121, 14, 263, 27))
def match(w, b):
    """The window's end in the bar's own tones: its slate and its ceiling, each brought to the bar's mean (the glass, the wood, the cups left as they are)."""
    o = w.astype(float); slate = lambda q: (q.max(-1) < 125) & (q.max(-1).astype(int) - q.min(-1) < 34)
    for m, t in ((slate(w), np.median(b[40:80, 2:12].reshape(-1, 3), 0) / np.median(w[20:80, 111:126].reshape(-1, 3), 0)),): o[m] *= t
    o[118:127] = o[119:].copy()                                                    # (its skirting a row lower than the bar's)
    for y in range(11): o[y] *= np.median(b[y], 0) / np.median(w[y], 0)
    return o.clip(0, 255).round().astype(np.uint8)
def glass(a):
    """The window's glass, and what stands before it left whole."""
    c = a.astype(int); return (c[..., 2] > 130) & (c[..., 0] < 195) & (c[..., 2] - c[..., 0] > 34) & (np.arange(384)[None] < 104)
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a = room(); g = glass(a); im = np.array(washed(Image.fromarray(a).convert("RGBA"), WASH) if WASH else Image.fromarray(a).convert("RGBA")); im[g] = 0
    ys, xs = np.where(g); box = [int(v) for v in (xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)]
    Image.fromarray(im).save(OUT / "room.png"); json.dump(dict(width=384, height=128, wash=WASH, front=[[159, 88, 67, 10], [128, 98, 128, 30]], panes=[box]), open(OUT / "sushi.json", "w")); print(open(OUT / "sushi.json").read())
