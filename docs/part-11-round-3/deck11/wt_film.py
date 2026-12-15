"""The waitress in the closed bar, tried in the running game's picture (nothing built): a round with the mugs and back; Bumbusik's dash at her, the mugs in her arms and
without them, and from behind her; a tangerine stopped and passed back. wt-film-1-round.gif, -2-dash-mugs.gif, -3-dash-empty.gif, -4-dash-behind.gif, -5-kick.gif (80 ms a picture).    python docs/part-11-round-3/deck11/wt_film.py"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/barwaitress-raw"
S = "window.__ship"
F = floor_y(11)
BAR, CRATE = X(202) + 87, X(202) + 280
DT = 0.08
MIX = {}


def set_down(im):
    """A clip's frame on the floor by its lowest row (her shoes a px under the floor line, as everyone's)."""
    box = im.getchannel("A").getbbox()
    out = Image.new("RGBA", (96, 96)); out.paste(im, (0, 86 - box[3]))
    return out


b = pt.Browser(stepped=True)


def tex(key, im):
    buf = io.BytesIO(); im.save(buf, "PNG")
    b.eval(f"{S}.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}')")


def load():
    n = 0
    for c in ("walk-mugs", "walk", "look-mugs", "look", "wobble", "kick-mugs", "kick", "counter"):
        for k in range(len(list((RAW / "clips" / c).glob("*.png")))):
            tex(f"{c}{k}", set_down(palettize(Image.open(RAW / "clips" / c / f"{k}.png").convert("RGBA")))); n += 1
    tex("fruit", Image.open(OUT / "fruit.png").convert("RGBA"))
    b.wait(0.6)
    b.eval(f"(() => {{ const s = {S}; window.__w = s.add.image(0, {F + 1}, 'counter0').setOrigin(0.5, 1).setDepth(s.DEPTH.player - 0.1); window.__f = s.add.image(0, {F + 1}, 'fruit').setOrigin(0.5, 1).setDepth(s.DEPTH.player - 0.05).setVisible(false); s.world.add([window.__w, window.__f]); }})()")


def her(clip, k, x, west=False):
    # (Her cell is 96 px, the floor under its row 85: 10 px under it are empty.)
    b.eval(f"window.__w.setTexture('{clip}{k}').setPosition({round(x)}, {F + 1 + 10}).setFlipX({'true' if west else 'false'})")


def fruit(x, y=0, on=True):
    b.eval(f"window.__f.setVisible({'true' if on else 'false'}).setPosition({round(x)}, {F + 1 - y})")


def start(m, open_=False):
    b.open("?play&at=bar11&did=bb5" + ("&regions=1,2,3,4,5,6,7,8" if open_ else ""), start=None)
    b.wait(1.0)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.spawnAt({{x: {X(m)}, y: {F}, route: 'inside'}})")
    b.wait(1.2)
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(205.7)}, {F - 60}); }})()")


def save(name, pics):
    big = [p.crop((60, 64, 440, 206)).resize((1140, 426), 0) for p in pics]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=80, loop=0)
    return big


def step():
    b.advance(DT - 1 / 60, draw=False)
    return walk.snap(b)


sheet = []
try:
    # 1. A round: at the crate, to the counter with the mugs, there, back with her hands empty. Bumbusik by the door, out of the way.
    start(202.8); load()
    pics = []
    for k in range(20):
        her("counter", min(15, k), CRATE); pics.append(step())
    x, k = CRATE, 0
    while x > BAR:
        her("walk-mugs", k % 12, x, True); pics.append(step()); x -= 3; k += 1
    for k in range(20):
        her("counter", min(15, k), BAR); pics.append(step())
    x, k = BAR, 0
    while x < CRATE:
        her("walk", k % 12, x); pics.append(step()); x += 3.1; k += 1
    big = save("wt-film-1-round", pics); sheet += [big[8], big[45], big[92]]
    # 2 to 4. The dash through her. At her (she goes to meet Bumbusik): she stops, looks back, the mugs wobble, she goes on. From behind: the mugs alone.
    for name, m, x, way, clip, then in (("wt-film-2-dash-mugs", 203.9, X(206.9), -1, "walk-mugs", "look-mugs"), ("wt-film-3-dash-empty", 207.6, X(204.7), 1, "walk", "look"),
                                        ("wt-film-4-dash-behind", 207.9, X(206.6), -1, "walk-mugs", "wobble")):
        go = "right" if X(m) < x else "left"
        start(m); load()
        pics, k, done = [], 0, None
        for t in range(58):
            if t == 10:
                b.key(go, True)
            if t == 12:
                b.tap("d")
            if t == 20:
                b.key(go, False)
            px = b.eval(f"{S}.player.x")
            if done is None and t > 11 and (px - x) * (1 if go == "right" else -1) > 2:
                done = 0
            n = len(list((RAW / "clips" / then).glob("*.png")))
            if done is not None and done < n:
                her(then, done, x, way < 0); done += 1
            else:
                her(clip, k % 12, x, way < 0); x += 3 * way; k += 1
            pics.append(step())
        print(name, "passed", done, b.eval(f"{S}.lastMishap?.name ?? null"))
        big = save(name, pics); sheet += [big[21]]
    # 5. A tangerine along the floor to her: stopped, passed back.
    start(204.1); load()
    pics, x, k, t = [], X(207.0), 0, 0
    fx, stage = X(204.5), "roll"
    while t < 70:
        if stage == "roll":
            fruit(fx); fx += 5.5
            if fx >= x - 14:
                stage, n = "kick", 2
        elif stage == "kick":
            foot = {3: 12}.get(n, 10)
            if n <= 11:
                fx = x - foot
                fruit(fx)
            else:
                fx -= 7; fruit(fx)
            n += 0.75
            if n >= 16:
                stage = "on"
        else:
            if fx > X(204.3):
                fx -= 4; fruit(fx)
            else:
                fruit(0, on=False)
        if stage == "kick":
            her("kick-mugs", int(n), x, True)
        else:
            her("walk-mugs", k % 12, x, True); x -= 3 if stage == "roll" else 3; k += 1
        pics.append(step()); t += 1
        if stage == "on" and x < X(205.0):
            break
    big = save("wt-film-5-kick", pics); sheet += [big[16], big[26]]
finally:
    b.close()
out = Image.new("RGB", (2 * 1140 // 2 * 1, 1), "white")
W, H = 760, 284
out = Image.new("RGB", (2 * W + 8, 4 * (H + 6)), "white")
for k, im in enumerate(sheet):
    out.paste(im.resize((W, H), 0), ((k % 2) * (W + 8), (k // 2) * (H + 6)))
out.save(OUT / "wt-film.png")
