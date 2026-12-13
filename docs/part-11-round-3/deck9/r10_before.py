"""The honeymooners' picture as it is before its remake (the user, 2026-12-13), in the running game with real keys: E from
forward of them, from aft, and between them; r10-before-<case>.gif and its strip, the game's px twice."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
b = pt.Browser(stepped=True)
try:
    for name, m, key in (("fwd", 133.9, "right"), ("aft", 136.9, "left"), ("between", 135.4, "left")):
        b.open("?reset&play&at=gangway&did=housekeeping", start=None)
        b.wait(0.6)
        b.teleport(X(m), floor_y(9))
        b.tap(key, 0.03)
        b.wait(0.8)
        print(name, "her", b.eval(f"{S}.player.x"), "them", b.eval(f"[{S}.world.people.byId.npc_bride.x, {S}.world.people.byId.npc_groom.x]"))
        b.tap("e")
        fr = []
        for i in range(90):
            b.advance(0.1, draw=False)
            fr.append(walk.snap(b).crop((100, 40, 400, 190)))
            if b.eval(f"!!{S}.viewing"):
                b.tap("e")
            if i > 20 and b.eval(f"{S}.mode") == "play":
                break
        big = [f.resize((600, 300), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in fr]
        big[0].save(OUT / f"r10-before-{name}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
        pick = fr[::4][:20]
        sheet = Image.new("RGB", (4 * 300, (len(pick) + 3) // 4 * 150))
        for i, f in enumerate(pick):
            sheet.paste(f, (i % 4 * 300, i // 4 * 150))
            ImageDraw.Draw(sheet).text((i % 4 * 300 + 3, i // 4 * 150 + 2), f"{i * 0.4:.1f}s", fill="red")
        sheet.save(OUT / f"r10-before-{name}.png")
        print(len(fr) / 10, "s", b.eval(f"{S}.save.flags.includes('photo')"))
finally:
    b.close()
