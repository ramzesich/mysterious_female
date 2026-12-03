"""The chosen pair's eating clips cleaned (loose specks under 6 px taken out: the generator's crumbs in the woman's
frames 5 to 7) into hold/clip-<who>-clean/, and both clips as GIFs for review (4x, 6 a second as the game plays a
`bite`), with their walks beside them (8 a second).

    python clean_gifs.py        (from this folder)
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
BG = (146, 182, 214, 255)


def clean(im, least=6):
    px = im.load()
    w, h = im.size
    seen = set()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] < 20 or (x, y) in seen:
                continue
            comp, st = [], [(x, y)]
            seen.add((x, y))
            while st:
                q = st.pop()
                comp.append(q)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (q[0] + dx, q[1] + dy)
                        if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and px[n][3] >= 20:
                            seen.add(n)
                            st.append(n)
            if len(comp) < least:
                for q in comp:
                    px[q] = (0, 0, 0, 0)
    return im


def gif(frames, path, ms):
    out = []
    for f in frames:
        c = Image.new("RGBA", f.size, BG)
        c.alpha_composite(f)
        out.append(c.convert("RGB").resize((f.width * 4, f.height * 4), Image.NEAREST))
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0)


for who in ("woman-b", "man-b"):
    src, dst = HERE / "hold" / f"clip-{who}", HERE / "hold" / f"clip-{who}-clean"
    dst.mkdir(exist_ok=True)
    frames = []
    for i in range(8):                           # (8 is the pinned end, the pose again: left out)
        f = clean(Image.open(src / f"{i}.png").convert("RGBA"))
        f.save(dst / f"{i}.png")
        frames.append(f)
    gif(frames, HERE / f"bite-{who.split('-')[0]}.gif", 166)
print("ok")
