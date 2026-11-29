"""Deck 5 walked as a player, recorded (part 11's third round, the method's second pass): from the start link aft to
La Cucina's far end with real keys, getting by every new thing; then each new hit as a short clip. Run from the
repo's root:   python docs/part-11-round-3/deck5_walk.py
GIFs into docs/part-11-round-3/play/ (100 ms a frame, the game's own pixels doubled)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent / "play"
OUT.mkdir(exist_ok=True)
S, W = "window.__ship", "window.__ship.world"
mv = lambda mid: f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"
M = lambda px: px / 48


def band(img, s, cam):
    """A frame cut to her deck's band."""
    cy = int(round(s["y"] - cam[1]))
    y0 = max(0, min(270 - 172, cy - 150))
    c = img.crop((0, y0, 480, y0 + 172))
    return c.resize((960, 344), Image.NEAREST)


def gif(name, frames, ms=100):
    frames[0].save(OUT / f"{name}.gif", save_all=True, append_images=frames[1:], duration=ms, loop=0, disposal=2)
    print(OUT / f"{name}.gif", len(frames), "frames")


def clip(b, name, act, secs=6.0):
    """What happens when she does `act`: a frame every tenth of a second until she is hers again at her checkpoint."""
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    frames, t, hit = [], 0.0, None
    act()
    while t < secs:
        img = walk.snap(b)
        s = pt.her(b)
        cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        frames.append(band(img, s, cam))
        hit = hit or s["hit"]
        b.wait(0.1)
        t += 0.1
        if hit and s["mode"] == "play" and t > 2.5 and b.eval(f"!{S}.respawning"):
            break
    for k in ("left", "right"):
        b.key(k, False)
    print(f"  {name}: {hit}")
    gif(name, frames)


b = pt.Browser(stepped=True)
try:
    b.open("?play&at=atrium-floor", start=None)
    b.wait(1.0)
    s = pt.her(b)
    print("the link puts her at deck 5,", s["m"], "m")
    st, line, car, mop, fl = mv("haz_stroll_5"), mv("haz_line_5"), mv("haz_car_5"), mv("haz_mop_5"), mv("haz_flare_5")
    solid = lambda sid: (b.eval(f"{W}.solids.find(t => t.id === '{sid}').zone.x") - 480) / 48
    frames, log, last = [], [], {}
    t0 = b.now()

    def each(b, s):
        global last
        ch = {k: s[k] for k in ("mode", "hit", "door") if s[k] != last.get(k)}
        if ch:
            log.append(f"{b.now() - t0:6.1f} s {s['m']:6.1f} m  {ch}")
        last = s
        if len(frames) < (b.now() - t0) / 0.2:
            cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            frames.append(band(walk.snap(b), s, cam))

    dry = f"(q => q.state === 'dry' && q.phase({S}.time.now)[1] < 0.7)({mop})"
    coming = f"(c => c.way < 0 && {S}.time.now >= c.haltUntil && c.x > {exact_x(129.0)} && c.x < {exact_x(131.0)})({car})"
    lull = f"(f => f.phase({S}.time.now)[0] === 'calm' && {S}.time.now < f.coolUntil - 2000)({fl})"
    why = pt.walk_to(b, 5, 163.5, limit=240, each=each,
                     hops=[solid("haz_bag_5") - M(40), solid("haz_wine_5") - M(40)],
                     # (Whoever walks in her way is hopped; one at a picture, back turned, is passed in front of.)
                     live_hops=[(f"{st}.people[0].x", 58), (f"{st}.people[1].x", 58), (f"{car}.x", 44)]
                     + [(f"(p => p.blocking ? p.x : -99999)({line}.people[{i}])", 58) for i in range(4)],
                     # (The two strolling are side by side at times, longer than her jump: she waits for them to be apart.)
                     waits=[(92.3, f"(q => q.people[1].x - q.people[0].x > 125 && q.people[0].x > {exact_x(93.8)})({st})", 30),
                            (102.9, dry, 12), (126.3, coming, 20), (154.4, lull, 20)])
    print("the walk aft, hands free:", why or "there", f"in {b.now() - t0:.0f} s")
    print("\n".join(log))
    gif("deck5-walk-aft", frames, ms=200)

    # Each new hit, as she meets it in play. (She is hers again first.)
    pt.wait_js(b, f"{S}.mode === 'play' && !{S}.respawning", 15)
    b.eval(f"{W}.carryBox.drop()")

    def run(key, m, settle=1.2):
        def go():
            b.teleport(exact_x(m), D5)
            b.wait(settle)
            b.key(key, True)
        return go
    def into_browser():
        b.teleport(b.eval(f"{line}.people[1].lo") - 90, D5)
        b.wait(1.2)
        b.eval(f"{line}.people.forEach(p => {{ p.lookUntil = {S}.time.now + 600000; p.x = p.stop; }})")
        b.eval(f"(p => {{ p.lookUntil = 0; p.waitUntil = 0; p.goal = p.lo; p.end = p.lo; p.x = p.lo + 46; }})({line}.people[1])")
        b.key("right", True)
    clip(b, "hit-line", into_browser)
    b.eval(f"(p => {{ p.dir = -1; p.waitUntil = 0; p.walkUntil = {S}.time.now + 9000; p.x = {exact_x(95.0)}; }})({st}.people[0])")
    clip(b, "hit-stroller", run("right", 92.9))

    def wet():
        b.teleport(exact_x(101.9), D5)
        pt.wait_js(b, f"{mop}.state === 'tell'", 9)
        b.wait(0.5)
        b.key("right", True)
    clip(b, "hit-wet-floor", wet, secs=7)

    def car_hit():
        b.teleport(exact_x(126.0), D5)
        b.wait(1.2)
        b.key("right", True)
    clip(b, "hit-car", car_hit)

    def flame():
        b.eval(f"(f => {{ f.next = {S}.time.now + 600000; f.coolUntil = 0; f.hitAt = 0; }})({fl})")
        b.teleport(exact_x(152.5), D5)
        b.wait(0.6)
        b.key("right", True)
    clip(b, "hit-flame", flame, secs=8)

    def flash():
        b.teleport(exact_x(89.3), D5)
        pt.wait_js(b, f"{S}.world.story.flashOf[1].at - {S}.time.now < 900", 9)
    clip(b, "flash-pose", flash, secs=3.5)
    print("errors:", b.errors[-3:])
finally:
    b.close()
