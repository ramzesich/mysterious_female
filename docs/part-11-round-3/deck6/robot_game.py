"""The robots' row in the running game: deck 6's sets off toward her as she comes into its corridor, she runs into it
(the bounce, 10f), she hops onto it and rides; deck 9's run into.
    python docs/part-11-round-3/deck6/robot_game.py seek|bump|hop|bump9
-> robot-<case>.gif (the game's whole view, 10 a second) and a line per second"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, D9, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "seek"
    rid = "haz_robot_9" if case == "bump9" else "haz_robot"
    R = f"{S}.world.robots.find(r => r.def.id === '{rid}')"
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        if case == "seek":
            # (From the cafe's glass door, aft, out of its corridor; then in, walking forward.)
            b.eval(f"{S}.spawnAt({{x: {walk.x_of(62)}, y: {D6}, route: 'inside'}})")
        elif case == "bump9":
            b.eval(f"{S}.spawnAt({{x: {walk.x_of(44)}, y: {D9}, route: 'inside'}})")
        else:
            b.eval(f"{S}.spawnAt({{x: {walk.x_of(40)}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        print("start", b.eval(f"(r => [Math.round(r.x), r.dir, Math.round(r.x0), Math.round(r.x1), r.corridor && [Math.round(r.corridor.lo), Math.round(r.corridor.hi)]])({R})"))
        if case == "seek":
            wait(2.0)
            print("out of its corridor, 2 s:", b.eval(f"Math.round({R}.x)"))
        if case in ("bump", "hop"):
            b.eval(f"(r => {{ r.x = {walk.x_of(32)}; r.dir = 1; r.sprite.x = r.zone.x = r.x; r.zone.body.updateFromGameObject(); }})({R})")
        if case == "bump9":
            b.eval(f"(r => {{ r.x = {walk.x_of(38)}; r.dir = 1; r.sprite.x = r.zone.x = r.x; r.zone.body.updateFromGameObject(); }})({R})")
        b.key("left", True)
        held = True
        for i in range(90):
            if case == "hop" and held and b.eval(f"{S}.player.x - {R}.x") < 75:
                b.key("space", True)
                for _ in range(12):
                    b.advance(1 / 60, draw=False)
                    if held and abs(b.eval(f"{S}.player.x - {R}.x")) < 10:
                        b.key("left", False); held = False
                b.key("space", False)
            if case == "hop" and held and abs(b.eval(f"{S}.player.x - {R}.x")) < 10:
                b.key("left", False); held = False
            if held and b.eval(f"{S}.mode") != "play":
                b.key("left", False); held = False
            for _ in range(3 if case == "hop" else 1):
                b.advance(0.1 / (3 if case == "hop" else 1), draw=False)
                if case == "hop" and held and abs(b.eval(f"{S}.player.x - {R}.x")) < 10:
                    b.key("left", False); held = False
            frames.append(walk.snap(b))
            if i % 10 == 0:
                print(i / 10, b.eval(f"(r => [Math.round({S}.player.x), Math.round({S}.player.y), {S}.mode, Math.round(r.x), r.dir, ({S}.lastMishap || {{}}).id || ''])({R})"))
        if held:
            b.key("left", False)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"robot-{case}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    print(OUT / f"robot-{case}.gif")


if __name__ == "__main__":
    main()
