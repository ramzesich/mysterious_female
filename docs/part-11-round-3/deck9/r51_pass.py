"""Row 51 on deck 9: a hop past the round (tried at successive moments until one gets by) and a dash through it, both
with real keys, recorded. Into %TEMP%/bumbusik-fill/d9/ (walk.OUT)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

walk.OUT = Path(__import__("os").environ["TEMP"]) / "bumbusik-fill" / "d9"
S = "window.__ship"
B = f"{S}.world.movers.find(m => m.def?.id === 'haz_breakfast_9')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=service9", start=None)
    b.wait(1.0)
    b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
    for k in range(12):
        b.wait_for(f"{S}.mode === 'play'", timeout=12)
        b.eval(f"{S}.spawnAt({{x: {X(119.5)}, y: {floor_y(9)}, route: 'inside'}})")
        b.wait(0.3 + 0.7 * k)
        st = b.eval(f"[{B}.state, {B}.dir]")
        why, frames, log = walk.record(b, 9, 131.0, "r51-hop-pass", live_hops=[(f"{B}.cartX", 40)])
        print(k, st, why or "PAST")
        if not why:
            break
    # The dash: run aft, D 70 px short of whichever of the two is nearer.
    b.wait_for(f"{S}.mode === 'play'", timeout=12)
    b.eval(f"{S}.spawnAt({{x: {X(119.5)}, y: {floor_y(9)}, route: 'inside'}})")
    b.wait(0.5)
    # (By deck 9 the dash is hers, and a dash costs a tangerine.)
    b.eval(f"{S}.save.verbs.push('dash'); {S}.save.tangerines = 5")
    from PIL import Image
    cells, hit, dashed = [], None, None
    b.key("right", True)
    for i in range(160):
        b.advance(1 / 20)
        s = pt.her(b)
        near = min(b.eval(f"{B}.cartX"), b.eval(f"{B}.x")) - s["x"]
        if dashed is None and 0 < near < 70:
            b.tap("d")
            dashed = round(s["m"], 2)
        img = walk.snap(b)
        cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        cy = int(s["y"] - cam[1])
        cells.append(img.crop((0, max(0, cy - 110), 480, max(0, cy - 110) + 140)))
        hit = hit or s["hit"]
        if s["m"] > 131:
            break
    b.key("right", False)
    print("dash: D at", dashed, "m; hit:", hit, "; ended at", pt.her(b)["m"], "m")
    big = [c.resize((c.width * 2, c.height * 2), Image.NEAREST) for c in cells]
    big[0].save(walk.OUT / "r51-dash.gif", save_all=True, append_images=big[1:], duration=100, loop=0, disposal=2)
finally:
    b.close()
