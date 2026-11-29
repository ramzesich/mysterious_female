"""F9, the clip made simpler on the user's word (2026-11-29, of the first clip: "1. The dish flies from her to his
hands 2. He hides the cover behind him, and it is visible, and doesn't make sense 3. He has three arms while eating
4. He cannot really tuck the cover under his arm. Let's simplify: 1. She handles him the dish properly 2. He removes
the cover with a similar motion, and the cover just disappears behind him 3. He finishes, and the plate/tray
disappears, and he lowers his hands to his regular pose").

From `try-1/` (PixMiniMax from `hold.png`), by rule, on its 80 x 72 canvas (his middle at column 28, his feet on row 70):

- frames 0 to 13 as they are but for what is behind his back: from frame 5 on, every pixel behind his back's own line
  (his outline in frame 0, row by row) is taken out: the lid he had carried down to his hip, and the arm that held it
  there, the third while he ate. So the lid goes behind him and is gone;
- `empty.png`: frame 13 with the sandwich off the tray (he has finished);
- `hands.png`: the same with the tray gone too: his arm as it held it. The start of the clip that lowers his hands;
- `stand-bare.png`, `hold-bare.png`: his standing picture, and him holding with the lunch taken out (the shirt it hid
  filled from his standing picture): the two ends of the clip in which his hands come up to the tray she holds out.

    python assets/source/people/officer-raw/lunch/cut.py        (from the repo's root)

Into `clean/` and the pictures named above; a sheet into docs/part-11-round-3/f9/."""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MID, FLOOR = 28, 70
LUNCH = (MID + 14 - 13, FLOOR + 1 - 30 - 15)          # the game's lunch's top left corner in every frame


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def main():
    out = HERE / "clean"
    out.mkdir(exist_ok=True)
    f0 = load(HERE / "try-1/0.png")
    lunch = load(HERE / "tray.png")
    rough = load(HERE / "rough.png")
    # (His back's line, row by row: the first opaque column of the first frame.)
    back = [int(np.argmax(f0[y, :, 3] > 0)) if (f0[y, :, 3] > 0).any() else 0 for y in range(f0.shape[0])]
    frames = []
    for i in range(14):
        a = load(HERE / f"try-1/{i}.png")
        if i >= 5:
            for y in range(a.shape[0]):
                a[y, :back[y]] = 0
            # (And the lid's edge where it showed in front of his hip, under his arm: nothing is drawn there in the
            # first frame.)
            low = a[43:61, 30:]
            low[f0[43:61, 30:, 3] == 0] = 0
        frames.append(a)
        Image.fromarray(a).save(out / f"{i}.png")
    lx, ly = LUNCH
    lh, lw = lunch.shape[:2]
    # He has finished: the sandwich off the tray. (It lies right of his front's line, column 35 on, over the tray's
    # own four rows.)
    empty = frames[13].copy()
    empty[ly:ly + lh - 4, 35:] = 0
    Image.fromarray(empty).save(HERE / "empty.png")
    # His standing picture alone, as the start picture has him.
    stand = rough.copy()
    box = stand[ly:ly + lh, lx:lx + lw]
    box[lunch[..., 3] > 0] = 0
    bare = load(ROOT / "assets/source/people/officer/stand.png")
    bb = Image.fromarray(bare).getbbox()
    full = np.zeros_like(rough)
    full[FLOOR + 1 - bb[3]:FLOOR + 1 - bb[3] + bare.shape[0], :][:, max(0, MID - (bb[0] + bb[2]) // 2):][:bare.shape[0], :bare.shape[1]] = bare[:, :full.shape[1] - max(0, MID - (bb[0] + bb[2]) // 2)]
    Image.fromarray(full).save(HERE / "stand-bare.png")
    # Him holding, the lunch taken out, what it hid of him filled from his standing picture.
    hold = load(HERE / "hold.png")
    hb = hold.copy()
    box = hb[ly:ly + lh, lx:lx + lw]
    m = lunch[..., 3] > 0
    box[m] = full[ly:ly + lh, lx:lx + lw][m]
    Image.fromarray(hb).save(HERE / "hold-bare.png")
    # The tray gone too: his arm as it held it; the four columns of his shirt the tray lay across from his standing
    # picture.
    hands = empty.copy()
    hands[ly + lh - 4:ly + lh, 30:] = 0
    hands[ly + lh - 4:ly + lh, 30:34] = full[ly + lh - 4:ly + lh, 30:34]
    Image.fromarray(hands).save(HERE / "hands.png")
    # His two clips for the people's build (`assets/source/people/officer/`), his middle on the canvas's middle column
    # as the build wants it (12 px aft of where these frames have him): `take`, his arm coming up (`take/`, the frames
    # of `take-raw/` with their stray pieces off and moved 4 px, by hand once); `lunch`, frames 0 to 13, then the empty
    # tray (14) and his arm with the tray gone (15).
    dst = ROOT / "assets/source/people/officer"

    # (His shirt's white: the clip's is a few levels darker than his standing picture's (217, 229, 233 against 221,
    # 234, 239) and fell on the palette's pale mint, a green shirt beside his own white one. Its pale blue-whites are
    # set to his standing picture's nearest. The tray's mint and pure white are not blue-whites and stay.)
    whites = np.array(sorted({tuple(int(v) for v in px[:3]) for px in bare.reshape(-1, 4) if px[3] and min(px[:3]) >= 200}))

    def put(a, path):
        a = a.copy()
        r, g, bl = (a[..., k].astype(int) for k in range(3))
        shirt = (a[..., 3] > 0) & (np.minimum(np.minimum(r, g), bl) >= 200) & (bl - r >= 5) & (bl - r <= 30)
        px = a[shirt][:, :3].astype(int)
        if len(px):
            a[shirt, :3] = whites[((px[:, None, :] - whites[None]) ** 2).sum(-1).argmin(1)]
        b = np.zeros_like(a)
        b[:, 12:] = a[:, :-12]
        path.parent.mkdir(exist_ok=True)
        Image.fromarray(b).save(path)

    for i in range(3):
        put(load(HERE / f"take/{i}.png"), dst / "take" / f"{i}.png")
    for i, a in enumerate(frames + [empty, hands]):
        put(a, dst / "lunch" / f"{i}.png")
    names = [Image.fromarray(f) for f in frames] + [Image.fromarray(x) for x in (empty, hands, full, hb)]
    W, H = 60, 66
    s = Image.new("RGBA", (9 * W, 2 * H), (236, 227, 207, 255))
    for k, im in enumerate(names):
        s.alpha_composite(im.crop((6, 6, 66, 72)), ((k % 9) * W, (k // 9) * H))
    s.resize((s.width * 5, s.height * 5), Image.NEAREST).save(ROOT / "docs/part-11-round-3/f9/clean.png")
    print("ok", len(frames))


if __name__ == "__main__":
    main()
