"""Deck 6 from the fog machine forward to the deck's end, run with real keys (the Design session, 2026-12-02).
Reads the game only; nothing in the repo is written. Run from the repo:
    python docs/part-11-round-3/deck6-forward/run_forward.py
What it gives: the seconds from 117.5 m (just forward of the fog's puff) to the forward end, every door she opens with
E, the robot hopped, and anything that happens to her; a frame every second as one sheet."""
import sys
import pathlib

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt                     # noqa: E402
from playtest import exact_x, floor_y     # noqa: E402
import walk as W                          # noqa: E402
from PIL import Image, ImageDraw          # noqa: E402

S = "window.__ship"
OUT = pt.OUT / "walk"
OUT.mkdir(parents=True, exist_ok=True)
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=fill6&did=bb1,lunch", start=None)
    b.wait(1.0)
    s = pt.her(b)
    print(f"the link puts her at deck 6, {s['m']} m")
    b.teleport(exact_x(117.5), floor_y(6))
    b.wait(0.5)
    print("moved by hand to 117.5 m (forward of the fog's puff); the robot at", round((b.eval(f"{S}.world.robots[0].x") - 480) / 48, 1), "m")
    t0, log, frames, last, due = b.now(), [], [], {}, [0.0]

    def each(b, s):
        global last
        t = b.now() - t0
        ch = {k: s[k] for k in ("mode", "hit", "door", "bubble") if s[k] != last.get(k)}
        if ch:
            log.append(f"{t:6.2f} s  {s['m']:6.1f} m  " + "  ".join(f"{k}: {v}" for k, v in ch.items()))
        last = s
        if t >= due[0]:
            due[0] += 1.0
            frames.append((t, s, W.snap(b)))

    why = pt.walk_to(b, 6, 23.6, each=each, limit=120, live_hops=[(f"{S}.world.robots[0].x", 56)])
    end = pt.her(b)
    t = b.now() - t0
    log.append(f"{t:6.2f} s  {end['m']:6.1f} m  " + (f"STOPPED: {why}" if why else "there"))
    print("\n".join(log))
    print(f"{t:.1f} s for {117.5 - end['m']:.1f} m: {(117.5 - end['m']) / t:.2f} m a second on the whole")
    cols = 6
    cw, chh = 240, 135
    sheet = Image.new("RGB", (cols * cw, ((len(frames) + cols - 1) // cols) * (chh + 11)), (20, 20, 28))
    d = ImageDraw.Draw(sheet)
    for i, (tt, st, img) in enumerate(frames):
        x, y = (i % cols) * cw, (i // cols) * (chh + 11)
        sheet.paste(img.resize((cw, chh), Image.NEAREST), (x, y))
        d.text((x + 2, y + chh), f"{tt:4.1f}s {st['m']:.1f}m", fill=(255, 255, 0))
    sheet.save(OUT / "d6fwd-run-1202.png")
    print(OUT / "d6fwd-run-1202.png", len(frames), "frames")
    if b.errors:
        print("errors:", b.errors[-3:])
finally:
    b.close()
