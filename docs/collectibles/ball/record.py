"""The dog's owner tosses her his rattle ball, recorded in the game: record.py OUT"""
import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = sys.argv[1]; S = "window.__ship"; F = f"{S}.world.movers.find(m => m.def?.id === 'haz_dog_4')"
b = P.Browser(stepped=True, closeups=True)
frames = []
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
try:
    b.open("?reset&play&cards=all"); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    x, y = b.eval(f"{F}.def.x"), b.eval(f"{F}.def.y")
    b.eval(f"(f => {{ f.go('sit', 0); f.dog.x = f.def.x + 60; }})({F})")
    b.teleport(x - 70, y); b.wait(1.2)
    b.eval(f"{S}.player.setFlipX(false); {F}.toss()")
    for i in range(48):
        frames.append(snap()); b.advance(3/60)
    for i in range(40):
        if b.eval(f"!!{S}.viewing"): break
        b.advance(3/60)
    b.advance(0.6); close = snap()
    cam = json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    print("owner", x, y, "cam", cam, "viewing", b.eval(f"!!{S}.viewing"), "errors", b.errors)
finally:
    b.close()
ox, oy = x - cam[0], y - cam[1]
crops = [f.crop((int(ox) - 110, int(oy) - 80, int(ox) + 30, int(oy) + 6)).resize((140 * 4, 86 * 4), Image.NEAREST) for f in frames]
crops[0].save(os.path.join(OUT, "ingame-toss.gif"), save_all=True, append_images=crops[1:], duration=50, loop=0)
row = Image.new("RGB", (140 * 3 * 4 + 16, 86 * 2 * 4 + 8), (240, 238, 232))
for k, i in enumerate((10, 16, 20, 24, 28, 34)):
    row.paste(crops[i], ((k % 3) * (140 * 4 + 8), (k // 3) * (86 * 4 + 8)))
row.save(os.path.join(OUT, "ingame-toss-frames.png"))
close.save(os.path.join(OUT, "ingame-closeup.png"))
frames[0].save(os.path.join(OUT, "ingame-view.png"))
