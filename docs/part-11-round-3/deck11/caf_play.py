"""The built buffet and Washie in the game, walked with real keys: the room end to end (caf-built.png), her walk aft from the doorway to the lifts (caf-play.gif, the
game's view), what each moment was. Nothing of the game is changed.    python docs/part-11-round-3/deck11/caf_play.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
F = floor_y(11)
BUF = f"{W}.movers.find(m => m.def?.id === 'haz_queue')"
WASH = f"{W}.movers.find(m => m.def?.id === 'npc_washie')"


def strip(b, a, z):
    out = Image.new("RGB", (int(X(z) - X(a)), 156))
    m = a
    while m < z:
        L, R = int(X(m)), int(X(min(z, m + 8)))
        b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {F - 52}); }})()")
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        out.paste(img.crop((int(L - v[0]), int(F - 130 - v[1]), int(R - v[0]), int(F + 26 - v[1]))), (L - int(X(a)), 0))
        m += 8
    return out


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=buffet&did=bb5", start=None)
        b.wait(1.0)
        print("errors at the start:", b.eval("window.__errors || []"))
        b.eval(f"{S}.spawnAt({{x: {X(176)}, y: {F}, route: 'inside'}})")
        b.wait(2.0)
        im = strip(b, 159.0, 195.0)
        h = im.width // 2
        sheet = Image.new("RGB", (h * 2, 2 * 316), (20, 20, 30))
        for k in (0, 1):
            sheet.paste(im.crop((k * h, 0, k * h + h, 156)).resize((h * 2, 312), 0), (0, k * 316))
        sheet.save(OUT / "caf-built.png")
        print(b.eval(f"JSON.stringify({BUF}.state())"))
        # A minute of them, nobody near: how many at stalls, how long between, any two through each other.
        b.eval(f"{S}.spawnAt({{x: {X(186)}, y: {F}, route: 'inside'}}); {S}.player.setAlpha(1)")
        log = []
        for _ in range(600):
            b.advance(0.1, draw=False)
            log.append(b.eval(f"{BUF}.state()"))
        at = [sum(q["at"] == "stall" for q in st) for st in log]
        walkers = [sum(q["at"] == "walk" for q in st) for st in log]
        close = min((abs(a["x"] - c["x"]) for st in log for i, a in enumerate(st) for c in st[i + 1:] if a["at"] == c["at"] == "walk"), default=None)
        same = sum(len({q["stall"] for q in st if q["at"] == "stall"}) != sum(q["at"] == "stall" for q in st) for st in log)
        print("a minute: at stalls mean %.1f (max %d), walking mean %.1f (max %d), the closest two walkers %s px, two at one stall %d times, reaching %d%%" % (
            sum(at) / len(at), max(at), sum(walkers) / len(walkers), max(walkers), close, same, 100 * sum(q["reaching"] for st in log for q in st) / max(1, sum(at))))
        # Her walk, from the doorway aft, hopping who holds her.
        b.eval(f"{S}.spawnAt({{x: {X(160.5)}, y: {F}, route: 'inside'}}); {S}.cameras.main.startFollow({S}.player, true, 0.15, 0.15)")
        b.wait(1.5)
        frames, said, t = [], None, 0.0
        b.key("right", True)
        hop = 0
        while t < 40:
            st = b.eval(f"(() => {{ const p = {S}.player; return {{x: p.x, y: p.y, mode: {S}.mode, w: {WASH}.now(), alert: {S}.alert.visible ? {S}.alert.text : null, line: {BUF}.state().filter(q => q.blocking).map(q => q.x)}}; }})()")
            ahead = [x - st["x"] for x in st["line"] if 0 < x - st["x"] < 66]
            if ahead and hop <= 0 and st["mode"] == "play" and min(ahead) > 30:
                b.key("space", True)
                hop = 6
            if hop > 0:
                hop -= 1
                if hop == 2:
                    b.key("space", False)
            key = (st["mode"], st["w"]["state"], st["w"]["says"], st["alert"])
            if key != said:
                print(f"  {t:5.1f} s  {st['x'] / 48 - 10:6.1f} m  {key}")
                said = key
            frames.append(walk.snap(b))
            b.advance(0.1 - 1 / 60, draw=False)
            t += 0.1
            if st["x"] > X(193.6):
                break
        b.key("right", False)
        big = [im.resize((960, 540), 0) for im in frames]
        big[0].save(OUT / "caf-play.gif", save_all=True, append_images=big[1:], duration=100, loop=0, disposal=1)
        print("errors:", b.eval("window.__errors || []"), len(frames), "frames, at", st["x"] / 48 - 10, "flag", b.eval(f"{W}.progress.has('washie')"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
