"""F9: the generated clips (`raw-take/`, `raw-lid/`, `raw-bite/`, `raw-finish/`; their jobs in the round's log) made
his by rule, every frame alike (see keys.py for why):

1. **His head is his standing picture's**, pixel for pixel: everything a frame drew in his head's rows (and over his
   cap) up to his face's own edge is cleared and his standing head laid there. What is right of his face stays: the
   lid on its way up, the sandwich at his mouth.
2. **Nothing behind his back:** left of his back's own line (the holding still's) every pixel is cleared: the lid,
   once it is over or behind him, is gone.
3. **The tray is the game's own**, its four rows laid back in every frame that has it.
4. **Below his arm he is the holding still**, row for row (his trousers and shoes never change).

Then his two clips are written into `assets/source/people/officer/` for the people's build: `take` (his arm coming
up under the tray she holds out) and `lunch` (he has it; the lid lifted and gone; the sandwich to his mouth, bitten;
finished; the tray empty; the tray gone).

    python assets/source/people/officer-raw/lunch2/process.py        (from the repo's root)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE))
from keys import FLOOR, HEAD_ROWS, MID, load  # noqa: E402

LOW = 45                    # from this row down he is the holding still (under his forearm)


def rules(a, stand, k1, tray, at, has_tray=True, clear_over=False):
    out = a.copy()
    out[FLOOR + 1:] = 0                     # (nothing under his floor line)
    # 1. his head
    edge = [0] * out.shape[0]
    for y in range(*HEAD_ROWS):
        xs = np.where(stand[y, :, 3] > 0)[0]
        edge[y] = int(xs.max()) + 1 if len(xs) else 0
    over = max(edge[HEAD_ROWS[0]:HEAD_ROWS[0] + 6])
    for y in range(0, HEAD_ROWS[1]):
        x1 = over if y < HEAD_ROWS[0] else edge[y]
        out[y, :x1] = 0
        if y >= HEAD_ROWS[0]:
            out[y, :x1] = stand[y, :x1]
    # (`clear_over`, the bite's frames: nothing right of his head above his mouth's rows either: the generator tipped
    # his head back to bite and left his cap's edge there.)
    if clear_over:
        for y in range(0, 21):
            out[y, (over if y < HEAD_ROWS[0] else edge[y]):] = 0
    # 2. nothing behind his back
    for y in range(HEAD_ROWS[1], out.shape[0]):
        xs = np.where(k1[y, :, 3] > 0)[0]
        if len(xs):
            out[y, :xs.min()] = 0
    # 4. below his arm
    out[LOW:] = k1[LOW:]
    # 3. the game's tray
    if has_tray:
        lx, ly = at
        th = tray.shape[0]
        sub = out[ly:ly + th, lx:lx + tray.shape[1]]
        sub[tray[..., 3] > 0] = tray[tray[..., 3] > 0]
    return out


def main():
    stand, k1, k2, k4, k5 = (load(HERE / f"{n}.png") for n in ("stand", "k1", "k2", "k4", "k5"))
    lunch = load(HERE.parent / "lunch/tray.png")
    lh, lw = lunch.shape[:2]
    tray = lunch[lh - 4:]
    at = (MID + 14 - lw // 2, FLOOR + 1 - 31 - 4)
    R = lambda name, i, **kw: rules(load(HERE / f"raw-{name}/{i}.png"), stand, k1, tray, at, **kw)
    # (His shirt's white as his standing picture's: the generator's is a few levels darker and falls on the palette's
    # mint. Pale blue-whites only: the tray's mint and pure white are not.)
    whites = np.array(sorted({tuple(int(v) for v in px[:3]) for px in stand.reshape(-1, 4) if px[3] and min(px[:3]) >= 200}))

    def shirt(a):
        a = a.copy()
        r, g, bl = (a[..., k].astype(int) for k in range(3))
        m = (a[..., 3] > 0) & (np.minimum(np.minimum(r, g), bl) >= 200) & (bl - r >= 5) & (bl - r <= 30)
        px = a[m][:, :3].astype(int)
        if len(px):
            a[m, :3] = whites[((px[:, None, :] - whites[None]) ** 2).sum(-1).argmin(1)]
        return a

    # `take`: his arm up (no tray in his picture: it is in her hands, in front of him).
    take = [rules(load(HERE / f"raw-take/{i}.png"), stand, stand, tray, at, has_tray=False) for i in (1, 2, 3)]
    # (Under his rising arm he is himself in these: the standing still's rows, not the holding one's, were laid.)
    # (The lid: his hand to its knob, the lid lifted, gone. The generator's next frame, the lid high over his head, is
    # left out: by rule 1 his arm over his cap is not drawn, and the lid hung there on a hand alone.)
    lid = [k1] + [R("lid", i) for i in range(1, 5)] + [k2]
    bite = [R("bite", i, clear_over=True) for i in range(1, 9)]
    fin = [R("finish", i, clear_over=True) for i in range(1, 4)] if (HERE / "raw-finish/1.png").exists() else []
    lunch_clip = lid + bite + fin + [k4, k5]
    marks = dict(lid=(0, len(lid)), bite=(len(lid), len(lid) + len(bite)), fin=(len(lid) + len(bite), len(lid) + len(bite) + len(fin)),
                 empty=len(lunch_clip) - 2, bare=len(lunch_clip) - 1)
    dst = ROOT / "assets/source/people/officer"
    for name, frames in (("take", take), ("lunch", lunch_clip)):
        d = dst / name
        d.mkdir(exist_ok=True)
        for old in d.glob("*.png"):
            old.unlink()
        for i, a in enumerate(frames):
            Image.fromarray(shirt(a)).save(d / f"{i}.png")
    Image.fromarray(bite[-1]).save(HERE / "bite-last.png")
    allf = take + lunch_clip
    W, H = 56, 66
    cols = 9
    s = Image.new("RGBA", (cols * W, ((len(allf) + cols - 1) // cols) * H), (236, 227, 207, 255))
    for i, a in enumerate(allf):
        s.alpha_composite(Image.fromarray(shirt(a)).crop((22, 6, 78, 72)), ((i % cols) * W, (i // cols) * H))
    s.resize((s.width * 5, s.height * 5), Image.NEAREST).save(ROOT / "docs/part-11-round-3/f9/processed.png")
    print("take", len(take), "lunch", len(lunch_clip), marks)


if __name__ == "__main__":
    main()
