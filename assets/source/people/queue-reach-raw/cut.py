"""The passengers' reaches off the green: into ../queue_<k>/reach/<i>.png (88 px, feet on row 83), the generator's specks left out. `fetch` first: the frames of
the jobs (README) into gen/<k>/.    python cut.py <folder for a sheet to look at> [fetch]"""
import io
import sys
import urllib.request
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
JOBS = {"a": "23cc1cb3-0d38-460b-89ed-69dd949b165e", "b": "29a945df-fb4c-4206-9338-d713ac0b1c93", "c": "84ba93ba-a7ff-4ee6-b71f-2bc10e922ef4",
        "d": "f2e92bea-eabc-43d7-a5a6-aaf7d6c852fe", "e": "7c3daf27-17b3-4273-b2c2-87a06cb528d4", "f": "9bf0d680-5824-4fa0-8621-55008dba892b"}
N = 8


def green(p):
    return p[1] > 90 and p[1] - p[0] > 45 and p[1] - p[2] > 45


def cut(im):
    im = im.convert("RGBA")
    px = im.load()
    for y in range(88):
        for x in range(88):
            if green(px[x, y]) or y > 83:
                px[x, y] = (0, 0, 0, 0)
    seen, ps = set(), []
    for y in range(88):
        for x in range(88):
            if (x, y) in seen or not px[x, y][3]:
                continue
            st, part = [(x, y)], []
            seen.add((x, y))
            while st:
                a, b = st.pop()
                part.append((a, b))
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        q = (a + i, b + j)
                        if 0 <= q[0] < 88 and 0 <= q[1] < 88 and q not in seen and px[q][3]:
                            seen.add(q)
                            st.append(q)
            ps.append(part)
    for part in sorted(ps, key=len)[:-1]:
        for q in part:
            px[q] = (0, 0, 0, 0)
    return im


if __name__ == "__main__":
    s = Image.new("RGB", (N * 60, 6 * 66), (238, 240, 238))
    for r, (k, job) in enumerate(JOBS.items()):
        g = HERE / "gen" / k
        g.mkdir(parents=True, exist_ok=True)
        d = HERE.parent / f"queue_{k}" / "reach"
        d.mkdir(exist_ok=True)
        for i in range(N):
            if "fetch" in sys.argv:
                q = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
                Image.open(io.BytesIO(urllib.request.urlopen(q).read())).convert("RGB").save(g / f"{i}.png")
            im = cut(Image.open(g / f"{i}.png"))
            im.save(d / f"{i}.png")
            c = im.crop((14, 20, 74, 86))
            s.paste(c, (i * 60, r * 66), c)
    s.resize((s.width * 3, s.height * 3), 0).save(Path(sys.argv[1]) / "reach.png")
