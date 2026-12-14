"""The two eaters' stills laid into the running game's own picture of their tables (eat-place.png, eat-close.png); nothing of the game is changed."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/cafe-eaters-raw"
S, F = "window.__ship", floor_y(11)
WASH = (0xE9, 0xDF, 0xCC)
FONT = ImageFont.truetype("arialbd.ttf", 22)
dist = lambda a, b: sum(abs(a[i] - b[i]) for i in range(3))
green = lambda p: p[1] > 90 and p[1] - p[0] > 60 and p[1] - p[2] > 40


def people(n):
    im, bare = Image.open(RAW / "gen" / f"mended-{n}.png").convert("RGB"), Image.open(RAW / "bare.png").convert("RGB")
    out = Image.new("RGBA", im.size)
    boy = lambda x, y: (33 <= x <= 72 and y <= 44) or (47 <= x <= 69 and 44 < y <= 69)
    man = lambda x, y: 126 <= x <= 157 and (y <= 44 or y <= 71)
    for y in range(80):
        for x in range(208):
            p = im.getpixel((x, y))
            if green(p) or not (boy(x, y) or man(x, y)):
                continue
            q = bare.getpixel((x, y))
            if not green(q) and dist(p, q) < 75:
                continue
            out.putpixel((x, y), tuple(round(c + (w - c) * 0.2) for c, w in zip(p, WASH)) + (255,))
    # loose specks off
    px, seen = out.load(), set()
    for y in range(80):
        for x in range(208):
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
                        if 0 <= q[0] < 208 and 0 <= q[1] < 80 and q not in seen and px[q][3]:
                            seen.add(q)
                            st.append(q)
            if len(part) < 10:
                for q in part:
                    px[q] = (0, 0, 0, 0)
    return out


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=cafe11&did=bb5,washie", start=None)
        b.wait(1.0)
        b.eval(f"""(() => {{ const s = {S}, lit = []; const go = c => (c.list || []).forEach(o => {{ if (o.frame && /orange-juice/.test(o.frame.name)) o.setVisible(false); if (o.list) go(o); }}); go(s.children); go(s.worldLayer); }})()""")
        b.wait(1.5)
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({X(165.5)}, {S}.cameras.main.midPoint.y); 1")
        b.wait(0.2)
        shot = walk.snap(b).convert("RGBA")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    views = []
    for n in (1, 2):
        im = shot.copy()
        im.alpha_composite(people(n), (round(X(164.2) - 40 - v[0]), round(F - 72 - v[1])))
        views.append(im.convert("RGB"))
    sheet = Image.new("RGB", (960, 2 * 574), (24, 24, 34))
    for i, (im, name) in enumerate(zip(views, ("11BD", "11BE"))):
        ImageDraw.Draw(sheet).text((10, i * 574 + 4), f"{name}: the boy with his sundae, the man with his one banana (the game's view)", font=FONT, fill=(255, 224, 120))
        sheet.paste(im.resize((960, 540), 0), (0, i * 574 + 34))
    sheet.save(OUT / "eat-place.png")
    x0, y0 = round(X(162.4) - v[0]), round(F - 74 - v[1])
    close = Image.new("RGB", (300 * 5, 2 * (34 + 80 * 5)), (24, 24, 34))
    for i, (im, name) in enumerate(zip(views, ("11BD", "11BE"))):
        ImageDraw.Draw(close).text((10, i * 434 + 4), f"{name}, enlarged 5 times", font=FONT, fill=(255, 224, 120))
        close.paste(im.crop((x0, y0, x0 + 300, y0 + 80)).resize((1500, 400), 0), (0, i * 434 + 34))
    close.save(OUT / "eat-close.png")


main()
