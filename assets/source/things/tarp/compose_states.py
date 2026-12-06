"""The tarp's states on one stack (2026-12-06): CJ (try2.png) is the stack in every state; each redrawn state
(tell1, gust1, gust2: edits of CJ's roughs, which moved the whole picture 1 px right and 1 up) gives only its corner,
moved back by (-1, +1), in the columns forward of the stack's front (x < JOIN). The hanging state is CJ itself.
Then each is cut out of the grey as cut.py does. Into state-<name>.png (256 x 80, the floor the bottom row) and
states-join-8x.png (the joins enlarged).

    python assets/source/things/tarp/compose_states.py"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
JOIN = 103
SHIFT = (-1, 1)


def cutout(im):
    im = im.convert("RGBA")
    px = im.load()
    bg = (199, 202, 208)
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if all(abs(c - k) <= 10 for c, k in zip((r, g, b), bg)):
                px[x, y] = (0, 0, 0, 0)
    return im


def main():
    base = Image.open(HERE / "try2.png").convert("RGB")
    out = {"hang": base.copy()}
    for name in ("tell1", "gust1", "gust2"):
        ed = Image.open(HERE / f"{name}.png").convert("RGB")
        moved = Image.new("RGB", ed.size, (199, 202, 208))
        moved.paste(ed, SHIFT)
        st = base.copy()
        bp = st.load()
        for y in range(st.height):
            for x in range(JOIN):
                bp[x, y] = moved.getpixel((x, y))
        out[name] = st
    for name, im in out.items():
        c = cutout(im)
        c.save(HERE / f"state-{name}.png")
    Z = 8
    sheet = Image.new("RGB", (80 * Z * 2 + 10, 50 * Z * 2 + 10), (255, 255, 255))
    for k, name in enumerate(out):
        crop = out[name].crop((60, 26, 140, 76))
        sheet.paste(crop.resize((80 * Z, 50 * Z), Image.NEAREST), ((k % 2) * (80 * Z + 10), (k // 2) * (50 * Z + 10)))
    sheet.save(HERE / "states-join-8x.png")


if __name__ == "__main__":
    main()
