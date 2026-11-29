"""F9: his lunch's frames composed on **the figure the game shows** (the user, 2026-11-29, of the clip made from his
standing picture: "His face still changes and his mouth is still, he is not eating. Not only his face changes, but he
himself changes. When he is eating, he has slightly bigger dimensions and other color tone"; "The lid is not an issue").

At his post the game plays his `idle` clip, and that figure is a px lower and a px slimmer than his standing picture,
with shading of its own: every clip built on the standing picture made him grow and change tone as it began. So here
**he is his idle's first frame in every frame, pixel for pixel**, and only this is laid over it:

- his near arm, bent, with the tray on its palm (a box of the holding still, `k5.png`, over his own hanging arm);
- what moves right of his body's front edge: his other hand, the lid, the sandwich (from the generated frames, as
  `process.py`'s rules leave them);
- the game's own tray;
- **his jaw, by rule, while he eats:** every other frame of the bite his chin is a px lower and his mouth open.

    python assets/source/people/officer-raw/lunch2/compose.py        (from the repo's root)

Writes his two clips into `assets/source/people/officer/` (`take`, `lunch`) and a sheet into docs/part-11-round-3/f9/."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE))
from keys import FLOOR, MID, load  # noqa: E402
import process  # noqa: E402

W, H = 80, 72
FRONT = 46                      # his body's front edge is at column 45 where the lunch stands
ARM = (29, 46, 35, 54)          # rows, columns: the box of his bent arm in the holding still
MOUTH = (26, 27)                # his mouth's row and his chin's, on the canvas (his idle's rows 18 and 19)
# His other hand's skin as the generator drew it (a far hand in deep shade: beside his own face it read as another
# man's, "other color tone") set a step lighter, toward his own skin's three tones.
SKIN = {(134, 55, 36): (183, 89, 60), (191, 102, 72): (218, 139, 104), (165, 76, 51): (191, 102, 72),
        (218, 139, 104): (234, 159, 116), (156, 73, 51): (191, 102, 72)}


def on_canvas(img):
    a = np.array(img.convert("RGBA"))
    bb = img.getbbox()
    out = np.zeros((H, W, 4), np.uint8)
    x0, y0 = MID - (bb[0] + bb[2]) // 2, FLOOR + 1 - bb[3]
    out[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a[:H - y0, :W - x0]
    return out


def chew(a):
    """His mouth open: his chin's row a px lower (over his collar's top row), his mouth's row doubled, its front px dark."""
    out = a.copy()
    m, c = MOUTH
    xs = np.where(a[c, :FRONT, 3] > 0)[0]
    x0, x1 = xs.min(), xs.max() + 1
    out[c + 1, x0:x1] = a[c, x0:x1]
    out[c, x0:x1] = a[m, x0:x1]
    skin = np.where((a[m, :FRONT, 0] > 150) & (a[m, :FRONT, 3] > 0))[0]
    if len(skin):
        out[c, skin.max()] = (110, 39, 39, 255)
        out[c, skin.max() - 1] = (110, 39, 39, 255)
    return out


def main():
    idle = on_canvas(Image.open(ROOT / "assets/source/people/officer/idle/0.png"))
    stand, k1, k2, k4, k5 = (load(HERE / f"{n}.png") for n in ("stand", "k1", "k2", "k4", "k5"))
    lunch = load(HERE.parent / "lunch/tray.png")
    lh, lw = lunch.shape[:2]
    tray = lunch[lh - 4:]
    at = (MID + 14 - lw // 2, FLOOR + 1 - 31 - 4)
    lx, ly = MID + 14 - lw // 2, FLOOR + 1 - 31 - lh

    # (His own hanging forearm and hand, below the box: taken off his hip, each of their px the trousers' or the
    # belt's own colour from just behind it in its row.)
    hip = idle.copy()
    for y in range(ARM[1] - 2, 60):
        for x in range(30, 52):
            r, g, b, al = (int(v) for v in hip[y, x])
            if al and r > 150 and r - b > 50:
                k = x - 1
                while k > 28 and (int(hip[y, k, 0]) > 150 and int(hip[y, k, 0]) - int(hip[y, k, 2]) > 50):
                    k -= 1
                hip[y, x] = hip[y, k]

    def base(arm_from=k5, box=ARM):
        """He as his idle has him, his near arm the box of `arm_from`."""
        out = hip.copy()
        r0, r1, c0, c1 = box
        out[r0:r1, c0:c1] = arm_from[r0:r1, c0:c1]
        return out

    def frame(g=None, lid=False, tray_on=True, sandwich=False, mouth=False):
        out = base()
        if g is not None:
            # (What moves is taken right of his body's front edge; beside his head, right of his face's own last px
            # in each row, so that his face is never drawn over: the sandwich comes to his lips, not across them.)
            for y in range(45):
                xs = np.where(idle[y, :, 3] > 0)[0]
                x0 = max(FRONT, int(xs.max()) + 1) if (y < 28 and len(xs)) else FRONT
                # (And never a px his standing picture has: the generated frames carry that picture's head, a px
                # higher and wider than his idle's, and its edge showed as specks over his cap and at its peak.)
                m = (g[y, x0:, 3] > 0) & ((stand[y, x0:, 3] == 0) if y < 28 else True)
                row = g[y, x0:].copy()
                for k in np.where(m)[0]:
                    c = tuple(int(v) for v in row[k, :3])
                    if c in SKIN:
                        row[k, :3] = SKIN[c]
                out[y, x0:][m] = row[m]
        if lid:
            sub = out[ly:ly + lh, lx:lx + lw]
            sub[lunch[..., 3] > 0] = lunch[lunch[..., 3] > 0]
        elif tray_on:
            sub = out[at[1]:at[1] + 4, at[0]:at[0] + lw]
            sub[tray[..., 3] > 0] = tray[tray[..., 3] > 0]
        if sandwich:
            sw = load(HERE / "sandwich.png")
            sy, sx = at[1] - sw.shape[0], MID + 14 - sw.shape[1] // 2
            sub = out[sy:sy + sw.shape[0], sx:sx + sw.shape[1]]
            sub[sw[..., 3] > 0] = sw[sw[..., 3] > 0]
        return chew(out) if mouth else out

    G = lambda name, i, **kw: process.rules(load(HERE / f"raw-{name}/{i}.png"), stand, k1, tray, at, **kw)
    # `take`: his arm up, in two steps (no tray in his picture: it is in her hands, in front of him).
    t2 = process.rules(load(HERE / "raw-take/3.png"), stand, stand, tray, at, has_tray=False)
    # (His arm half way: the rising forearm of the generated frame, down to its own lowest row; under it he is
    # his idle with the hanging arm off.)
    take = [base(t2, (29, 44, 35, 58)), frame(tray_on=False)]
    # (The lid's first generated frame, his fingertips alone at his chin, is left out: three dark px there read as
    # a beard.)
    lid = [frame(lid=True)] + [frame(G("lid", i), tray_on=True) for i in range(2, 5)] + [frame(sandwich=True)]
    bite = [frame(G("bite", i, clear_over=True), mouth=(i >= 4 and i % 2 == 0)) for i in range(1, 9)]
    fin = [frame(G("finish", i, clear_over=True), mouth=(i == 1)) for i in range(1, 4)]
    # (And he chews on, the sandwich gone, his mouth in plain sight: two rounds of his jaw over the empty tray.)
    chews = [frame(mouth=True), frame(), frame(mouth=True), frame()]
    clip = lid + bite + fin + chews + [frame(tray_on=False)]
    n = [len(lid), len(lid) + len(bite), len(lid) + len(bite) + len(fin), len(clip) - 1]
    marks = dict(hold=0, lid=[1, len(lid) - 2], open=len(lid) - 1, bite=[n[0], n[1] - 1], loop=[n[0] + 4, n[1] - 1],
                 fin=[n[1], n[2] - 1], chew=[n[2], n[3] - 1], bare=n[3],
                 mouth=[n[0] + i - 1 for i in range(1, 9) if i >= 4 and i % 2 == 0] + [n[1], n[2], n[2] + 2])
    import json
    (HERE / "marks.json").write_bytes(json.dumps(marks).encode("utf8"))
    dst = ROOT / "assets/source/people/officer"
    for name, frames in (("take", take), ("lunch", clip)):
        d = dst / name
        d.mkdir(exist_ok=True)
        for old in d.glob("*.png"):
            old.unlink()
        for i, a in enumerate(frames):
            Image.fromarray(a).save(d / f"{i}.png")
    allf = [idle] + take + clip
    cols = 9
    s = Image.new("RGBA", (cols * 56, ((len(allf) + cols - 1) // cols) * 66), (236, 227, 207, 255))
    for i, a in enumerate(allf):
        s.alpha_composite(Image.fromarray(a).crop((22, 6, 78, 72)), ((i % cols) * 56, (i // cols) * 66))
    s.resize((s.width * 5, s.height * 5), Image.NEAREST).save(ROOT / "docs/part-11-round-3/f9/composed.png")
    z = [idle, take[0], clip[0], clip[2], clip[8], clip[9], clip[10], clip[13], clip[14], clip[16]]
    zs = Image.new("RGBA", (len(z) * 40, 44), (236, 227, 207, 255))
    for i, f in enumerate(z):
        zs.alpha_composite(Image.fromarray(f).crop((26, 8, 66, 52)), (i * 40, 0))
    zs.resize((zs.width * 10, zs.height * 10), Image.NEAREST).save(ROOT / "docs/part-11-round-3/f9/composed-zoom.png")
    print("take", len(take), "lunch", len(clip), marks)


if __name__ == "__main__":
    main()
