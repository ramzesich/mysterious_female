"""The ceremony's clips (12V, the user, 2026-12-17; assets/source/people/ceremony-raw/, its README has the jobs), cut off their flat grounds, each figure set to its own colours in its sheet, every bouquet's
roses to the bride's: assets/ship/ceremony.png (cells of 128 x 104, rows of 12, the floor's line under row 99) + ceremony.json; and the bouquet alone (bouquet-0 to -3, a quarter turn apart)."""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_wedding import colours
ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "assets/source/people/ceremony-raw"; T = RAW / "tries"; P = ROOT / "assets/sprites"
CW, CH, COLS, LINE = 128, 104, 12, 100
B, G = "blue", "green"
# clip: (its folder or picture, its frames, whose colours, its ground, the column of their middle in the source)
CLIPS = {"kiss": ("kiss5", [0, 1, 2, 3, 4, 5, 17, 18, 19], ["wed_groom", "wed_bride"], B, 64), "toss": ("toss5", [0, 1, 2, 3, 4, 5, 6, 7, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24], ["wed_bride"], B, 48),
         "bride": ("brideidle5", list(range(8)), ["wed_bride"], B, 48), "clap-groom": ("clapgroom5", [1, 2, 3, 4, 5, 6], ["wed_groom"], B, 48), "clap-young": ("clapyoung5", [1, 2, 3, 4, 5, 6], ["wed_guest_d"], G, 48),
         "bat-young": ("batyoung5", [1, 4, 5, 6, 7], ["wed_guest_d"], G, 48), "clap-hat": ("claphat5", list(range(1, 8)), ["wed_guest_b"], G, 48), "bat-mint": ("batmint5", list(range(8)), ["wed_guest_c"], B, 48),
         "joy-mint": ("joymint5", list(range(8)), ["wed_guest_c"], B, 48), "toast": ("toast5", list(range(8)), ["wed_guest_a"], B, 48), "old-gets": ("oldgets5", [5, 6, 7, 8], ["wed_guest_a"], B, 48),
         "catch": ("catch3.png", [0], ["her"], G, 48), "joy": ("herjoy5", list(range(12)), ["her"], G, 48)}
HAS = {"old-gets", "catch", "joy"}          # (a bouquet of the generator's own pinks in it)


def hers():
    a = np.array(Image.open(P / "her.png").convert("RGBA")).reshape(-1, 4); return np.array(sorted({tuple(v[:3]) for v in a if v[3]}), int)


def pieces(on):
    lab = np.zeros(on.shape, bool); out = []
    for y, x in zip(*np.nonzero(on)):
        if lab[y, x]: continue
        todo, part = [(y, x)], []; lab[y, x] = True
        while todo:
            v, u = todo.pop(); part.append((v, u))
            for dv in (-1, 0, 1):
                for du in (-1, 0, 1):
                    q, w = v + dv, u + du
                    if 0 <= q < on.shape[0] and 0 <= w < on.shape[1] and on[q, w] and not lab[q, w]: lab[q, w] = True; todo.append((q, w))
        out.append(part)
    return sorted(out, key=len, reverse=True)


def main():
    bride = colours(["wed_bride"]); sat = lambda c: c.max(-1).astype(int) - c.min(-1)
    roses = np.array([c for c in bride if c[0] > 150 and c[0] - c[1] > 70 and c[2] > 60 and c[2] > c[1]], int); roses = roses[np.argsort(roses.sum(1))]; print("the roses", roses.tolist())
    pics, meta, flying = [], {"cell": [CW, CH], "cols": COLS, "line": LINE, "clips": {}}, None
    for clip, (src, frames, who, ground, mid) in CLIPS.items():
        pal = hers() if who == ["her"] else colours(who); first = len(pics)
        for i in frames:
            a = np.array(Image.open(T / src if src.endswith(".png") else T / src / f"{i:02d}.png").convert("RGBA")); c = a[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]
            on = ~((b - r > 70) & (b - g > 45)) if ground == B else ~((g - r > 60) & (g - b > 40))
            parts = pieces(on); keep = [p for p in parts if len(p) > 400]          # (a figure; the two at the altar may stand apart)
            if clip == "toss" and flying is None and i == 15:
                q = next(p for p in parts if 40 < len(p) < 400); ys, xs = zip(*q); flying = Image.fromarray(np.where((np.isin(np.arange(on.size).reshape(on.shape), [y * on.shape[1] + x for y, x in q]))[..., None], a, 0).astype(np.uint8)).crop((min(xs), min(ys), max(xs) + 1, max(ys) + 1))
            m = np.zeros(on.shape, bool)
            for p in keep:
                for y, x in p: m[y, x] = True
            if not m.any(): m = on
            new = pal[((c[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)]
            if clip in HAS:
                pink = m & (r > 150) & (r - g > 55) & (b > 80) & (b > g - 5); green = m & (g > r + 8) & (g > b) & (g < 150)
                v = c.sum(-1); lo, hi = 330, 640; k = np.clip((v - lo) / (hi - lo) * len(roses), 0, len(roses) - 1).astype(int)
                # (Only where the flowers are: her tie and her cheeks are red too.)
                lab = pieces(pink); flower = np.zeros(on.shape, bool)
                for p in lab:
                    if len(p) >= 12:
                        ys, xs = zip(*p); flower[max(0, min(ys) - 3):max(ys) + 6, max(0, min(xs) - 3):max(xs) + 4] = True
                new = np.where((pink & flower)[..., None], roses[k], new); gr = np.array([[0x1b, 0x4d, 0x2b], [0x16, 0x5a, 0x4c], [0x23, 0x90, 0x63]]); new = np.where((green & flower)[..., None], gr[np.clip((v - 100) // 90, 0, 2)], new)
            pic = np.zeros((CH, CW, 4), np.uint8); h, w = on.shape; dx = 64 - mid; full = np.zeros((h, w, 4), np.uint8); full[m] = np.concatenate([new, np.full((h, w, 1), 255)], -1)[m].astype(np.uint8)
            pic[:, max(0, dx):max(0, dx) + w] = full; pics.append(Image.fromarray(pic))
        low = [int(np.nonzero(np.array(p)[..., 3].any(1))[0].max()) for p in pics[first:]]; print(clip, len(frames), "lowest rows", low)
        meta["clips"][clip] = list(range(first, len(pics)))
    sheet = Image.new("RGBA", (CW * COLS, CH * -(-len(pics) // COLS)))
    for k, p in enumerate(pics): sheet.paste(p, (k % COLS * CW, k // COLS * CH))
    sheet.save(ROOT / "assets/ship/ceremony.png"); f = np.array(flying); on = f[..., 3] > 0; f[..., :3][on] = bride[((f[..., :3][on].astype(int)[:, None] - bride[None]) ** 2).sum(-1).argmin(-1)]
    n = max(flying.size); sq = Image.new("RGBA", (n, n)); sq.paste(Image.fromarray(f), ((n - flying.width) // 2, (n - flying.height) // 2)); strip = Image.new("RGBA", (n * 4, n))
    for k in range(4): strip.paste(sq.rotate(90 * k), (k * n, 0))
    strip.save(ROOT / "assets/ship/bouquet.png"); meta["bouquet"] = n; (ROOT / "assets/ship/ceremony.json").write_text(json.dumps(meta), encoding="utf8"); print(sheet.size, len(pics), "bouquet", n)
    big = Image.new("RGBA", sheet.size, (236, 228, 208, 255)); big.alpha_composite(sheet); big.convert("RGB").save(T / "built.png")


if __name__ == "__main__":
    main()
