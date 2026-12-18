"""The two guests' stools in strict profile (the user, 2026-12-18: "The bar stools have to be in profile, not at an angle"): the generated ones, drawn a little from
above (oval seat, ring and base), taken out and one flat stool set by rule in their own tones: a straight cushion, the pole, the foot ring edge on behind the shoes, a flat
base. python stools.py -> man.png, woman.png; tries/stools.png before and after."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent
K, R1, R2, R3 = (10, 8, 14), (226, 128, 84), (146, 60, 50), (92, 32, 38); G1, G2, G3, G4 = (250, 250, 252), (172, 186, 206), (118, 130, 156), (74, 76, 100)
def mend(n, cx, legs):
    """cx: the pole's left outline column; legs: for each row from 59 on, the first column of the figure's leg or shoe (right of it is hers or his)."""
    src = Image.open(H / f"tries/{n}-1.png").convert("RGBA"); o = src.copy(); px = o.load()
    for y in range(59, 88):
        for x in range(0, 88):
            if x < legs(y) : px[x, y] = (0, 0, 0, 0)
    s = Image.new("RGBA", o.size); d = s.load()
    def row(y, a, b, c):
        for x in range(a, b + 1): d[x, y] = (*c, 255)
    a, b = cx - 7, cx + 10                      # the cushion, its width even about the pole
    row(59, a + 1, b - 1, K); row(60, a, b, K); row(60, a + 1, b - 1, R2); row(61, a, b, K); row(61, a + 1, b - 1, R2); row(62, a, b, K); row(62, a + 1, b - 1, R3); row(63, a + 1, b - 1, K)
    row(60, a + 3, a + 8, R1)
    for y in range(64, 81):
        row(y, cx, cx + 3, K); d[cx + 1, y] = (*G3, 255); d[cx + 2, y] = (*(G2 if y == 64 else G1), 255)
    r0, r1 = cx - 7, cx + 10                    # the foot ring, edge on
    row(71, r0 + 1, r1 - 1, K); row(72, r0, r1, K); row(72, r0 + 1, r1 - 1, G2); row(73, r0 + 1, r1 - 1, K)
    for x in (r0 + 2, r0 + 3, cx + 2): d[x, 72] = (*G1, 255)
    row(79, cx - 2, cx + 5, K); row(79, cx - 1, cx + 4, G3); d[cx + 2, 79] = (*G1, 255)      # the base
    row(80, cx - 8, cx + 11, K); row(80, cx - 1, cx + 4, G3); d[cx + 2, 80] = (*G1, 255)
    row(81, cx - 9, cx + 12, K); row(81, cx - 8, cx + 11, G2); row(81, cx - 5, cx - 1, G1)
    row(82, cx - 9, cx + 12, K); row(82, cx - 8, cx + 11, G3)
    row(83, cx - 8, cx + 11, K)
    s.alpha_composite(o)
    if n == "woman": d[45, 31] = d[33, 58] = (*K, 255)     # (a blue speck at her nose's tip, a red one of the old cushion)
    return src, s
if __name__ == "__main__":
    man = {59: 44, 60: 44, 61: 44, 62: 47, 63: 46, 64: 46, 65: 46, 66: 45, 67: 45, 68: 44, 69: 43, 70: 43, 71: 43, 72: 43, 73: 43, 74: 45, 75: 46, 76: 47}
    woman = {59: 46, 60: 47, 61: 46, 62: 45, 63: 45, 64: 45, 65: 45, 66: 45, 67: 44, 68: 44, 69: 43, 70: 44, 71: 43, 72: 43, 73: 44, 74: 45, 75: 46, 76: 47}
    out = []
    for n, cx, t in (("man", 37, man), ("woman", 38, woman)):
        a, m = mend(n, cx, lambda y, t=t: t.get(y, 99)); out += [(n + ", before", a), (n + ", in profile", m)]; m.save(H / f"{n}.png")
    S = 9; o = Image.new("RGB", (4 * 38 * S, 70 * S), (225, 212, 190)); g = ImageDraw.Draw(o)
    for i, (t, m) in enumerate(out):
        c = m.crop((24, 18, 62, 88)).resize((38 * S, 70 * S), 0); o.paste(c, (i * 38 * S, 0), c); g.text((i * 38 * S + 6, 4), t, fill=(150, 0, 0), font=ImageFont.load_default(20))
    o.save(H / "tries/stools.png")
