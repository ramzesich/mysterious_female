"""The user's three findings mended, in the game: the gull behind the open door, the table and chairs without specks, the middle fan at the screen.
sb-fix-closed.png, sb-fix-open.png, sb-fix-open.gif.    python docs/part-11-round-3/deck11/sb_fix.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
G = f"{S}.world.foodGulls.gull_go"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=bar11&did=bb5", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(209.2)}, y: {floor_y(11)}, route: 'inside'}})")
    b.wait(1.0)
    b.key("right", True); b.wait(0.4); b.key("right", False); b.wait(0.1)
    b.tap("e"); b.wait(0.5)
    walk.snap(b).resize((1440, 810), 0).save(OUT / "sb-fix-closed.png")
    print("gull on its rail, depth", b.eval(f"{G}.birds[0].sprite.depth"), b.eval(f"{G}.state"))
    b.open("?play&at=bar11&did=bb5&regions=1,2,3,4,5,6,7,8", start=None)
    b.wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {X(204.6)}, y: {floor_y(11)}, route: 'inside'}})")
    b.wait(1.2)
    pics = []
    for k in range(40):
        pics.append(walk.snap(b)); b.wait(0.1 - 1 / 60)
    pics[0].resize((1440, 810), 0).save(OUT / "sb-fix-open.png")
    big = [p.crop((60, 36, 470, 170)).resize((1230, 402), 0) for p in pics]
    big[0].save(OUT / "sb-fix-open.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    big[17].save(OUT / "sb-fix-open-up.png")
    # The gull up for her cone: over everything again, and back behind the door.
    b.eval(f"{S}.spawnAt({{x: {X(214)}, y: {floor_y(11)}, route: 'inside'}})"); b.wait(0.5)
    b.eval(f"{G}.pounce({X(213)})")
    seen = set()
    for k in range(60):
        b.wait(0.1); seen.add((b.eval(f"{G}.state"), b.eval(f"{G}.birds[0].sprite.frame.name"), round(b.eval(f"{G}.birds[0].sprite.depth"), 2)))
    print(sorted(seen)); print("errors:", b.eval("window.__errors || []"))
finally:
    b.close()
