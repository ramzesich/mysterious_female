"""A clip's frames kept to their largest connected part (8-connected): the generator's loose specks round the figure
dropped. Usage: largest_part.py <clip folder in raw/>; into <clip>-clean/."""
import sys
from PIL import Image
from pathlib import Path
H = Path(__file__).resolve().parent.parent
S = H / "raw" / sys.argv[1]
O = H / "raw" / (sys.argv[1] + "-clean")
O.mkdir(exist_ok=True)
for f in sorted(S.glob("*.png")):
    im = Image.open(f).convert("RGBA")
    a = im.split()[3].load()
    W, Hh = im.size
    seen, parts = set(), []
    for y in range(Hh):
        for x in range(W):
            if a[x, y] and (x, y) not in seen:
                st, part = [(x, y)], []
                seen.add((x, y))
                while st:
                    p = st.pop(); part.append(p)
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            q = (p[0] + dx, p[1] + dy)
                            if 0 <= q[0] < W and 0 <= q[1] < Hh and q not in seen and a[q]:
                                seen.add(q); st.append(q)
                parts.append(part)
    keep = set(max(parts, key=len)) if parts else set()
    out = Image.new("RGBA", im.size)
    for p in keep:
        out.putpixel(p, im.getpixel(p))
    out.save(O / f.name)
    print(f.name, "dropped", sum(len(p) for p in parts) - len(keep), "px")
