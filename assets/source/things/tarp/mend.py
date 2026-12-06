"""Mends to the tarp's frames (2026-12-06), run after frames.py, in place on frames/<name>.png:

- a piece forward of the stack not joined to the cloth (the generator's frayed rope end come off its tip, settle-b 2 to
  5): taken out and drawn again as a rope from the cloth's nearest pixel to where the piece was, 2 px thick, in the
  rope's two browns, so the rope stays on the tip in every frame;
- settle-b-5: the stack's front outline drawn through the drape (columns 99 and 100, where the drape lies across
  them): filled with the cloth's own colour two px forward.

    python assets/source/things/tarp/mend.py"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
JOIN = 103
ROPE_D, ROPE_L = (82, 55, 35, 255), (142, 106, 72, 255)
NAMES = [f"{c}-{i}" for c in ("rise", "flutter", "fall", "lift-a", "lift-b", "settle-a", "settle-b") for i in range(9)]


def pieces(im):
    px = im.load()
    seen, out = set(), []
    for y in range(im.height):
        for x in range(JOIN - 2):
            if px[x, y][3] and (x, y) not in seen:
                st, pc = [(x, y)], []
                seen.add((x, y))
                while st:
                    a, b = st.pop()
                    pc.append((a, b))
                    for nx in (a - 1, a, a + 1):
                        for ny in (b - 1, b, b + 1):
                            if 0 <= nx < JOIN - 2 and 0 <= ny < im.height and (nx, ny) not in seen and px[nx, ny][3]:
                                seen.add((nx, ny))
                                st.append((nx, ny))
                out.append(pc)
    return out


def mend(name):
    path = HERE / "frames" / f"{name}.png"
    im = Image.open(path).convert("RGBA")
    px = im.load()
    ps = sorted(pieces(im), key=len, reverse=True)
    if not ps:
        return 0
    main = set(ps[0])
    # the main piece also counts what touches the stack (the cloth's root): any piece reaching JOIN - 3
    fixed = 0
    for pc in ps[1:]:
        if len(pc) > 40 or any(p[0] >= JOIN - 3 for p in pc):
            continue
        cx = sum(p[0] for p in pc) / len(pc)
        cy = sum(p[1] for p in pc) / len(pc)
        far = max(pc, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
        near = min(main, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
        for p in pc:
            px[p] = (0, 0, 0, 0)
        d = ImageDraw.Draw(im)
        end = (round(cx), round(cy))
        d.line([near, end], fill=ROPE_D, width=2)
        d.line([near, end], fill=ROPE_L, width=1)
        d.line([end, far], fill=ROPE_D, width=1)
        fixed += 1
    if name == "settle-b-5":
        for y in range(im.height):
            src = px[95, y]
            if src[3] and sum(src[:3]) > 300:
                for x in range(96, 102):
                    if not px[x, y][3] or sum(px[x, y][:3]) < 260 or sum(px[x, y][:3]) > 560:
                        px[x, y] = src
                        fixed += 1
    im.save(path)
    return fixed


if __name__ == "__main__":
    for n in NAMES:
        k = mend(n)
        if k:
            print(n, k)
