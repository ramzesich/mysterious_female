import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image, ImageDraw
import playtest as P
OUT = sys.argv[1]; S = "window.__ship"
b = P.Browser(stepped=True)
try:
    b.open("?play&at=deck4&cards=all", start=None); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    T = f"{S}.world.things.find(t => t.id === 'keep_feather')"
    t = json.loads(b.eval(f"JSON.stringify((t => ({{x: t.x, y: t.y, route: t.route}}))({T}))"))
    b.teleport(t["x"] - 90, t["y"], t["route"] or "inside"); b.wait(1.5)
    box = json.loads(b.eval(f"JSON.stringify((r => [r.x, r.y, r.width, r.height])({T}.pick.getBounds()))"))
    cam = json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    if b.taken: b.advance(1/60, draw=True)
    b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",",1)[1]))).convert("RGB")
    im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    im.save(os.path.join(OUT, "shelf-view.png"))
    json.dump({"box": box, "cam": cam, "thing": t}, open(os.path.join(OUT, "shelf-view.json"), "w"))
    print(box, cam, "errors", b.errors)
finally:
    b.close()
