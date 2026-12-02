"""Deck 6's fill as built: each new hazard met in the running game, with real keys (stepped clock): the cleaner's dust
(her coughing fit, 32), the stool and the cup (25a/25b), the deckhand's water (1), the reader's sheet (4a/4b), the second
popcorn guest's popcorn (1), the people who bounce her (10f); E at the binoculars.
    python docs/part-11-round-3/deck6_fill_hits.py [case ...]
Prints each case's scenario; her coughing fit recorded into docs/part-11-round-3/deck6/b-cough.gif."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S, W = "window.__ship", "window.__ship.world"
X = lambda m: m * 48 + 480  # noqa: E731


def spawn(b, m, route="inside"):
    b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {X(m)}, y: {D6}, route: '{route}'}})")
    wait(0.6)
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null")


def stand_until_hit(b, limit=12.0, rec=None):
    """Until something hits her; with `rec`, her picture recorded from the hit on for 3 s (her gag)."""
    for i in range(int(limit * 20)):
        b.advance(0.05)
        h = pt.her(b)["hit"]
        if h:
            if rec is not None:
                for k in range(60):
                    cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
                    rec.append((walk.snap(b), cam))
                    b.advance(0.05)
            return h
    return pt.her(b)["hit"]


def run_until_hit(b, to_m, limit=8.0):
    s = pt.her(b)
    key = "right" if X(to_m) > s["x"] else "left"
    b.key(key, True)
    try:
        for i in range(int(limit * 60)):
            b.advance(1 / 60)
            h = pt.her(b)
            if h["hit"]:
                return h["hit"], h["m"]
            if (h["x"] - X(to_m)) * (1 if key == "right" else -1) > 0:
                break
    finally:
        b.key(key, False)
    return None, pt.her(b)["m"]


def settle(b):
    b.wait_for(f"{S}.mode === 'play' && !{S}.respawning", timeout=30)
    wait(1.2)


def mover(b, mid):
    return f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"


def case_dust(b):
    spawn(b, 163.4)
    rec = []
    h = stand_until_hit(b, 9, rec)
    print("dust, standing in its way:", h)
    fr = [f.crop((int(X(163.4) - c[0]) - 70, int(D6 - c[1]) - 90, int(X(163.4) - c[0]) + 50, int(D6 - c[1]) + 10))
          .resize((360, 300), Image.NEAREST) for f, c in rec]
    fr[0].save(OUT / "b-cough.gif", save_all=True, append_images=fr[1:], duration=50, loop=0)
    print(OUT / "b-cough.gif")
    settle(b)


def case_stool(b):
    spawn(b, 171.0)
    print("stool, standing in its roll:", stand_until_hit(b, 6))
    settle(b)


def case_cup(b):
    spawn(b, 222.75)
    print("cup, standing in its roll:", stand_until_hit(b, 6))
    settle(b)


def case_water(b):
    spawn(b, 154.6, "promenade")
    print("deckhand's water, run onto from aft:", run_until_hit(b, 147.5))
    settle(b)


def case_sheet(b):
    spawn(b, 175.0, "promenade")
    print("reader's sheet, standing in its slide:", stand_until_hit(b, 14))
    settle(b)


def case_popcorn2(b):
    pc = mover(b, "haz_popcorn2")
    spawn(b, 231.6)
    b.wait_for(f"{pc}.state === 'spilled' || {pc}.state === 'pour'", timeout=40)
    print("second popcorn, run through it:", run_until_hit(b, 237.5))
    settle(b)


def case_bounces(b):
    # (The photographer from forward: aft of him the deck's door at 136.0 m stops her short of him, shut.)
    for name, start, to in (("photographer", 132.6, 137.0), ("model ship's guest", 146.9, 150.0), ("assistant", 181.0, 175.9),
                            ("usher", 211.0, 221.0)):
        spawn(b, start)
        print(name + ":", run_until_hit(b, to, 12))
        settle(b)
    spawn(b, 192.5, "promenade")
    print("power walkers:", run_until_hit(b, 205.0, 12))
    settle(b)


def case_binoculars(b):
    spawn(b, 101.2, "promenade")
    b.eval("window.__skipCloseups = false")
    b.key("e", True)
    b.advance(0.05)
    b.key("e", False)
    wait(1.2)
    print("binoculars, E: viewing", b.eval(f"{S}.viewing"), "pose", pt.her(b)["anim"])
    snap = walk.snap(b)
    snap.resize((960, 540), Image.NEAREST).save(OUT / "b-binoculars-view.png")
    print(OUT / "b-binoculars-view.png")
    b.key("space", True)
    b.advance(0.05)
    b.key("space", False)
    wait(1.0)
    print("closed: viewing", b.eval(f"{S}.viewing"), "mode", pt.her(b)["mode"])


def main():
    cases = sys.argv[1:] or ["dust", "stool", "cup", "water", "sheet", "popcorn2", "bounces", "binoculars"]
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        # (The jogger held at his loop's far end, out of the promenade's cases.)
        b.eval(f"(j => {{ if (j) j.pausedUntil = 1e12; }})({W}.people.list.find(p => p.who === 'jogger'))")
        for c in cases:
            globals()["case_" + c](b)
        print("errors:", b.errors[-5:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
