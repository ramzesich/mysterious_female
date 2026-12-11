import sys
from PIL import Image
from collections import deque
R = "assets/source/people/capekid-raw/raw/spin2/"
O = sys.argv[1]
A = {(180, 187, 190), (252, 253, 253), (167, 176, 178), (199, 209, 220), (145, 158, 173), (171, 181, 202)}
sheet = Image.new("RGBA", (192 * 7, 320), (236, 226, 208, 255))
def comps(px, W, H, ok):
    seen = set(); out = []
    for y in range(H):
        for x in range(W):
            if ok(x, y) and (x, y) not in seen:
                q = deque([(x, y)]); seen.add((x, y)); c = []
                while q:
                    a, b = q.popleft(); c.append((a, b))
                    for da in (-1, 0, 1):
                        for db in (-1, 0, 1):
                            n = (a + da, b + db)
                            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and ok(*n):
                                seen.add(n); q.append(n)
                out.append(c)
    return out
for i in range(13):
    im = Image.open(R + f"{i}.png").convert("RGBA"); px = im.load(); W, H = im.size
    out = im.copy(); po = out.load()
    removed = 0
    if 2 <= i <= 8:
        for c in comps(px, W, H, lambda x, y: px[x, y][3] > 0 and px[x, y][:3] in A):
            xs = [p[0] for p in c]; ys = [p[1] for p in c]
            if len(c) >= 6 and (max(xs) - min(xs) >= 9 or max(ys) - min(ys) >= 9):
                for p in c: po[p] = (0, 0, 0, 0)
                removed += len(c)
        # then whatever no longer joins the figure
        cs = comps(po, W, H, lambda x, y: po[x, y][3] > 0)
        cs.sort(key=len, reverse=True)
        for c in cs[1:]:
            for p in c: po[p] = (0, 0, 0, 0)
    print(i, removed)
    out.save(f"{O}/{i}.png")
    if 2 <= i <= 8:
        k = i - 2
        sheet.alpha_composite(im.resize((192, 160), Image.NEAREST), (k * 192, 0))
        sheet.alpha_composite(out.resize((192, 160), Image.NEAREST), (k * 192, 160))
sheet.save(f"{O}/mid3.png")

# The arcs crossed the sneakers in 3, 6 and 7: put the original back under his legs.
sheet = Image.new("RGBA", (192 * 7, 320), (236, 226, 208, 255))
for i in (3, 6, 7):
    im = Image.open(R + f"{i}.png").convert("RGBA"); px = im.load()
    out = Image.open(f"{O}/{i}.png"); po = out.load()
    xs = [x for x in range(96) for y in range(62, 76) if px[x, y][3] > 0 and px[x, y][0] > 120 and px[x, y][0] - px[x, y][2] > 50]
    x0, x1 = min(xs) - 3, max(xs) + 3
    for y in range(70, 80):
        for x in range(x0, x1 + 1):
            if px[x, y][3] > 0: po[x, y] = px[x, y]
    print(i, "legs", x0, x1)
    out.save(f"{O}/{i}.png")
for k, i in enumerate(range(2, 9)):
    sheet.alpha_composite(Image.open(R + f"{i}.png").convert("RGBA").resize((192, 160), Image.NEAREST), (k * 192, 0))
    sheet.alpha_composite(Image.open(f"{O}/{i}.png").resize((192, 160), Image.NEAREST), (k * 192, 160))
sheet.save(f"{O}/mid4.png")
