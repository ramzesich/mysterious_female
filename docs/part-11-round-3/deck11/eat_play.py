"""The two eaters' loops laid into the running game's own picture of their tables at 12% and 8% (eat-play.gif, eat-wash.png: the game's view); nothing of the game is changed."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
CLIPS = ROOT / "assets/source/people/cafe-eaters-raw/clips"
S, F = "window.__ship", floor_y(11)
WASH = (0xE9, 0xDF, 0xCC)
FONT = ImageFont.truetype("arialbd.ttf", 20)
BOY = [[0, 240]] + [[i, 120] for i in range(1, 16)] + [[i, 120] for i in (12, 13, 14, 15)]
MAN = [[0, 1300], [1, 140], [2, 160], [3, 240], [4, 240], [5, 140]] + [[7, 180], [8, 180], [9, 180], [8, 180]] * 2 + [[10, 300], [11, 180], [12, 260], [13, 700], [14, 300], [15, 200]]
LEVELS = (("11BF: washed 12%", 0.12), ("11BG: washed 8%", 0.08))


def washed(im, k):
    out = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, WASH), k).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def at(steps, T):
    T %= sum(ms for _, ms in steps)
    for f, ms in steps:
        if T < ms:
            return f
        T -= ms


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=cafe11&did=bb5,washie", start=None)
        b.wait(1.0)
        b.eval(f"""(() => {{ const s = {S}; const go = c => (c.list || []).forEach(o => {{ if (o.frame && /orange-juice/.test(o.frame.name)) o.setVisible(false); if (o.list) go(o); }}); go(s.children); go(s.worldLayer); }})()""")
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({X(165.5)}, {S}.cameras.main.midPoint.y); 1")
        b.wait(0.3)
        shot = walk.snap(b).convert("RGBA")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()
    strips = {w: Image.open(CLIPS / f"{w}.png").convert("RGBA") for w in ("boy", "man")}

    def view(k, T):
        im = shot.copy()
        for w, m, steps in (("boy", 164.2, BOY), ("man", 166.8, MAN)):
            f = at(steps, T)
            im.alpha_composite(washed(strips[w].crop((f * 88, 0, f * 88 + 88, 80)), k), (round(X(m)) - 44 - round(v[0]), round(F - 72 - v[1])))
        return im.convert("RGB")
    sheet = Image.new("RGB", (960, 2 * 574), (24, 24, 34))
    for i, (name, k) in enumerate(LEVELS):
        ImageDraw.Draw(sheet).text((10, i * 574 + 5), name + " (the game's view; tables, chairs and bowl as they are, 20%)", font=FONT, fill=(255, 224, 120))
        sheet.paste(view(k, 0).resize((960, 540), 0), (0, i * 574 + 34))
    sheet.save(OUT / "eat-wash.png")
    x0, y0 = round(X(162.4) - v[0]), round(F - 78 - v[1])
    frames = []
    for n in range(int(sum(ms for _, ms in MAN) / 60)):
        im = Image.new("RGB", (1200, 2 * (30 + 84 * 4)), (24, 24, 34))
        for i, (name, k) in enumerate(LEVELS):
            ImageDraw.Draw(im).text((8, i * 366 + 4), name, font=FONT, fill=(255, 224, 120))
            im.paste(view(k, n * 60).crop((x0, y0, x0 + 300, y0 + 84)).resize((1200, 336), 0), (0, i * 366 + 30))
        frames.append(im)
    frames[0].save(OUT / "eat-play.gif", save_all=True, append_images=frames[1:], duration=60, loop=0)
    s = Image.new("RGB", (1200, 4 * 336), (24, 24, 34))
    for i, n in enumerate((6, 14, 26, 70)):
        s.paste(frames[min(n, len(frames) - 1)].crop((0, 30, 1200, 366)), (0, i * 336))
    s.save(OUT / "eat-play.png")
    print(len(frames), "frames", sum(ms for _, ms in BOY), sum(ms for _, ms in MAN))


main()
