"""The vacuum by the cabin being cleaned (the user, 2026-12-13, finding 2), real keys: its place (r11-vacuum.png, the game's
full view, before her and as she comes out), then: into the cabin and out (E), standing, then walking each way past it; and
running at it from both sides, where it still darts."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
V = f"{S}.world.movers.find(m => m.def?.id === 'haz_vacuum_9')"
b = pt.Browser(stepped=True)
st = lambda: b.eval(f"(v => ({{ state: v.state, armed: v.armed, vx: Math.round(v.sprite.x), her: Math.round({S}.player.x), mode: {S}.mode, route: {S}.route, hit: {S}.lastMishap?.id ?? null }}))({V})")
try:
    shots = []
    for way in ("right", "left"):
        b.open("?reset&play&at=gangway&did=photo", start=None)
        b.wait(0.6)
        # (Come from forward, over it as it darts, as she does in play: on foot to its reach, a jump, then the door.)
        b.teleport(6950, floor_y(9)); b.wait(0.4)
        b.eval(f"{S}.safeUntil = 0; {S}.lastMishap = null")
        b.key("right", True)
        for _ in range(120):
            b.advance(1 / 60, draw=False)
            k = st()
            if k["state"] == "wait":
                b.key("space", True)
            if k["her"] >= 7184:
                break
        b.key("space", False); b.key("right", False); b.wait(1.0)
        print("over it, at the door", st())
        b.tap("e"); b.wait(1.5)
        inside = st()
        b.wait(2.5)
        b.tap("e"); b.wait(1.2)
        out = st()
        shots.append(walk.snap(b))
        b.wait(2.0)
        stood = st()
        b.key(way, True)
        seen = set()
        for _ in range(14):
            b.advance(0.05, draw=False); seen.add(st()["state"])
        b.key(way, False)
        print("out and", way, "| inside", inside, "\n   out", out, "\n   stood 2 s", stood, "\n   walked", st(), seen)
    for x, way in ((6900, "right"), (7420, "left")):
        b.open("?reset&play&at=gangway&did=photo", start=None)
        b.wait(0.6)
        b.teleport(x, floor_y(9)); b.wait(1.6)
        b.eval(f"{S}.safeUntil = 0; {S}.lastMishap = null")
        b.key(way, True)
        seen = []
        for _ in range(60):
            b.advance(0.05, draw=False)
            k = st()
            if not seen or seen[-1][0] != k["state"]:
                seen.append((k["state"], k["vx"], k["her"], k["hit"]))
            if k["hit"]:
                break
        b.key(way, False)
        print("running", way, seen, st()["hit"])
    s = Image.new("RGB", (960, 270))
    s.paste(shots[0], (0, 0)); s.paste(shots[1], (480, 0))
    s.resize((1920, 540), Image.NEAREST).save(OUT / "r11-vacuum.png")
    shots[0].crop((150, 60, 330, 190)).resize((1080, 780), Image.NEAREST).save(OUT / "r11-vacuum-close.png")
finally:
    b.close()
