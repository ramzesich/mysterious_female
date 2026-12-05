"""The raw clips cleaned into the people's clip folders (assets/source/people/kid2/<clip>/): the water the generator drew
at the nozzle taken out (the game draws its own jet), and every loose speck (the figure is kept as its one largest
piece, 8-connected). `--level` (the gun out, level or up): nothing past the nozzle's orange tip or over it is kept.
    python cut.py <raw clip> <out clip> [frames, e.g. 0-8 or 0,1,2,4,4] [--level]"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "kid2"


def pieces(img):
    a = img.load(); w, h = img.size; seen = set(); out = []
    for y in range(h):
        for x in range(w):
            if a[x, y][3] < 128 or (x, y) in seen:
                continue
            stack = [(x, y)]; seen.add((x, y)); comp = []
            while stack:
                p = stack.pop(); comp.append(p)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (p[0] + dx, p[1] + dy)
                        if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and a[q][3] >= 128:
                            seen.add(q); stack.append(q)
            out.append(comp)
    return out


def clean(img, level):
    img = img.copy(); a = img.load(); w, h = img.size
    if level:
        orange = [x for y in range(h) for x in range(w) if a[x, y][3] >= 128 and a[x, y][0] > 200 and 90 < a[x, y][1] < 170 and a[x, y][2] < 80]
        if orange:
            # (the nozzle: the orange furthest out; level or tilted up, nothing of him is past it or over it)
            tip = max(orange)
            top = min(y for y in range(h) for x in range(tip - 4, tip + 1) if 0 <= x < w and a[x, y][3] >= 128 and a[x, y][0] > 200 and 90 < a[x, y][1] < 170 and a[x, y][2] < 80)
            for y in range(h):
                for x in range(w):
                    if x > tip + 1 or (x >= tip - 3 and y < top - 1):
                        a[x, y] = (0, 0, 0, 0)
    ps = pieces(img)
    keep = set(max(ps, key=len)) if ps else set()
    for y in range(h):
        for x in range(w):
            if (x, y) not in keep:
                a[x, y] = (0, 0, 0, 0)
            elif a[x, y][3] < 255:
                a[x, y] = a[x, y][:3] + (255,)
    return img


def frames_of(spec, n):
    if not spec:
        return list(range(n))
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = map(int, part.split("-")); out += list(range(a, b + 1))
        else:
            out.append(int(part))
    return out


if __name__ == "__main__":
    raw, name = HERE / "raw" / sys.argv[1], sys.argv[2]
    spec = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else ""
    level = "--level" in sys.argv
    src = sorted(raw.glob("*.png"), key=lambda f: int(f.stem))
    dst = OUT / name; dst.mkdir(parents=True, exist_ok=True)
    for f in dst.glob("*.png"):
        f.unlink()
    for i, k in enumerate(frames_of(spec, len(src))):
        clean(Image.open(src[k]).convert("RGBA"), level).save(dst / f"{i}.png")
    print(name, len(frames_of(spec, len(src))), "frames")
