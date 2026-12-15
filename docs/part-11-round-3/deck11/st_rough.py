"""The wrong colour (idea 1, the user, 2026-12-15) as a moving rough over the salon: the two as they are now, the towel and the bottle flat shapes, nothing made.
st-rough.gif, st-rough.png (its moments)"""
import json
import st_swap as Q
from PIL import Image, ImageDraw, ImageFont
import playtest as pt
import walk
ROOT, OUT, S, X, F = Q.ROOT, Q.OUT, Q.S, Q.X, Q.F
WALL, K = (0xE9, 0xDF, 0xCC), .12
P = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))
COL = {"green": (92, 186, 70), "blue": (70, 140, 200), "pink": (238, 120, 200), "red": (170, 70, 24)}


def wash(c):
    return tuple(round(a * (1 - K) + w * K) for a, w in zip(c, WALL))


def cell(f):
    r, c = divmod(f, P["cols"]); sh = Image.open(ROOT / "assets/sprites" / P["sheets"][r // P["rows"]]).convert("RGBA"); r %= P["rows"]
    return sh.crop((c * 80, r * 80, c * 80 + 80, r * 80 + 80))


def washed(im):
    im = im.copy(); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3]:
                px[x, y] = wash(px[x, y][:3]) + (255,)
    return im


def base():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=salon11&did=bb1", start=None); b.wait(0.5); b.teleport(X(61.2), F); b.wait(1.0)
        b.eval(f"""(() => {{ const s = {S}, L = s.worldLayer.list, at = n => L.find(o => o.frame?.name === n);
            at('salon-client-lt').setVisible(false); const c = at('salon-chair-lt'); c.setX(3351).setDepth(c.depth + 0.001);
            L.find(o => o.frame?.name === 'salon-station-lt' && o.x < 3300).setFlipX(true);
            const p = s.world.people.byId.amb_stylist; p.x = 2000; s.world.people.place(p); p.sprite.x = 2000;
            s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(60.2)}, {F - 52}); }})()""")
        b.advance(0.05, draw=False)
        return walk.snap(b).convert("RGBA"), b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()


# The clock: [what, colour, s]
TIMES = []
for c, rub, gape, look in (("green", 1.4, .9, 1.0), ("blue", 1.2, .7, .7), ("pink", 1.0, .5, .5)):
    TIMES += [("squirt", c, .7), ("rub", c, rub), ("whip", c, .2), ("gape", c, gape), ("look", c, look), ("cover", c, .3)]
TIMES += [("squirt", "red", .7), ("rub", "red", 1.2), ("whip", "red", .2), ("proud", "red", .6), ("brow", "red", 1.1), ("mirror", "red", 1.2), ("shake", "red", 1.0), ("drop", "red", 1.1), ("cover", "red", .3)]
PREV = {"green": "red", "blue": "green", "pink": "blue", "red": "pink"}
TOTAL = sum(t[2] for t in TIMES)


def draw(im, v, t):
    for what, c, n in TIMES:
        if t < n: break
        t -= n
    k = t / n; fy = round(F - v[1]); lx = round(3214.5 - v[0])
    lady = Image.open(ROOT / "assets/source/ship/salon-client-2/frame_0.png").convert("RGBA"); lady = washed(lady.crop(lady.getbbox())).transpose(Image.FLIP_LEFT_RIGHT)
    x0, y0 = lx - lady.width // 2, fy - lady.height
    head = lady.crop((0, 0, lady.width, 17)); dx = 0
    if what == "shake": dx = (-1, 0, 1, 0)[int(t / .12) % 4]
    if dx:
        lady.paste((0, 0, 0, 0), (0, 0, lady.width, 17)); lady.alpha_composite(head, (max(dx, 0), 0), (max(-dx, 0), 0))
    im.alpha_composite(lady, (x0, y0))
    hair = c if what in ("whip", "gape", "look", "proud", "brow", "mirror", "shake", "drop") or what == "cover" else PREV[c]
    rgb = Q.dye(im.convert("RGB"), (lx - 10, fy - 56, lx + 26, fy - 28), Q.TINTS[hair]); im = rgb.convert("RGBA"); d = ImageDraw.Draw(im)
    hx, hy = lx + 14, fy - 47                                     # (her head's middle)
    towel, edge, hand = wash((238, 236, 228)), wash((176, 178, 184)), (hx + 14, fy - 40)
    if what == "gape" or what == "look":                          # (she turns a page)
        if .3 < k < .7: d.line((lx - 18, fy - 34, lx - 14, fy - 40), fill=wash((250, 250, 246)), width=2)
    if what == "rub" or (what == "cover" and k > .4):
        w = (-1, 0, 1, 0)[int(t / .08) % 4] if what == "rub" else 0
        d.ellipse((hx - 9 + w, hy - 9, hx + 9 + w, hy + 8), fill=towel, outline=edge); d.polygon([(hx + 2 + w, hy + 4), (hx + 10 + w, hy + 2), (hx + 10 + w, hy + 18), (hx + 3 + w, hy + 18)], fill=towel, outline=edge)
    if what == "whip":
        d.polygon([(hx + 4, hy - 8), (hx + 22, hy - 16), (hx + 24, hy - 6), (hx + 8, hy + 2)], fill=towel, outline=edge)
    if what in ("gape", "look", "proud", "brow", "mirror", "shake", "drop") or (what == "cover" and k <= .4):
        d.polygon([(hx + 18, hy + 10), (hx + 24, hy + 10), (hx + 25, hy + 28), (hx + 17, hy + 28)], fill=towel, outline=edge)
    lean = {"squirt": -4, "rub": -5, "whip": 0, "gape": 3, "look": 2, "cover": -4, "proud": 1, "brow": 0, "mirror": 0, "shake": 0, "drop": 0}[what]
    a = P["people"]["stylist"]; frames = a["anims"]["work"]; i = int(t / .12) % len(frames) if what == "rub" else len(frames) // 2 if what == "brow" else 0
    man = washed(cell(frames[i] if what in ("rub", "brow", "squirt") else a["stand"])).transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(man, (round(3256 - v[0]) - 40 + lean, fy - 79 + (2 if what == "drop" else 0))); d = ImageDraw.Draw(im)
    if what in ("squirt", "look"):
        bx, by = (hx + 3, hy - 22) if what == "squirt" else (hx + 25, hy - 6)
        d.rectangle((bx - 2, by, bx + 3, by + 8), fill=wash(COL[c]), outline=wash((46, 34, 47))); d.line((bx, by + 9, bx + 1, by + 9), fill=wash((46, 34, 47)))
        if what == "squirt" and k > .3:
            d.line((bx, by + 11, bx, by + 14), fill=wash(COL[c]), width=2)
    return im.convert("RGB"), what, c


if __name__ == "__main__":
    b, v = base(); T, n, pics, seen, cells = 0, 0, [], set(), []; f = ImageFont.truetype("arialbd.ttf", 18)
    names = {"squirt": "the bottle", "rub": "rubs it in", "gape": "freezes", "look": "looks at the bottle", "brow": "wipes his brow", "mirror": "she looks", "shake": "shakes her head", "drop": "his shoulders drop"}
    while T < TOTAL:
        im, what, c = draw(b.copy(), v, T); box = (30, 88, 190, 198); pics.append(im.crop(box).resize((800, 550), 0))
        if (what, c) not in seen and what in names and (c in ("green", "red") or what == "gape"):
            q, _, _ = draw(b.copy(), v, T + .25); seen.add((what, c)); q = q.crop(box).resize((480, 330), 0); ImageDraw.Draw(q).text((8, 6), f"{T:.1f} s  {names[what]}", font=f, fill="#8a1f1f"); cells.append(q)
        T += .06
    pics[0].save(OUT / "st-rough.gif", save_all=True, append_images=pics[1:], duration=60, loop=0)
    o = Image.new("RGB", (484 * 3, 334 * -(-len(cells) // 3))); [o.paste(q, (i % 3 * 484, i // 3 * 334)) for i, q in enumerate(cells)]; o.save(OUT / "st-rough.png"); print(round(TOTAL, 1), len(cells), o.size)
