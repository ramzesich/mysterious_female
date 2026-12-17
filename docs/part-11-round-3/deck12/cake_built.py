"""The cake as built: the bubble, the table, the lean, its one hint, its fall, the planner's: cake-built.png."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw, ImageFont
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 20); L = []
b = pt.Browser(stepped=True)
def shot(t, box=(80, 50, 400, 190)): L.append((t, walk.snap(b).convert("RGB").crop(box)))
try:
    b.open("?reset&play&at=cagneys&did=bb1,bb5,engineer,horn,lady,cake_asked&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1)
    b.eval("window.__skipHints = false; 1"); pl = b.eval(f"{W}.people.byId.npc_planner.x"); src = b.eval(f"{W}.things.find(t => t.id === 'src_cake').x")
    b.teleport(pl + 40, 416); pt.wait(0.6); shot("1  The planner asks: the cake itself")
    b.teleport(src + 14, 416); b.hold("left", 0.05); pt.wait(0.6); shot("2  On its table"); b.tap("e"); pt.wait(0.4); shot("3  In her hands, the table empty")
    b.teleport(pt.exact_x(140), 416); b.eval(f"{W}.carryBox.lean = 0; 1"); b.key("left", True)
    pt.wait_js(b, f"!!{W}.hintShown", 8); pt.wait(0.5); shot("4  Its one hint, at the first lean", (0, 0, 480, 270)); b.key("left", False); b.tap("esc" if "esc" in getattr(pt, "KEYS", {}) else "escape"); pt.wait(0.8)
    b.key("left", True); pt.wait_js(b, f"{W}.carryBox.lean > 0.93", 9); shot("5  Held too long: about to go over")
    pt.wait_js(b, f"!{W}.carry", 4); pt.wait(0.3); shot("6  Over it goes"); b.key("left", False); pt.wait(1.5)
    b.eval(f"{W}.carryBox.take('cake'); 1"); b.teleport(pl + 34, 416); pt.wait(0.5); b.tap("e"); pt.wait(0.8); shot("7  The planner has it"); pt.wait(6.0); shot("8  Into the chapel with it")
    print(b.errors[:2])
finally: b.close()
W2, H2 = 640, 280; o = Image.new("RGB", (2 * (W2 + 8) - 8, -(-len(L) // 2) * (H2 + 36)), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(L):
    x, y = i % 2 * (W2 + 8), i // 2 * (H2 + 36); d.text((x + 4, y + 6), t, fill="black", font=F)
    if im.width == 480: im = im.crop((0, 30, 480, 240))
    o.paste(im.resize((W2, H2), 0), (x, y + 32))
o.save(HERE / "cake-built.png"); print(o.size)
