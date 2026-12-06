"""The tarp's clips made into frames (2026-12-06): each PixMiniMax frame (clips/<clip>/raw_N.png, 256 x 80 on the grey)
is aligned to CJ (try2.png) by the stack's best shift, then CJ's own stack is put back in the columns from JOIN on, the
generated corner kept forward of it; cut out of the grey. Into frames/<clip>-N.png, and frames.json: each frame's flap
(its pixels forward of JOIN): its box [x0, y0, x1, y1] in the canvas (the floor the bottom row, 79), so the hit can test
her against the cloth as drawn.

    python assets/source/things/tarp/frames.py"""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
JOIN = 103
BG = (199, 202, 208)
CLIPS = {"rise": range(0, 9), "flutter": range(0, 9), "fall": range(0, 9),
         # (the corner lying on the deck at rest, the user, 2026-12-06: its lift into the flutter and its settle back)
         "lift-a": range(0, 9), "lift-b": range(0, 9), "settle-a": range(0, 9), "settle-b": range(0, 9)}


def shift_of(a, b):
    best = None
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            n = 0
            for x in range(115, 245, 2):
                for y in range(34, 76, 2):
                    p, q = a.getpixel((x, y)), b.getpixel((x + dx, y + dy))
                    n += sum(abs(i - j) for i, j in zip(p, q)) > 40
            if best is None or n < best[0]:
                best = (n, dx, dy)
    return best


def cut(im):
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if all(abs(c - k) <= 12 for c, k in zip((r, g, b), BG)):
                px[x, y] = (0, 0, 0, 0)
    return im


def main():
    base = Image.open(HERE / "try2.png").convert("RGB")
    (HERE / "frames").mkdir(exist_ok=True)
    meta = {}
    for clip, idx in CLIPS.items():
        meta[clip] = []
        for i in idx:
            raw = Image.open(HERE / "clips" / clip / f"raw_{i}.png").convert("RGB")
            n, dx, dy = shift_of(base, raw)
            moved = Image.new("RGB", raw.size, BG)
            moved.paste(raw, (-dx, -dy))
            out = base.copy()
            op = out.load()
            for y in range(out.height):
                for x in range(JOIN):
                    op[x, y] = moved.getpixel((x, y))
            c = cut(out)
            # specks of the generator's ground left forward of the stack: pieces under 4 px go
            cp = c.load()
            seen = set()
            for y in range(c.height):
                for x in range(JOIN):
                    if cp[x, y][3] and (x, y) not in seen:
                        st, piece = [(x, y)], []
                        seen.add((x, y))
                        while st:
                            a, b_ = st.pop()
                            piece.append((a, b_))
                            for nx, ny in ((a + 1, b_), (a - 1, b_), (a, b_ + 1), (a, b_ - 1)):
                                if 0 <= nx < c.width and 0 <= ny < c.height and (nx, ny) not in seen and cp[nx, ny][3]:
                                    seen.add((nx, ny))
                                    st.append((nx, ny))
                        if len(piece) < 4 and all(p[0] < JOIN - 2 for p in piece):
                            for p in piece:
                                cp[p] = (0, 0, 0, 0)
            c.save(HERE / "frames" / f"{clip}-{i}.png")
            flap = c.crop((0, 0, JOIN - 2, c.height)).getbbox()
            meta[clip].append(dict(shift=[dx, dy], misses=n, flap=list(flap) if flap else None))
            print(clip, i, "shift", dx, dy, "misses", n, "flap", flap)
    (HERE / "frames.json").write_text(json.dumps(meta, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
