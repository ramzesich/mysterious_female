"""Item 8 (P) recorded in the running game, stepped by hand, from the renderer at the game's px: the couple into and out
of their dip (r8-play-dip.gif), a plane between the cadets (r8-play-planes.gif), a plane in her hair (r8-play-hair.gif),
a tangerine caught and shared (r8-play-share.gif); a strip of each.

    python docs/part-11-round-3/deck9/r8_play.py"""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
WZ = f"{W}.movers.find(m => m.def?.id === 'haz_waltz_9')"
PL = f"{W}.movers.find(m => m.def?.id === 'haz_planes_9')"
D9 = floor_y(9)


def record(b, name, n, step, cx, follow=False, box=(90, 60, 390, 215)):
    frames = []
    for _ in range(n):
        if follow:
            cx = b.eval(f"{S}.player.x")
        b.eval(f"(c => {{ c.stopFollow(); c.centerOn({cx}, {D9 - 60}); }})({S}.cameras.main)")
        b.advance(step, draw=False)
        frames.append(walk.snap(b).crop(box))
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
    big[0].save(OUT / f"r8-play-{name}.gif", save_all=True, append_images=big[1:], duration=round(step * 1000), loop=0)
    keys = frames[:: max(1, len(frames) // 8)][:8]
    strip = Image.new("RGB", (len(keys) * keys[0].width, keys[0].height))
    for i, f in enumerate(keys):
        strip.paste(f, (i * f.width, 0))
    strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST).save(OUT / f"r8-play-{name}.png")


b = pt.Browser(stepped=True)
try:
    mid = round(X(38))
    # The couple's last turn into the dip at the aft end and up again; she out of sight by the captain's door.
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    b.wait(0.8)
    b.eval(f"{S}.player.setAlpha(0)")
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'glide'; q.walked = 0; q.dir = 1; p.x = {round(X(43)) - 77}; }})({WZ})")
    record(b, "dip", 64, 0.1, X(41.5))
    # A plane from his door to hers, she out of their lane.
    b.eval(f"(q => {{ q.planes.forEach(pl => pl.img.destroy()); q.planes = []; q.phase = 'wait'; q.k = 1e9; q.turn = 0; }})({PL})")
    record(b, "planes", 50, 0.1, X(48), box=(30, 60, 450, 215))
    # A plane in her hair: she stands in his plane's way near his door, facing it.
    b.open("?reset&play&at=cadets9&cards=all", start=None)
    b.wait(0.8)
    b.eval(f"(q => {{ q.planes.forEach(pl => pl.img.destroy()); q.planes = []; q.phase = 'wait'; q.k = -1e9; q.turn = 0; }})({PL})")
    doors = b.eval(f"{PL}.state().doors")
    b.teleport(doors[0] + 70, D9)
    b.tap("left", 0.03)
    b.wait(0.3)
    b.eval(f"{S}.safeUntil = 0; (q => {{ q.k = 1e9; }})({PL})")
    record(b, "hair", 52, 0.1, doors[0] + 60)
    # A tangerine thrown at the couple, caught and shared; she stays where she threw it from.
    b.open("?reset&play&at=waltz9&cards=all", start=None)
    b.wait(0.8)
    b.eval(f"(q => {{ const p = q.people[0]; q.phase = 'glide'; q.def.v = 0; p.x = {mid}; }})({WZ})")
    b.teleport(mid + 70, D9)
    b.tap("left", 0.03)
    b.wait(0.3)
    b.eval(f"{S}.save.tangerines = 5")
    b.tap("f")
    record(b, "share", 46, 0.1, mid + 30)
    print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
