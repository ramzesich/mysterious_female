"""The Sports Bar, its waiting fans and the aft stairs as built, with real keys: sb-built-*.png, sb-built.png.    python docs/part-11-round-3/deck11/sb_built.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
b = pt.Browser(stepped=True)
shots = []
deck = lambda: b.eval(f"{S}.deckOfY({S}.player.y)")
fans = lambda: b.eval(f"Object.fromEntries({S}.world.movers.filter(m => ['blk_fan_c', 'blk_fan_c11', 'sportsbar'].includes(m.def?.id)).map(m => [m.def.id, m.state()]))")
regions = lambda: b.eval(f"{S}.save.regions")


def shot(name):
    im = walk.snap(b)
    im.resize((1440, 810), 0).save(OUT / f"sb-built-{len(shots) + 1}.png")
    shots.append((name, im))


def put(m, d):
    b.eval(f"{S}.spawnAt({{x: {X(m)}, y: {floor_y(d)}, route: 'inside'}})")
    b.wait(1.2)


def hold(key, s):
    b.key(key, True); b.wait(s); b.key(key, False)


try:
    b.open("?reset&play&at=fan10&did=bb1", start=None)
    b.wait(1.0)
    print("deck 10 first:", regions(), fans())
    put(195.3333, 10); hold("up", 0.5)
    print("  up at the foot: deck", deck(), b.eval(f"{S}.mode"), b.eval(f"{S}.lastBlocked"))
    b.wait(0.3); shot("1. Deck 10, before she has been on deck 11: the stairs up are his")
    put(197.0, 11)
    print("on deck 11:", regions(), fans())
    shot("2. Deck 11's lobby: the queue, and he has moved up")
    put(199.0, 11); hold("up", 0.5)
    print("  up at the foot: deck", deck(), b.eval(f"{S}.mode"), b.eval(f"{S}.lastBlocked"))
    b.wait(0.5)
    # Down to deck 10 by the same stairs, and back.
    put(199.0, 11)
    b.key("down", True); t = 0
    while t < 6 and b.eval(f"{S}.player.y") < floor_y(10) - 14:
        b.wait(0.1); t += 0.1
    b.key("down", False); b.wait(0.8)
    print("  down by the stairs: deck", deck(), "in", round(t, 1), "s", fans()["blk_fan_c"])
    shot("3. Down those stairs again: deck 10, open now")
    # Through the bar by foot.
    put(197.0, 11)
    b.key("right", True); t = 0
    while t < 12 and b.eval(f"{S}.player.x") < X(204.9):
        b.wait(0.1); t += 0.1
        if t > 0.5 and abs(b.eval(f"{S}.player.x") - X(201.7)) < 8:
            b.tap("e")
    b.key("right", False); b.wait(0.8)
    print("walked into the bar in", round(t, 1), "s; hit", b.eval(f"{S}.lastMishap?.name ?? null"))
    shot("4. The bar closed")
    b.key("right", True); t = 0
    while t < 12 and b.eval(f"{S}.player.x") < X(211.0):
        b.wait(0.1); t += 0.1
        if abs(b.eval(f"{S}.player.x") - X(209.6)) < 8:
            b.tap("e")
    b.key("right", False)
    print("and out to the Great Outdoors in", round(t, 1), "s")
    put(206, 12)      # (clear of Teppanyaki's flares: one sent her back to her lamp seconds later)
    print("deck 12:", regions(), fans())
    put(205.0, 11)
    shot("5. The bar open, once she has been on deck 12")
    put(197.0, 11); shot("6. The lobby then: the stairs free")
    put(199.0, 11); b.key("up", True); t = 0
    while t < 6 and not (deck() == 12 and b.eval(f"{S}.mode") == "play"):
        b.wait(0.1); t += 0.1
    b.key("up", False)
    print("up those stairs: deck", deck(), "in", round(t, 1), "s")
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
out = Image.new("RGB", (2 * 970, 3 * 420), "white")
d = ImageDraw.Draw(out)
for k, (n, im) in enumerate(shots):
    x, y = (k % 2) * 970, (k // 2) * 420
    d.text((x + 6, y + 4), n, font=font, fill="black")
    out.paste(im.crop((0, 30, 480, 220)).resize((960, 380), 0), (x, y + 36))
out.save(OUT / "sb-built.png")
