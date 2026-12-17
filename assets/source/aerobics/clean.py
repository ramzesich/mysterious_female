"""The man's clips cleaned into `clips/` (80 x 72, his feet on row 66, seen from the side, facing right): the tug's red streaks and the headband's tails, which
no other picture of him has, taken out."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; T = H / "tries"; OUT = H / "clips"; INK = (10, 10, 12, 255)
for n, name in (("lift-1", "pull"), ("tug-1", "tug"), ("eat-1", "bite")):
    (OUT / name).mkdir(parents=True, exist_ok=True)
    for i in range(9 if name == "pull" else 8):
        im = Image.open(T / n / f"{i}.png").convert("RGBA"); px = im.load()
        if name == "tug" and 1 <= i <= 4:
            for y in range(8, 20):
                for x in range(0, 43): px[x, y] = (0, 0, 0, 0)
                if 10 <= y <= 18 and px[43, y][3]: px[42, y] = INK
            for y in range(12, 42):
                for x in range(0, 40):
                    r, g, b, a = px[x, y]
                    if a and i == 1 and (r > 130 and g < 75 and b < 75 or x < 39 and r - g > 40): px[x, y] = (0, 0, 0, 0)
        # whatever is not joined to him goes
        seen, best = set(), []
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] < 128: px[x, y] = (0, 0, 0, 0); continue
                if (x, y) in seen: continue
                st, part = [(x, y)], []; seen.add((x, y))
                while st:
                    u, v = st.pop(); part.append((u, v))
                    for p in ((u + 1, v), (u - 1, v), (u, v + 1), (u, v - 1)):
                        if 0 <= p[0] < im.width and 0 <= p[1] < im.height and p not in seen and px[p][3] >= 128: seen.add(p); st.append(p)
                if len(part) > len(best): best = part
        keep = set(best)
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and (x, y) not in keep: px[x, y] = (0, 0, 0, 0)
        im.save(OUT / name / f"{i}.png")
