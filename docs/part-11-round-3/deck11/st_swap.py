"""The salon's two mirrors changed over (the user, 2026-12-15): the client and the stylist at the forward one, turned round, the empty chair at the aft one; and her hair
in the colours of the wrong-colour sequence (idea 1). Moved in the running game's picture, nothing built. st-swap.png, st-view.png"""
import colorsys
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S, X, F = "window.__ship", pt.exact_x, pt.floor_y(11)
TINTS = {"red": None, "green": (112, .78, 1.12), "blue": (208, .72, 1.12), "pink": (322, .55, 1.5)}


def shot():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=salon11&did=bb1", start=None); b.wait(0.5)
        b.teleport(X(61.2), F); b.wait(1.0)
        b.eval(f"""(() => {{ const s = {S}, L = s.worldLayer.list, at = n => L.find(o => o.frame?.name === n);
            at('salon-client-lt').setX(3214.5).setFlipX(true); const c = at('salon-chair-lt'); c.setX(3351).setDepth(c.depth + 0.001); L.find(o => o.frame?.name === 'salon-station-lt' && o.x < 3300).setFlipX(true);
            const p = s.world.people.byId.amb_stylist; p.x = 3256; p.dir = -1; s.world.people.place(p);
            s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(60.2)}, {F - 52}); }})()""")
        b.advance(0.1, draw=False)
        return walk.snap(b).convert("RGB"), b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    finally:
        b.close()


def dye(im, box, tint):
    if not tint:
        return im
    im = im.copy(); h0, s0, v0 = tint
    for x in range(box[0], box[2]):
        for y in range(box[1], box[3]):
            r, g, b = im.getpixel((x, y)); h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if h * 360 < 26 and s > .5 and v < .76:
                im.putpixel((x, y), tuple(round(255 * c) for c in colorsys.hsv_to_rgb(h0 / 360, s * s0, min(1, v * v0))))
    return im


if __name__ == "__main__":
    im, v = shot(); x0, fy = round(3214.5 - v[0]), round(F - v[1])
    box = (x0 - 10, fy - 56, x0 + 24, fy - 28)
    im.resize((960, 540), 0).save(OUT / "st-view.png")
    f = ImageFont.truetype("arialbd.ttf", 22); o = Image.new("RGB", (1204, 724))
    for k, (n, t) in enumerate(TINTS.items()):
        c = dye(im, box, t).crop((x0 - 46, fy - 84, x0 + 104, fy + 6)).resize((600, 360), 0); ImageDraw.Draw(c).text((10, 8), n, font=f, fill="#8a1f1f"); o.paste(c, (k % 2 * 604, k // 2 * 364))
    o.save(OUT / "st-swap.png"); print(x0, fy)
