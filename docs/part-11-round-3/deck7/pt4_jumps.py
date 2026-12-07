"""The fitter's jump, three ways, one under the other: as it was; GW, the same clip with its high knees left out; GX, a
second clip, his legs hanging. Into pt4-jumps.gif and pt4-jumps.png.   python docs/part-11-round-3/deck7/pt4_jumps.py"""
from pathlib import Path

from PIL import Image

import pt4_preview as P

P.POP = 2.6
RAW = P.ROOT / "assets/source/people/fitter-raw/clips"
OLD = P.LIFT
HERE = Path(__file__).resolve().parent


def pics(n):
    return [Image.open(RAW / n / f"{i}.png").convert("RGBA") for i in range(17)]


JA, JB = pics("jump-a"), pics("jump-b")
X0, X1, T1 = P.X(87.4) - 30, P.X(87.4), 1.3
AIR, PEAK = 0.46, 17          # (his head's rise)


def at(t, way):
    """(picture, px up, px along) of his jump at t; his boots down at T1."""
    if way == "old":
        k = max(0, min(16, int((t - T1) * 12 + 12 + 1e-6)))
        return JA[k], OLD[k], max(0, min(1, ((t - T1) * 12 + 7) / 7))
    src = JA if way == "GW" else JB
    q = (t - (T1 - AIR)) / AIR
    if q < 0:
        k = max(0, min(4, int((t - (T1 - AIR)) * 12 + 5)))
        return src[k], 0, 0
    if q >= 1:
        return src[min(16, 12 + int((t - T1) * 12))], 0, 1
    if way == "GW":
        pic = JA[5] if q < 0.22 else JA[6] if q < 0.74 else JA[11]
        b = pic.getbbox()
        up = max(0, PEAK * 4 * q * (1 - q) + 62 - (b[3] - b[1]))
    else:
        pic = JB[5 + min(6, int(q * 7))]
        up = 18 * 4 * q * (1 - q)
    return pic, up, q


def scene(t, way):
    f = P.blank()
    P.Bulge([(X1, -1, T1), (P.X(91.0), P.when(X1, T1, P.X(91.0)), 99)]).draw(f, t)
    if t < T1 + 0.4:
        im, up, q = at(t, way)
        f.paste(im, (round(X0 + (X1 - X0) * q) - 48, P.FLOOR + 1 - im.getbbox()[3] - round(up)), im)
    else:
        P.fitter(f, X1, 1, u=t - T1 - 0.4)
    return P.over(f).crop((62, 10, 342, 144))


def main():
    frames = []
    for i in range(int(3.4 * 20)):
        o = Image.new("RGB", (280 * 2, 134 * 2 * 2 + 8), (255, 255, 255))
        for j, way in enumerate(("GW", "GX")):
            o.paste(scene(i / 20, way).resize((560, 268), 0), (0, j * 276))
        frames.append(o)
    pal = frames[20].quantize(220)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt4-jumps.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    ts = (T1 - 0.6, T1 - 0.4, T1 - 0.3, T1 - 0.18, T1 - 0.06, T1 + 0.05)
    sh = Image.new("RGB", (6 * 110, 3 * 136), (255, 255, 255))
    for j, way in enumerate(("old", "GW", "GX")):
        for i, t in enumerate(ts):
            sh.paste(scene(t - (0.12 if way == "old" and i < 4 else 0), way).crop((0, 0, 108, 134)), (i * 110, j * 136))
    sh.resize((sh.width * 2, sh.height * 2), 0).save(HERE / "pt4-jumps.png")


if __name__ == "__main__":
    main()
