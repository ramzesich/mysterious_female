"""CB's clips cut out (2026-12-06): each frame of wrap-a (contact, wrap, stagger) and off-b (the pull-off, the canvas back
on the deck, her hair smoothed) against the set (`set.png`: green, the stack with no corner): what is not green and not
the set's own pixel is hers or the canvas's; the generator's green fringe (green well over red and blue) goes; pieces
under 6 px go. The stack's columns (from 168) are the world's and are left out, but for the canvas lying over its front
(166 to 171, where the set has the stack's front edge). Each frame's stack is first checked against the set (a shift is
printed). The last frame of off-b is its pinned end exactly (end-stand.png). Into frames/<clip>-N.png (256 x 96, the
floor row 95).

    python assets/source/things/tarp/gag/cut.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CLIPS = {"wrap-a": 17, "off-b": 17, "wrap0-a": 17, "wrap0-b": 17, "wrap2-a": 17, "wrap2-b": 17, "wrap6-a": 17, "wrap6-b": 17}
STACK = 168


def stack_shift(a, b):
    best = None
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            n = 0
            for x in range(180, 250, 2):
                for y in range(52, 92, 2):
                    n += sum(abs(p - q) for p, q in zip(a.getpixel((x, y)), b.getpixel((x + dx, y + dy)))) > 40
            if best is None or n < best[0]:
                best = (n, dx, dy)
    return best


def cut(raw, setp):
    W, H = raw.size
    out = Image.new("RGBA", raw.size, (0, 0, 0, 0))
    rp, sp, op = raw.load(), setp.load(), out.load()
    for y in range(H):
        for x in range(min(W, STACK + 3)):
            r, g, b = rp[x, y]
            if g > 120 and g > r + 50 and g > b + 50:
                continue
            if x >= 160 and sum(abs(p - q) for p, q in zip(rp[x, y], sp[x, y])) < 40:
                continue
            op[x, y] = (r, g, b, 255)
    seen = set()
    for y in range(H):
        for x in range(W):
            if op[x, y][3] and (x, y) not in seen:
                st, pc = [(x, y)], []
                seen.add((x, y))
                while st:
                    a, c = st.pop()
                    pc.append((a, c))
                    for nx, ny in ((a + 1, c), (a - 1, c), (a, c + 1), (a, c - 1)):
                        if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and op[nx, ny][3]:
                            seen.add((nx, ny))
                            st.append((nx, ny))
                if len(pc) < 6:
                    for p in pc:
                        op[p] = (0, 0, 0, 0)
    return out


def main():
    setp = Image.open(HERE / "set.png").convert("RGB")
    (HERE / "frames").mkdir(exist_ok=True)
    for clip, n in CLIPS.items():
        for i in range(n):
            raw = Image.open(HERE / clip / f"raw_{i}.png").convert("RGB")
            if clip == "off-b" and i == n - 1:
                raw = Image.open(HERE / "end-stand.png").convert("RGB")
            if clip.startswith("wrap") and i == 0:
                raw = Image.open(HERE / ("start-run4.png" if clip == "wrap-a" else f"start-run{clip[4]}.png")).convert("RGB")
            if clip.startswith("wrap") and clip != "wrap-a" and i == n - 1:
                raw = Image.open(HERE / "wrap-a" / "raw_16.png").convert("RGB")
            m, dx, dy = stack_shift(setp, raw)
            cut(raw, setp).save(HERE / "frames" / f"{clip}-{i}.png")
            if dx or dy or m > 30:
                print(clip, i, "stack shift", dx, dy, "misses", m)
    print("done")


if __name__ == "__main__":
    main()
