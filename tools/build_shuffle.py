"""The shuffleboard's lady with a cue (deck 12, 54; the user, 2026-12-17; assets/source/people/shuffle_b-raw/, its README has the jobs): her push cut off its flat grounds (the generator's own, one a frame: filled from the
picture's edge up to her outline), her loose specks out, set to her own colours in the people's sheets and the man's cue's: assets/ship/shuffle.png (a row of cells, she faces right) + shuffle.json (`mid` her shoes' middle
as she stands, `line` the floor's, `head` how far ahead of `mid` her cue's head reaches in each frame)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from build_wedding import colours
ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "assets/source/people/shuffle_b-raw"
TEAL = (0x0b, 0x5e, 0x65), (0x0b, 0x8a, 0x8f)
FRAMES, MID, LINE = [0, 1, 2, 3, 4, 5], 44, 90


def region(ok, seeds):
    out, todo = np.zeros(ok.shape, bool), [s for s in seeds if ok[s]]
    for s in todo: out[s] = True
    while todo:
        y, x = todo.pop()
        for q, w in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= q < ok.shape[0] and 0 <= w < ok.shape[1] and ok[q, w] and not out[q, w]: out[q, w] = True; todo.append((q, w))
    return out


def main():
    pal, cue = colours(["shuffle_b"]), colours(["shuffle_a"]); cue = np.array([c for c in cue if c[0] > 120 and c[0] > c[2] + 60 and c[1] > c[2] + 30])      # (the man's cue's yellows)
    sheet, head = Image.new("RGBA", (112 * len(FRAMES), 96)), []
    for k, i in enumerate(FRAMES):
        c = np.array(Image.open(RAW / "push5" / f"{i}.png").convert("RGB")).astype(int); h, w, _ = c.shape
        near = np.abs(c - c[0, 0]).max(-1) < 26
        edge = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
        on = ~region(near, edge)
        best = None
        left = on.copy()
        while left.any():
            y, x = next(zip(*np.nonzero(left))); p = region(left, [(y, x)]); left &= ~p
            if best is None or p.sum() > best.sum(): best = p
        yellow = (c[..., 0] > 150) & (c[..., 2] < 80) & (c[..., 1] - c[..., 2] > 35) & (np.arange(w)[None, :] > 50)
        # (Her cue joined to her corner to corner here and there: whatever of it hangs by a corner is hers too.)
        for _ in range(60):
            grown = np.zeros_like(best); grown[1:-1, 1:-1] = np.any([best[1 + a:h - 1 + a, 1 + b:w - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
            more = grown & on & ~best & (np.arange(w)[None, :] > 50)
            if not more.any(): break
            best |= more
        lum = c @ np.array([.3, .59, .11]); rgb = pal[((c[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)]
        # (Her tracksuit's teal, which the nearest of her sheet's colours turns green.)
        teal = (c[..., 2] > c[..., 0] + 22) & (c[..., 1] > c[..., 0] + 22) & (lum < 150) & (lum > 45)
        rgb = np.where(teal[..., None], np.where((lum > 88)[..., None], TEAL[1], TEAL[0]), rgb)
        rgb = np.where(yellow[..., None], cue[np.abs(lum[..., None] - (cue @ np.array([.3, .59, .11]))[None, None]).argmin(-1)], rgb)
        # (Pale specks of the ground left on the outside of her outline.)
        for _ in range(3):
            pad = np.pad(best, 1); empty = sum((~pad[1 + a:h + 1 + a, 1 + b:w + 1 + b]).astype(int) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            best &= ~((empty >= 1) & (lum > 120) & ~yellow)
        pic = np.zeros((h, w, 4), np.uint8); pic[best] = np.concatenate([rgb, np.full((h, w, 1), 255)], -1)[best]
        sheet.paste(Image.fromarray(pic), (112 * k, 0)); ys, xs = np.nonzero(best & yellow & (np.arange(h)[:, None] > 78)); head.append(int(xs.max()) + 1 - MID)
        print(i, "lowest", np.nonzero(best.any(1))[0].max(), "box", np.nonzero(best.any(0))[0][[0, -1]], "head", head[-1])
    # (The disc that slides: drawn by rule, 9 x 4, as big beside her as the ship's are, 15 cm; the game's old one was 4 px.)
    D, R, L, B = (0x2e, 0x22, 0x2f), (0xe8, 0x3b, 0x3b), (0xf6, 0x81, 0x81), (0xae, 0x23, 0x34); disc = Image.new("RGBA", (9, 4))
    for y, row in enumerate((".DDDDDDD.", "DLLRRRRRD", "DRRRRRBBD", ".DDDDDDD.")):
        for x, q in enumerate(row):
            if q != ".": disc.putpixel((x, y), {"D": D, "R": R, "L": L, "B": B}[q] + (255,))
    disc.save(ROOT / "assets/ship/shuffle-disc.png")
    sheet.save(ROOT / "assets/ship/shuffle.png"); (ROOT / "assets/ship/shuffle.json").write_text(json.dumps({"cell": [112, 96], "mid": MID, "line": LINE, "head": head}), encoding="utf8")


if __name__ == "__main__":
    main()
