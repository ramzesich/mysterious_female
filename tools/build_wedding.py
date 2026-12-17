"""The wedding party's own clips (the user, 2026-12-17: the sequence gone through; assets/source/people/wedding-raw/, its README has the jobs), cut off their flat grounds and set to each figure's own
colours in the people's sheets: assets/ship/wedding.png (cells of 112 x 84, rows of 12, the floor's line under row 81) + wedding.json.

  take      the planner tucks her clipboard away and holds out her hands (faces right)
  carry     her walk with the cake's tray (faces right); `tray`: where its middle and its foot are in each frame, from her middle and the floor line
  cheer     the couple as they hear of it: the bouquet up, his fists up, he turns, she takes his arm (they face left at the end)
  pair      their walk arm in arm (faces left)
  front, back   the planner with the tray before her, facing us as she turns, her back to us at the chapel's door (the user, 2026-12-17: "her hand(s) is(are) down")"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from no_mic import off
ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "assets/source/people/wedding-raw/tries"; P = ROOT / "assets/sprites"
CW, CH, COLS, LINE = 112, 84, 12, 82
HAND = 4
CLIPS = {"take": ("take5", [0, 1, 2, 3, 4, 5, 8], "planner", 40), "carry": ("carrywalk5", list(range(8)), "planner", 40),
         "cheer": ("cheer5", [0, 1, 2, 3, 4, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23], "couple", 57), "pair": ("pairwalk5", list(range(8)), "couple", 57),
         "front": ("front3.png", [0], "planner", 48), "back": ("back-own.png", [0], "planner", 48)}
WHO = {"planner": ["planner"], "couple": ["wed_groom", "wed_bride"]}


def colours(names):
    m = json.loads((P / "people.json").read_text(encoding="utf8")); sh = [np.array(Image.open(P / s).convert("RGBA")) for s in m["sheets"]]; out = set()
    for n in names:
        q = m["people"][n]
        for f in [q["stand"], q["front"], q["back"], *[i for a in q["anims"].values() for i in a]]:
            x, y = f % m["cols"] * 80, f // m["cols"] * 80
            for s in sh:
                if y < s.shape[0]: c = s[y:y + 80, x:x + 80]; out |= {tuple(v[:3]) for v in c.reshape(-1, 4) if v[3]}; break
                y -= s.shape[0]
    return np.array(sorted(out), int)


def cut(path, who):
    a = np.array(Image.open(path).convert("RGBA")); c = a[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; tray = None
    if who == "planner":
        mag = (r - g > 90) & (b - g > 90) & (r > 150); ground = (g - r > 60) & (g - b > 40); gone = mag | ground
        if mag.sum() > 60: ys, xs = np.nonzero(mag); tray = [int(round((xs.min() + xs.max() + 1) / 2)), int(ys.max() + 1)]
    else: gone = (b - r > 70) & (b - g > 45)
    return c, ~gone, tray


def nearer(pic):
    """Her far hand under the tray, HAND px nearer to her (the user, 2026-12-17: "Move this hand a few px to the right, it is too far"), and the generator's dark line between her hands out."""
    rows = slice(46, 56); far = pic[rows, 59:70].copy(); pic[rows, 55:70] = 0; pic[rows, 59 - HAND:70 - HAND] = far


def main():
    out, meta, pics = [], {"cell": [CW, CH], "cols": COLS, "line": LINE, "clips": {}}, []
    for clip, (src, frames, who, mid) in CLIPS.items():
        pal = colours(WHO[who]); trays = []; first = len(pics)
        for i in frames:
            c, on, tray = cut(RAW / src if src.endswith(".png") else RAW / src / f"{i:02d}.png", who)
            # (The generator's stray hand, in the air before her; and its loose specks: whatever does not hang together with the figure, but for a second hand under the tray.)
            lab = np.zeros(on.shape, int); parts = []
            for y, x in zip(*np.nonzero(on)):
                if lab[y, x]: continue
                todo, part = [(y, x)], []; lab[y, x] = len(parts) + 1
                while todo:
                    v, u = todo.pop(); part.append((v, u))
                    for dv in (-1, 0, 1):
                        for du in (-1, 0, 1):
                            q, w = v + dv, u + du
                            if 0 <= q < on.shape[0] and 0 <= w < on.shape[1] and on[q, w] and not lab[q, w]: lab[q, w] = len(parts) + 1; todo.append((q, w))
                parts.append(part)
            parts.sort(key=len, reverse=True)
            for part in parts[1:]:
                if who == "planner" and tray and abs(part[0][0] - tray[1]) < 5: continue
                if who == "couple" and len(part) > 150: continue
                for v, u in part: on[v, u] = False
            d = ((c[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1); rgb = pal[d]
            pic = np.zeros((CH, CW, 4), np.uint8); h, w = on.shape; pic[:h, :w][on] = np.concatenate([rgb, np.full((h, w, 1), 255)], -1)[on].astype(np.uint8)
            if who == "planner" and not src.endswith(".png"): off(pic)             # (her headset's microphone: the user, 2026-12-17)
            if clip == "carry": nearer(pic)
            pics.append(Image.fromarray(pic)); low = int(np.nonzero(on.any(1))[0].max()); trays.append([tray[0] - mid, LINE - tray[1]] if tray else None)
            print(clip, i, "lowest row", low, "tray", trays[-1], "left out", sum(len(q) for q in parts[1:]))
        meta["clips"][clip] = {"frames": list(range(first, len(pics))), "mid": mid, **({"tray": trays} if any(trays) else {})}
    sheet = Image.new("RGBA", (CW * COLS, CH * -(-len(pics) // COLS)))
    for k, p in enumerate(pics): sheet.paste(p, (k % COLS * CW, k // COLS * CH))
    sheet.save(ROOT / "assets/ship/wedding.png"); (ROOT / "assets/ship/wedding.json").write_text(json.dumps(meta), encoding="utf8"); print(sheet.size, len(pics))
    big = Image.new("RGBA", sheet.size, (236, 228, 208, 255)); big.alpha_composite(sheet); big.resize((sheet.width * 3 // 2, sheet.height * 3 // 2), 0).convert("RGB").save(RAW / "built.png")


if __name__ == "__main__":
    main()
