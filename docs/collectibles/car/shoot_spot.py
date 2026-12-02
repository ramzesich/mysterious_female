"""A thing to find's spot in the game, with and without its picture: shoot_spot.py OUT THING_ID QUERY"""
import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT, TID, Q = sys.argv[1], sys.argv[2], sys.argv[3]; S = "window.__ship"
b = P.Browser(stepped=True)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",",1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
try:
    b.open(Q, start=None); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    T = f"{S}.world.things.find(t => t.id === '{TID}')"
    t = json.loads(b.eval(f"JSON.stringify((t => ({{x: t.x, y: t.y, route: t.route}}))({T}))"))
    b.teleport(t["x"] - 90, t["y"], t["route"] or "inside"); b.wait(1.5)
    box = json.loads(b.eval(f"JSON.stringify((r => [r.x, r.y, r.width, r.height])({T}.pick.getBounds()))"))
    cam = json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    snap().save(os.path.join(OUT, "spot-with.png"))
    b.eval(f"{T}.pick.setVisible(false)"); b.wait(0.1)
    snap().save(os.path.join(OUT, "spot-bare.png"))
    json.dump({"box": box, "cam": cam, "thing": t, "view": [box[0] - cam[0], box[1] - cam[1]]}, open(os.path.join(OUT, "spot.json"), "w"))
    print(box, cam, "errors", b.errors)
finally:
    b.close()
