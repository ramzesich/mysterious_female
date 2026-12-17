"""The link as given, with real keys: ?reset&play&at=aerobics11&cards=all: left past the lamp, caught, back at the lamp; then over the low band and on."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; b = pt.Browser(stepped=True); st = lambda: b.eval(f"{S}.world.movers.find(m => m.def?.id === 'haz_band_11').state()")
def until(f, limit=8):
    for _ in range(int(limit / .02)):
        if f(): return True
        b.wait(.02)
    return False
try:
    b.open("?reset&play&at=aerobics11&cards=all", start=None); b.wait(1.2); print("start", b.eval(f"{S}.player.x / 48 - 10")); walk.snap(b).convert("RGB").resize((960, 540), 0).save(HERE / "aerobics-link.png")
    b.key("left", True); print("caught", until(lambda: b.eval(f"!!{S}.lastMishap"))); b.key("left", False); b.wait(1); until(lambda: b.eval(f"{S}.mode === 'play' && !{S}.respawning && !{S}.isSafe()"), 14); print("back at", b.eval(f"{S}.player.x / 48 - 10"))
    b.eval(f"{S}.lastMishap = null"); b.key("left", True); until(lambda: b.eval(f"{S}.player.x") < 3905); b.key("left", False); until(lambda: st()["high"]); until(lambda: st()["low"]); b.key("left", True); until(lambda: b.eval(f"{S}.player.x") < 3864); b.key("space", True); until(lambda: b.eval(f"{S}.player.x") < 3700, 3); b.key("space", False); b.key("left", False)
    print("over it", b.eval(f"[{S}.player.x / 48 - 10, {S}.lastMishap]"), b.eval("window.__errors || []"))
finally: b.close()
