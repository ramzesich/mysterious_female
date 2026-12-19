"""The casino's back made again (deck 7, 150 to 172 m, 1056 x 128; the user, 2026-12-19: "Let's also remake the walls/background here"), after the Norwegian Sun's own casino: two flat roughs in place, what stands
in it before them. 7U the Sun Club as it was (red lacquer, stained glass in the ceiling, marble pillars with gold tops), 7V as it is today (navy, blue glass). walls.py <folder with whole-empty.png, 147 to 175 m>."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; W, T = 1056, 128
R = lambda d, a, y0, b, y1, c: d.rectangle((a, y0, b, y1), fill=c)
L = {"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110", "C": "01111 10000 10000 10000 10000 10000 01111", "E": "11111 10000 10000 11110 10000 10000 11111",
     "H": "10001 10001 10001 11111 10001 10001 10001", "I": "111 010 010 010 010 010 111", "J": "00111 00010 00010 00010 00010 10010 01100", "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
     "N": "10001 11001 10101 10011 10001 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110", "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
     "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110", " ": "000 000 000 000 000 000 000"}
def width(t): return sum(len(L[c].split()[0]) + 1 for c in t) - 1
def word(d, m, y, t, c):
    x = m - width(t) // 2
    for ch in t:
        g = L[ch].split(); [d.point((x + i, y + j), fill=c) for j, r in enumerate(g) for i, v in enumerate(r) if v == "1"]; x += len(g[0]) + 1
LOOKS = {"7U": dict(wall="#a5293a", wall_l="#c03c4a", wall_d="#7d1d30", trim="#e2b04a", trim_d="#a8752c", low="#8f2436", glass=("#f39a2e", "#2fa36c", "#f7d25c", "#d9542f"), frame="#7a3a22", sign="#f9e6a2", back="#5b1830"),
         "7V": dict(wall="#28407a", wall_l="#3b58a0", wall_d="#1b2c58", trim="#dcb65c", trim_d="#9b7a38", low="#22366a", glass=("#3aa4ee", "#2f6fe0", "#7fd4ff", "#4b58dc"), frame="#4a3560", sign="#d8f2ff", back="#16203f")}
MARBLE, MARBLE_L, MARBLE_D = "#e6cdb0", "#f6e8d2", "#c3a180"
PILLARS = (8, 252, 486, 704, 910, 1044)
def ceiling(d, C):
    """The lit glass panels of its ceiling, as a band along the wall's top, in their frames; small lights between."""
    R(d, 0, 0, W, 15, C["frame"]); R(d, 0, 15, W, 16, C["trim"]); R(d, 0, 17, W, 17, C["trim_d"])
    for k, x in enumerate(range(4, W - 30, 36)):
        R(d, x, 2, x + 29, 12, C["trim_d"]); R(d, x + 1, 3, x + 28, 11, C["glass"][k % 2]); R(d, x + 4, 5, x + 25, 9, C["glass"][2]); d.ellipse((x + 10, 3, x + 19, 11), fill=C["glass"][(k + 1) % 2], outline=C["glass"][3]); R(d, x + 14, 6, x + 15, 8, C["glass"][2])
        R(d, x + 32, 7, x + 33, 8, "#fff4cf")
def pillar(d, x, C):
    R(d, x - 7, 24, x + 7, 120, MARBLE); R(d, x - 7, 24, x - 5, 120, MARBLE_L); R(d, x + 5, 24, x + 7, 120, MARBLE_D)
    for k in range(5): y = 36 + k * 18; d.line((x - 4, y + 5, x + 3, y), fill=MARBLE_D)
    R(d, x - 9, 18, x + 9, 21, MARBLE_L); R(d, x - 8, 22, x + 8, 30, C["trim"]); [R(d, x + i, 23, x + i, 29, C["trim_d"]) for i in range(-6, 8, 3)]; R(d, x - 9, 120, x + 9, 127, MARBLE_D); R(d, x - 9, 120, x + 9, 121, C["trim"])
def bay(d, a, b, C):
    """Between two pillars: tall lacquered panels in gilded mouldings over a low wall of the same."""
    n = max(1, round((b - a) / 46)); w = (b - a) / n
    for k in range(n):
        x0, x1 = round(a + k * w) + 4, round(a + (k + 1) * w) - 4
        R(d, x0, 24, x1, 82, C["wall_l"]); d.rectangle((x0, 24, x1, 82), outline=C["trim"]); d.rectangle((x0 + 2, 26, x1 - 2, 80), outline=C["wall_d"]); R(d, x0 + 3, 27, x1 - 3, 79, C["wall"])
        d.rectangle((x0, 95, x1, 119), outline=C["trim_d"]); R(d, x0 + 1, 96, x1 - 1, 118, C["low"])
def lit(d, m, t, C):
    """A lit sign hung from the ceiling on two brass rods, as over its tables."""
    w = width(t) // 2 + 6; R(d, m - w + 4, 18, m - w + 5, 24, C["trim"]); R(d, m + w - 5, 18, m + w - 4, 24, C["trim"]); R(d, m - w, 25, m + w, 41, C["trim"]); R(d, m - w + 1, 26, m + w - 1, 40, C["back"]); word(d, m, 30, t, C["sign"])
def picture(d, m, w, h, kind, C):
    y = 34; R(d, m - w - 2, y - 2, m + w + 2, y + h + 2, C["trim"]); d.rectangle((m - w - 2, y - 2, m + w + 2, y + h + 2), outline=C["trim_d"]); R(d, m - w, y, m + w, y + h, "#f3e7cf")
    if kind == "ace": R(d, m - 6, y + 5, m + 6, y + h - 5, "#ffffff"); d.polygon([(m, y + 10), (m + 4, y + 16), (m, y + 22), (m - 4, y + 16)], fill="#c92f3d"); d.point((m - 4, y + 7), fill="#c92f3d"); d.point((m + 4, y + h - 7), fill="#c92f3d")
    if kind == "dice": R(d, m - w, y, m + w, y + h, "#2c7a56"); R(d, m - 11, y + 12, m - 1, y + 22, "#f6f2ea"); R(d, m + 3, y + 8, m + 13, y + 18, "#d84450"); [d.point(p, fill="#2b2430") for p in ((m - 9, y + 14), (m - 6, y + 17), (m - 3, y + 20))]; [d.point(p, fill="#ffffff") for p in ((m + 5, y + 10), (m + 11, y + 16), (m + 11, y + 10), (m + 5, y + 16))]
    if kind == "sun": R(d, m - w, y, m + w, y + h, "#e98a3c"); d.ellipse((m - 8, y + 6, m + 8, y + 22), fill="#f9d35a"); R(d, m - w, y + 18, m + w, y + h, "#2c5f9a"); [R(d, m - 8 + i, y + 20 + i, m + 8 - i, y + 20 + i, "#f9d35a") for i in range(0, 7, 2)]
def sconce(d, x, C): R(d, x - 1, 52, x + 1, 62, C["trim"]); d.polygon([(x - 5, 42), (x + 5, 42), (x + 3, 51), (x - 3, 51)], fill="#fff2c4"); R(d, x - 5, 42, x + 5, 43, "#ffffff")
def cashier(d, a, b, C):
    m = (a + b) // 2; R(d, a, 44, b, 127, C["trim_d"]); R(d, a + 2, 46, b - 2, 92, "#fbe3a4"); [R(d, x, 46, x, 92, C["trim"]) for x in range(a + 2, b - 1, 5)]; R(d, a + 2, 60, b - 2, 60, C["trim"]); R(d, m - 8, 80, m + 8, 92, "#5a3a24")
    R(d, a - 3, 93, b + 3, 96, MARBLE_L); R(d, a, 97, b, 127, C["low"]); d.rectangle((a + 4, 101, b - 4, 121), outline=C["trim"]); R(d, m - 23, 30, m + 23, 42, C["trim"]); R(d, m - 22, 31, m + 22, 41, C["back"]); word(d, m, 33, "CASHIER", C["sign"])
def room(look):
    C = LOOKS[look]; im = Image.new("RGB", (W, T), C["wall"]); d = ImageDraw.Draw(im); R(d, 0, 84, W, 127, C["wall_d"]); R(d, 0, 84, W, 89, MARBLE); R(d, 0, 84, W, 85, MARBLE_L); R(d, 0, 89, W, 89, C["trim"]); R(d, 0, 122, W, 127, MARBLE_D); R(d, 0, 121, W, 121, C["trim"])
    for a, b in zip(PILLARS, PILLARS[1:]): bay(d, a + 9, b - 9, C)
    ceiling(d, C); [pillar(d, x, C) for x in PILLARS]
    # over the first machines its own name, beside the MONEY JACKPOT sign; over the tables their games; pictures and lamps between
    R(d, 22, 26, 98, 50, C["trim"]); R(d, 23, 27, 97, 49, C["back"]); word(d, 60, 30, "SUN CLUB", C["sign"]); word(d, 60, 40, "CASINO", C["sign"])
    picture(d, 216, 15, 30, "sun", C); lit(d, 395, "ROULETTE", C); picture(d, 296, 15, 30, "ace", C); picture(d, 462, 0 + 13, 30, "dice", C); sconce(d, 333, C)
    lit(d, 595, "BLACKJACK", C); picture(d, 524, 15, 30, "dice", C); picture(d, 668, 15, 30, "ace", C)
    for x, k in ((752, "sun"), (808, "ace"), (864, "dice")): picture(d, x, 15, 28, k, C)
    cashier(d, 922, 966, C); return im
# --- 7W: 7U made calm (the user: "Make it less loaded with detail in the background. Also, check carefully the tiling and how the items are placed on the walls") ---
# Each bay's middle is the middle of what stands in it: the first machines (149), the roulette (395), the card table (595), the aft machines (806), the cash machine (990); one plain frame a bay, as far from
# both pillars; what hangs there centred in it; the ceiling's glass a whole number of panes a bay, so that a pillar is always under a bar.
PIL = (26, 272, 518, 672, 940, 1040); PANES = (3, 3, 2, 3, 1); GAP, TOP_, FOOT_ = 18, 28, 64      # (the frame's distance from a pillar's middle; its rows: over the machines' and the people's heads, the MONEY JACKPOT sign's middle, 46, its own)
def calm():
    C = LOOKS["7U"]; im = Image.new("RGB", (W, T), C["wall"]); d = ImageDraw.Draw(im)
    R(d, 0, 84, W, 127, C["low"]); R(d, 0, 83, W, 86, MARBLE); R(d, 0, 83, W, 83, MARBLE_L); R(d, 0, 87, W, 87, C["wall_d"]); R(d, 0, 122, W, 127, MARBLE_D); R(d, 0, 122, W, 122, MARBLE)
    R(d, 0, 0, W, 14, C["frame"]); R(d, 0, 15, W, 16, C["trim"]); R(d, 0, 17, W, 17, C["trim_d"])
    for (a, b), n in zip(zip(PIL, PIL[1:]), PANES):
        d.rectangle((a + GAP, TOP_, b - GAP, FOOT_), outline=C["trim"]); w = (b - a) / n
        for k in range(n):
            x0, x1 = round(a + k * w) + 4, round(a + (k + 1) * w) - 4
            R(d, x0, 3, x1, 11, "#f2a93c"); R(d, x0 + 8, 4, x1 - 8, 10, "#f8cf6a"); R(d, x0, 3, x0 + 5, 11, "#4aa877"); R(d, x1 - 5, 3, x1, 11, "#4aa877")
    for x in PIL:
        R(d, x - 7, 18, x + 7, 127, MARBLE); R(d, x - 7, 18, x - 6, 127, MARBLE_L); R(d, x + 6, 18, x + 7, 127, MARBLE_D); R(d, x - 9, 18, x + 9, 20, MARBLE_L); R(d, x - 8, 21, x + 8, 26, C["trim"]); R(d, x - 8, 26, x + 8, 26, C["trim_d"]); R(d, x - 9, 121, x + 9, 127, MARBLE_D); R(d, x - 9, 121, x + 9, 121, MARBLE_L)
    return im
def plate(d, m, lines):
    C = LOOKS["7U"]; w = max(width(t) for t in lines) // 2 + 6; h = 4 + 5 * len(lines); R(d, m - w, 46 - h, m + w, 46 + h, C["trim"]); R(d, m - w + 1, 47 - h, m + w - 1, 45 + h, C["back"])
    for k, t in enumerate(lines): word(d, m, 46 - 5 * len(lines) + 2 + 10 * k, t, C["sign"])
def framed(d, m, kind):
    w, y, h = 22, 34, 24; R(d, m - w - 2, y - 2, m + w + 2, y + h + 2, LOOKS["7U"]["trim"])
    if kind == "sun": R(d, m - w, y, m + w, y + h, "#e98a3c"); d.ellipse((m - 7, y + 4, m + 7, y + 18), fill="#f9d35a"); R(d, m - w, y + 14, m + w, y + h, "#2c5f9a"); [R(d, m - 6 + i, y + 16 + i, m + 6 - i, y + 16 + i, "#f9d35a") for i in (0, 3)]
    else:
        R(d, m - w, y, m + w, y + h, "#f3e7cf")
        for x, c in ((m - 12, "#2b2430"), (m, "#c92f3d"), (m + 12, "#2b2430")): R(d, x - 4, y + 5, x + 4, y + 19, "#ffffff"); d.rectangle((x - 5, y + 4, x + 5, y + 20), outline="#c3a180"); d.polygon([(x, y + 8), (x + 3, y + 12), (x, y + 16), (x - 3, y + 12)], fill=c)
def hang(im):
    """What hangs in the bays: over each pair of the first machines one thing (the MONEY JACKPOT sign, the game's, over the middle one); each table's game; a picture over the aft machines."""
    d = ImageDraw.Draw(im); plate(d, 91, ("SUN CLUB", "CASINO")); framed(d, 207, "cards"); plate(d, 395, ("ROULETTE",)); plate(d, 595, ("BLACKJACK",)); framed(d, 806, "sun"); return im
def sample():
    """What is sent to be painted: the second bay, its two pictures and a bare plate in it; the wall is built from it."""
    im = calm(); d = ImageDraw.Draw(im); framed(d, 325, "cards"); framed(d, 465, "sun"); C = LOOKS["7U"]; R(d, 367, 37, 423, 55, C["trim"]); R(d, 368, 38, 422, 54, C["back"]); return im.crop((262, 0, 518, 128))
def front(T_):
    """What stands in the casino but its tables, off the bare wall: where the game's picture differs from the wall's own column there."""
    a = np.array(Image.open(T_ / "whole-empty.png").convert("RGB")).astype(int)[22:150, 144:144 + W]; m = np.zeros((T, W), bool)
    for y in range(T):
        for k in range(48):
            c = a[y, k::48]; v, n = np.unique(c, axis=0, return_counts=True); m[y, k::48] = np.abs(c - v[n.argmax()]).sum(-1) > 8
    m[:14] = False; m[:40, :90] = False; m[:, :3] = False; m[:, -4:] = False; return Image.fromarray(np.dstack((a, m * 255)).astype(np.uint8), "RGBA")
if __name__ == "__main__":
    sample().save(H / "send-wall.png")
    from place import scene                                     # (the tables and the people, 7T)
    from build_atrium import washed
    from build_casino import room as built
    T_ = Path(sys.argv[1]); whole = Image.open(T_ / "whole.png").convert("RGB"); base = Image.open(T_ / "whole-empty.png").convert("RGB"); F = ImageFont.truetype("arialbd.ttf", 20); out = [("7P  now", whole)]
    for t, n in (("7W  painted: calmer, everything centred", "7W"),):
        b = base.copy(); b.paste(washed((room(n) if n != "7W" else built()).convert("RGBA"), 0.2), (144, 22)); f = front(T_); b.paste(f, (144, 22), f); b.paste(base.crop((0, 0, 150, 172)), (0, 0)); s = scene(b.crop((192, 0, 192 + 720, 172)), "ivory"); b.paste(s, (192, 0)); b.save(T_ / f"{n}.png"); out.append((t, b))
    for part, (x0, x1) in (("fwd", (130, 680)), ("aft", (660, 1210))):
        o = Image.new("RGB", (1650, len(out) * 440), (14, 14, 20)); d = ImageDraw.Draw(o)
        for i, (t, im) in enumerate(out): d.text((8, i * 440 + 3), t, font=F, fill=(255, 214, 80)); o.paste(im.crop((x0, 20, x1, 156)).resize((1650, 408), 0), (0, i * 440 + 28))
        o.save(T_ / f"walls-{part}.png")
