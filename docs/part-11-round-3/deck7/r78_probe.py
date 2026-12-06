"""Row 78 built, a probe (2026-12-06): from `tarp7`, wait until the tarp's flap is out, run aft into it; the hit, its
scenario, the gag's frames as played, her checkpoint after; no errors.

    python docs/part-11-round-3/deck7/r78_probe.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
from playtest import MS, wait, wait_js  # noqa: E402

T = f"{MS}.world.movers.find(m => m.def?.id === 'haz_tarp_7')"


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=tarp7")
        wait(0.4)
        print("tarp:", b.eval(f"JSON.stringify([{T}.def, {T}.state, {T}.edge, {MS}.player.x, {MS}.route])"))
        wait_js(b, f"(t => t.state === 'blow' && t.step({MS}.time.now) >= 3)({T})", 8)
        b.eval(f"{MS}.lastMishap = null")
        pt.hold_until(b, ["right"], lambda st: b.eval(f"{T}.state") == "gag" or b.eval(f"{MS}.player.x") > b.eval(f"{T}.def.x"), 4)
        print("after run:", b.eval(f"JSON.stringify([{T}.state, {T}.key, {T}.start, {MS}.player.x, {MS}.lastMishap, {MS}.mode])"))
        frames = []
        for _ in range(40):
            wait(0.1)
            frames.append(b.eval(f"{T}.gag.visible ? {T}.gag.frame.name : '-'"))
        print("gag frames:", frames)
        wait(1.5)
        print("end:", b.eval(f"JSON.stringify([{T}.state, {T}.pic.frame.name, {MS}.mode, {MS}.player.visible, {MS}.player.x])"))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
