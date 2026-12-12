"""Item 7: the officer measuring, recorded in the running game (stepped, every 0.1 s, the camera held on her stretch, her
and Bumbusik in it as they are): r7-play.gif, r7-play-sheet.png, and her state each moment printed.

    python docs/part-11-round-3/deck9/r7_play.py [seconds] [every tenths] [centre m]"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
SECS = float(sys.argv[1]) if len(sys.argv) > 1 else 16
EVERY = int(sys.argv[2]) if len(sys.argv) > 2 else 1          # a picture every this many tenths
CENTRE = float(sys.argv[3]) if len(sys.argv) > 3 else 59.0
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_officer_9')"
b = pt.Browser(stepped=True)
frames = []
reads = []
try:
    b.open("?reset&play&at=officer9&cards=all", start=None)
    b.wait(0.5)
    print("errors:", b.eval("(window.__errors || []).slice(0, 5)"))
    b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.cameras.main.stopFollow(); s.cameras.main.centerOn({X(CENTRE)}, {D9 - 60}); }})()")
    last = None
    for n in range(int(SECS * 10)):
        b.advance(0.1, draw=False)
        st = b.eval(f"(q => q ? q.state() : null)({K})")
        if st and st["phase"] != last:
            print(round(n / 10, 1), st["phase"], "x", round(st["x"], 1), "m", round((st["x"] - 480) / 48, 2), "dir", st["dir"], "hook", st["hook"])
            last = st["phase"]
        if n % EVERY == 0:
            frames.append(walk.snap(b).crop((0, 60, 480, 210)))
        if st and st['phase'] == 'read' and not any(r[0] == st['dir'] for r in reads):
            mid = (st['hook'] + st['exit']['x']) / 2
            b.eval(f"{S}.cameras.main.centerOn({mid}, {D9 - 60})")
            reads.append((st['dir'], walk.snap(b)))
            b.eval(f"{S}.cameras.main.centerOn({X(CENTRE)}, {D9 - 60})")
finally:
    b.close()
for d, im in reads:
    im.save(OUT / f"r7-play-read{'-aft' if d < 0 else '-fwd'}.png")
big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
big[0].save(OUT / "r7-play.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
pick = list(range(0, len(frames), max(1, len(frames) // 12)))[:12]
w, h = frames[0].size
sheet = Image.new("RGB", (3 * (w + 4), 4 * (h + 4)), (20, 20, 28))
for k, i in enumerate(pick):
    sheet.paste(frames[i], ((k % 3) * (w + 4), (k // 3) * (h + 4)))
sheet.save(OUT / "r7-play-sheet.png")
