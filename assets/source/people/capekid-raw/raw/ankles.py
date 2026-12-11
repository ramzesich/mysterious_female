import sys
from PIL import Image
O = sys.argv[1]
A = {(180, 187, 190), (252, 253, 253), (167, 176, 178), (199, 209, 220), (145, 158, 173), (171, 181, 202)}
for i in (3, 6, 7):
    im = Image.open(f"{O}/{i}.png"); px = im.load()
    fixed = 0
    for y in range(66, 76):
        row = [x for x in range(96) if px[x, y][3] > 0 and px[x, y][:3] in A]
        # a band: a run of 5 or more arc-coloured pixels in the row
        runs, cur = [], []
        for x in row:
            if cur and x != cur[-1] + 1: runs.append(cur); cur = []
            cur.append(x)
        if cur: runs.append(cur)
        for r in runs:
            if len(r) < 5: continue
            for x in r:
                up = px[x, y - 1]
                if up[3] > 0 and up[:3] not in A and up[0] > 90:   # leg or its outline above: carry it down
                    px[x, y] = up
                elif up[3] > 0 and up[:3] not in A and sum(up[:3]) < 90:
                    px[x, y] = up
                else:
                    px[x, y] = (0, 0, 0, 0)
                fixed += 1
    print(i, fixed)
    im.save(f"{O}/{i}.png")
a = Image.open(f"{O}/3.png").crop((26, 58, 70, 80)); b = Image.open(f"{O}/6.png").crop((30, 58, 74, 80)); c = Image.open(f"{O}/7.png").crop((30, 58, 74, 80))
s = Image.new("RGBA", (140, 22), (236, 226, 208, 255))
for k, t in enumerate((a, b, c)): s.alpha_composite(t, (k * 48, 0))
s.resize((s.width * 6, s.height * 6), Image.NEAREST).save(f"{O}/feet2.png")
