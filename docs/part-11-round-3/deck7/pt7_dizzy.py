"""Every built gag that ends with her dizzy on the floor, side by side, at the game's pace, from its own sheets (the user, 2026-12-07:
"show me existing gags where we end up dizzy on the floor"). Into pt7-dizzy.gif and pt7-dizzy.png.

    python docs/part-11-round-3/deck7/pt7_dizzy.py"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SPR = HERE.parents[2] / "assets/sprites"
CW, CH, FL, MX, FPS, SECS = 160, 92, 80, 80, 20, 4.2
WALL, FLOOR = (233, 223, 204), (120, 84, 66)
S = {}
for f, c in (("her", 84), ("her-mishaps", 112), ("gags", 128), ("drill", 96)):
    d = json.loads((SPR / f"{f}.json").read_text(encoding="utf8"))
    im = Image.open(SPR / f"{f}.png").convert("RGBA")
    an = dict(d.get("anims") or {})
    if f == "drill":
        an = {"drop": d["drop"], "crawl": d["crawl"]}
    S[f] = (im, c, im.width // c, an)
FOOT = {"her": (42, 84), "her-mishaps": (56, 112), "gags": (64, 121), "drill": (54, 77)}


def draw(f, sheet, clip, k, x, dy=0, at=None):
    im, c, n, an = S[sheet]
    i = an[clip][k]
    cx, cy = at or FOOT[sheet]
    f.alpha_composite(im.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c)), (round(x - cx), FL - cy + dy)) if round(x - cx) >= 0 else \
        f.alpha_composite(im.crop((i % n * c - round(x - cx), i // n * c, i % n * c + c, i // n * c + c)), (0, FL - cy + dy))


def stand(f, x):
    draw(f, "her", "stand", 0, x, 1)


def run(f, x, t):
    draw(f, "her", "run", int(t * 14) % 8, x, 1)


H = 0.6                                 # every hit at this moment


def slip(f, t):
    u = t - H
    if u < 0:
        return run(f, MX + 140 * u, t)
    if u < 0.3:
        return draw(f, "her", "slip", int(u * 11) % 4, MX + 21 * (1 - (1 - u / 0.3) ** 2), 1)
    u -= 0.3
    k = 1 + int(u * 10)
    draw(f, "her", "slipfall", k, MX + 21, 2 if k >= 3 else 1) if k < 4 else draw(f, "her", "dazed-sit", 1 + int((u - 0.3) * 6) % 5, MX + 21, 2)


def spin(f, t):
    u = t - H
    if u < 0:
        return run(f, MX + 140 * u, t)
    k = 1 + int(u * 14)
    n = len(S["gags"][3]["jog-spin1"])
    draw(f, "gags", "jog-spin1", k, MX + 8, 1, (72, 121)) if k < n else draw(f, "her", "dazed-sit", 1 + int(u * 6) % 5, MX, 2)


def suitcase(f, t):
    u = t
    x = 40 + 45 * min(u, 1.0)
    if u < 1.0:
        return draw(f, "her-mishaps", "suitcase-ride", int(u * 8.8) % 8, x, 0)
    k = int((u - 1) * 11)
    draw(f, "her-mishaps", "suitcase-tip", k, x, 1 if k >= 5 else 0) if k < 9 else draw(f, "her-mishaps", "suitcase-dazed", int(u * 11) % 8, x, 1)


def shock(f, t):
    u = t - H
    if u < 0:
        return run(f, MX + 140 * u, t)
    k = int(u * 12)
    draw(f, "her-mishaps", "shock", k, MX, 3 if k >= 14 else 1) if k < 16 else draw(f, "her-mishaps", "shock-dazed", int(u * 8) % 8, MX, 3)


def stairs(f, t):
    d = ImageDraw.Draw(f)
    for i in range(8):
        d.rectangle((60 - 9 * i - 9, FL - 8 * i - 8, 60 - 9 * i - 1 + 9 * i, FL), fill=(176, 170, 160), outline=(120, 116, 110))
    u = t - 0.2
    A = []
    for i in range(6, 0, -1):
        A += [(b, 51 - 9 * (i if b == 3 else i - 1), FL - 8 * (i if b == 3 else i - 1)) for b in (3, 5, 7)]
    k = int(max(0, u) / 0.06)
    if k < len(A):
        b, x, y = A[k]
        im, c, n, an = S["gags"]
        i = an["stairs-bump"][b]
        g = im.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c))
        o = Image.new("RGBA", f.size)
        x, y = x - 48, y - 64
        o.paste(g.crop((max(0, -x), max(0, -y), c, c)), (max(0, x), max(0, y)))
        return f.alpha_composite(o)
    v = u - len(A) * 0.06
    k = int(v / 0.06)
    draw(f, "gags", "stairs-foot", k, 60, 0, (50, 100)) if k < 7 else draw(f, "gags", "stairs-dazed", int((v - 0.42) / 0.11) % 8, 60, 0, (50, 100))


def trip(f, t):
    u = t - H
    if u < 0:
        return run(f, 60 + 140 * u, t)
    k = int(u * 10)
    x = 60 + 25 * min(1, u / 0.3)
    draw(f, "her", "tripfall", k, x, 2 if k >= 3 else 1) if k < 4 else draw(f, "her", "dazed-lie", 1 + int(u * 6) % 5, x, 2)


def shoved(f, t):
    u = t - H
    if u < 0:
        return stand(f, 45)
    k = 1 + int(u * 14)
    draw(f, "gags", "jog-shoved", k, 45, 0, (36, 121)) if k < 17 else draw(f, "her", "dazed-lie", 1 + int(u * 6) % 5, 95, 2)


def ball(w, col):
    def go(f, t):
        u = t - H
        if u < 0:
            return stand(f, MX)
        k = 1 + int(u * 14)
        draw(f, "gags", f"ball-{w}-stand", k, MX, 0, (col, 121)) if k < 9 else draw(f, "gags", f"ball-{w}-lie", int(u * 6) % 5, MX, 0, (col, 121))
    return go


def boat(f, t):
    u = t - H
    if u < 0:
        return run(f, 60 + 140 * u, t)
    k = 2 + int(u * 20)
    draw(f, "drill", "drop", k, 60) if k < 9 else draw(f, "drill", "crawl", int((u - 0.35) * 10) % 8, 60 + 45 * min(u - 0.35, 1.4))


def plain(f, t):
    u = t - H
    if u < 0:
        return stand(f, MX + 10)
    k = int(u * 10)
    x = MX + 10 - 40 * min(1, u / 0.6)
    draw(f, "her-mishaps", "blast", k, x, 3 if k >= 11 else 1) if k < 15 else draw(f, "her", "dazed-sit-plain", 1 + int(u * 6) % 5, x, 3)


def bowled(f, t):
    u = t - H
    if u < 0:
        return stand(f, MX + 10)
    k = 1 + int(u * 14)
    draw(f, "gags", "jog-bowled", min(k, 12), MX + 10 - 20 + 0, 5 if k > 4 else 1, (64, 121))


ALL = [("HR", "The slip", "chips, popcorn, cans", slip), ("HS", "The spin", "jogger, stage lamp", spin), ("HT", "Off the suitcase", "decks 4 and 5", suitcase),
       ("HU", "The shock", "the electrician", shock), ("HV", "Down the stairway", "the funnel's gull", stairs), ("HW", "The trip", "dog's lead, cable", trip),
       ("HX", "The shove", "jogger from behind", shoved), ("HY", "Stiff, on her back", "basketball", ball("back", 92)), ("HZ", "Stiff, on her face", "basketball", ball("front", 36)),
       ("IA", "On all fours", "the lifeboat drill", boat), ("IB", "Dazed, no butterflies", "guitar solo, drone, cards", plain)]
COLS = 3
B, T = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15), ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)


def main():
    K = 2
    rows = (len(ALL) + COLS - 1) // COLS
    cw, ch = CW * K + 8, CH * K + 30
    frames = []
    for i in range(int(SECS * FPS)):
        o = Image.new("RGB", (cw * COLS, ch * rows), "white")
        d = ImageDraw.Draw(o)
        for j, (let, name, where, fn) in enumerate(ALL):
            f = Image.new("RGBA", (CW, CH), WALL + (255,))
            ImageDraw.Draw(f).rectangle((0, FL, CW, CH), fill=FLOOR)
            fn(f, i / FPS)
            x, y = j % COLS * cw, j // COLS * ch
            d.text((x + 2, y + 5), f"{let}  {name}", fill="black", font=B)
            d.text((x + 2 + d.textlength(f"{let}  {name}", font=B) + 8, y + 7), where, fill=(110, 110, 110), font=T)
            o.paste(f.convert("RGB").resize((CW * K, CH * K), 0), (x, y + 28))
        frames.append(o)
    pal = frames[50].quantize(128)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(HERE / "pt7-dizzy.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
    frames[70].save(HERE / "pt7-dizzy.png")
    print(len(frames), o.size)


if __name__ == "__main__":
    main()
