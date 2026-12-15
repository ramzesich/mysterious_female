"""The fans' waiting clips cleaned: tries/wait-* -> clips/<a|b|c>/<n>.png.
a (wait-a1), b (wait-b1): specks of a colour not theirs taken out. c (wait-c2, his sigh): his legs, his hand and the mug from the approved
still in every frame, the mug swung by rule (its rows stepped along, hung from its handle): the generator broke its outline.
    python assets/source/people/fans-raw/mug.py, then python assets/source/people/fans-raw/clean.py"""
from collections import Counter
from pathlib import Path
from PIL import Image

D = Path(__file__).resolve().parent
T = D / "tries"


def hard(im):
    im = im.convert("RGBA")
    im.putalpha(im.getchannel("A").point(lambda v: 255 * (v > 127)))
    return im


def far(p, q):
    return sum((p[k] - q[k]) ** 2 for k in range(3)) ** 0.5


def specks(im, still, y1):
    """A pixel of a colour the still has nowhere within 6 px of it, and none of its neighbours either: its neighbours' commonest."""
    src, n = im.copy(), 0
    for y in range(y1):
        for x in range(1, 95):
            p = src.getpixel((x, y))
            if not p[3] or max(p[:3]) < 45:
                continue
            around = [src.getpixel((x + i, y + j)) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and 0 <= y + j]
            solid = [q for q in around if q[3]]
            if not solid or any(far(p, q) < 42 for q in solid):
                continue
            near = [still.getpixel((min(95, max(0, x + i)), min(95, max(0, y + j)))) for i in range(-6, 7) for j in range(-6, 7)]
            if any(q[3] and far(p, q) < 30 for q in near):
                continue
            im.putpixel((x, y), Counter(solid).most_common(1)[0][0])
            n += 1
    return n


def save(name, frames):
    out = D / "clips" / name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    for i, im in enumerate(frames):
        im.save(out / f"{i}.png")


for name, clip, still in (("a", "wait-a1", "a-watch"), ("b", "wait-b1", "b-peer")):
    st = hard(Image.open(T / f"{still}.png"))
    frames = [hard(Image.open(T / clip / f"{i}.png")) for i in range(12)]
    frames[0] = st
    print(name, "specks out per frame", [specks(f, st, 66) if i else 0 for i, f in enumerate(frames)])
    save(name, frames)

# The mug's pixels in the still: all past his leg, from its handle down. Swung: how far each of its nine rows is stepped along.
st = hard(Image.open(T / "c-wait.png"))
X0, Y0, ROWS = 73, 62, 9
mug = {(x, y): st.getpixel((x, y)) for y in range(Y0, Y0 + ROWS) for x in range(X0, 84) if st.getpixel((x, y))[3]}
SWING = [0, 0, 1, 2, 2, 1, 0, -1, -1, 0, 0, 0]
frames = []
for i in range(12):
    im = st.copy() if i == 0 else hard(Image.open(T / "wait-c2" / f"{i}.png"))
    im.paste(st.crop((0, 58, 96, 96)), (0, 58))
    for (x, y) in mug:
        im.putpixel((x, y), (0, 0, 0, 0))
    under = im.copy()
    for (x, y), c in mug.items():
        nx = x + round(SWING[i] * (y - Y0) / (ROWS - 1))
        if not under.getpixel((nx, y))[3]:
            im.putpixel((nx, y), c)
    frames.append(im)
save("c", frames)
