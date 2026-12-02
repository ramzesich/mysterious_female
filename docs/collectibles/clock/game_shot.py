import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = os.path.dirname(os.path.abspath(__file__)); S = "window.__ship"
b = P.Browser(stepped=True, closeups=True)
def snap(half=True):
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST) if half else im
try:
    b.open("?reset&play&cards=all", start=None); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    T = f"{S}.world.things.find(t => t.id === 'keep_bookmark')"
    t = json.loads(b.eval(f"JSON.stringify((t => ({{x: t.x, y: t.y, route: t.route}}))({T}))"))
    b.teleport(t["x"] - 40, t["y"], t["route"] or "inside"); b.wait(1.5)
    frames = []
    for i in range(30): frames.append(snap()); b.advance(0.1)
    frames[0].save(os.path.join(OUT, "shelf.png"))
    frames[0].save(os.path.join(OUT, "shelf.gif"), save_all=True, append_images=frames[1:], duration=100, loop=0)
    box = json.loads(b.eval(f"JSON.stringify((r => [r.x, r.y, r.width, r.height])({T}.pick.getBounds()))"))
    cam = json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    json.dump({"box": box, "cam": cam}, open(os.path.join(OUT, "shelf.json"), "w"))
    b.teleport(t["x"], t["y"], t["route"] or "inside"); b.wait(0.5)
    b.tap("e"); b.advance(1.2)
    snap(half=False).save(os.path.join(OUT, "closeup.png"))
    print(box, cam, "viewing", b.eval(f"{S}.viewing"), "errors", b.errors)
finally:
    b.close()
