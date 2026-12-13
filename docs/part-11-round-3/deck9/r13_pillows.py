"""The pillows' delivery to 9245 and its tangerine (the user, 2026-12-13, finding 3), real keys from the link's place: E at the
cart, the walk aft, E at the door; r13-pillows.gif and .png from E on."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True, closeups=True)
try:
    b.open("?reset&play&at=hall9a", start=None)
    b.wait(0.8)
    src = b.eval(f"{S}.world.things.find(t => t.id === 'src_pillows').x")
    b.key("right", True)
    for _ in range(200):
        b.advance(1 / 60, draw=False)
        if b.eval(f"{S}.player.x") >= src - 16: break
    b.key("right", False); b.wait(0.3); b.tap("e"); b.wait(0.6)
    print("carries", b.eval(f"{S}.world.carry?.kind"), "tangerines", b.eval(f"{S}.save.tangerines"))
    door = b.eval(f"{S}.world.things.find(t => t.id === 'dlv_pillows').x")
    b.teleport(door - 120, 848); b.wait(0.3)
    b.key("right", True)
    for _ in range(200):
        b.advance(1 / 60, draw=False)
        if b.eval(f"{S}.player.x") >= door - 10: break
    b.key("right", False); b.wait(1.0)
    if b.eval(f"!!{S}.world.carryBox.fallen"):
        b.tap("e"); b.wait(1.4)                 # (the top one slid off as she stopped: put back)
    print("carries at the door", b.eval(f"{S}.world.carry?.kind"), b.eval(f"!!{S}.world.carryBox.fallen"))
    b.tap("e")
    fr = []
    for i in range(50):
        b.advance(0.1 - 1 / 60, draw=False)
        fr.append(walk.snap(b))
    print("tangerines", b.eval(f"{S}.save.tangerines"), b.eval(f"{S}.save.collected"), b.eval(f"{S}.mode"), "total", b.eval(f"{S}.world.data.finale.totals"))
    big = [f.resize((960, 540), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in fr]
    big[0].save(OUT / "r13-pillows.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    s = Image.new("RGB", (4 * 400, 2 * 300))
    for k, i in enumerate((2, 12, 16, 18, 20, 21, 23, 27)):
        s.paste(fr[i].crop((140, 40, 340, 190)).resize((400, 300), Image.NEAREST), (k % 4 * 400, k // 4 * 300))
    s.save(OUT / "r13-pillows.png")
finally:
    b.close()
