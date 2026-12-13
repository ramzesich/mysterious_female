"""The cleaned cabin as built (the user, 2026-12-13), real keys from the link's place: in at its door, to the chest, E: her
clock. r12-play.png: the game's full view as she comes in, and at the chest."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
V = f"{S}.world.movers.find(m => m.def?.id === 'haz_vacuum_9')"
b = pt.Browser(stepped=True, closeups=True)
try:
    b.open("?play&at=honeymoon9", start=None); b.wait(0.8); b.key("right", True)
    for _ in range(300):
        b.advance(1 / 60, draw=False)
        if b.eval(f"{V}.state") == "wait": b.key("space", True)
        if b.eval(f"{S}.player.x") >= 7184: break
    b.key("space", False); b.key("right", False); b.wait(0.8)
    b.tap("e"); b.wait(1.5)
    a = walk.snap(b)
    b.key("left", True); b.wait(0.28); b.key("left", False); b.wait(1.2)
    c = walk.snap(b)
    print("her", b.eval(f"[{S}.route, {S}.player.x - 7130]"), "clock", b.eval(f"(t => t && [t.x - 7130, t.items.map(i => [i.x - 7130, 848 - i.y])])({S}.world.things.find(t => t.id === 'keep_bookmark'))"))
    b.tap("e"); b.wait(1.5)
    d = walk.snap(b)
    b.tap("e"); b.wait(0.8)
    print("keeps", b.eval(f"{S}.save.keeps"), "errors", b.eval("window.__errors || []"))
    b.key("left", True); b.wait(0.8); b.key("left", False)
    print("as far left as she goes", b.eval(f"{S}.player.x - 7130"))
    s = Image.new("RGB", (1440, 270))
    for i, f in enumerate((a, c, d)):
        s.paste(f, (480 * i, 0))
    s.save(OUT / "r12-play.png")
    a.crop((130, 40, 310, 190)).resize((1080, 900), Image.NEAREST).save(OUT / "r12-play-close.png")
finally:
    b.close()
