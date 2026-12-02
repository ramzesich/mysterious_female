import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = sys.argv[1]; S = "window.__ship"
b = P.Browser(stepped=True)
frames = []
try:
    b.open("?play&at=deck4&cards=all", start=None); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    T = f"{S}.world.things.find(t => t.id === 'keep_feather')"
    t = json.loads(b.eval(f"JSON.stringify((t => ({{x: t.x, y: t.y, route: t.route}}))({T}))"))
    b.teleport(t["x"] - 100, t["y"], t["route"] or "inside"); b.wait(1.5)
    # wait for the glint's round to come near, then record 4.5 s at 10 a second
    for i in range(45):
        b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
        b.advance(1/60, draw=True)
        b.wait_for("window.__snap", timeout=10)
        im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",",1)[1]))).convert("RGB")
        frames.append(im.resize((im.width // 2, im.height // 2), Image.NEAREST))
        b.wait(0.1 - 1/60)
    cam = json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    box = json.loads(b.eval(f"JSON.stringify((r => [r.x, r.y, r.width, r.height])({T}.pick.getBounds()))"))
    print("cam", cam, "box", box, "errors", b.errors)
finally:
    b.close()
bx, by = box[0] - cam[0], box[1] - cam[1]
crops = [f.crop((int(bx) - 40, int(by) - 30, int(bx) + 75, int(by) + 45)).resize((115 * 4, 75 * 4), Image.NEAREST) for f in frames]
crops[0].save(os.path.join(OUT, "ingame2-shelf.gif"), save_all=True, append_images=crops[1:], duration=100, loop=0)
full = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
full[0].save(os.path.join(OUT, "ingame2-view.gif"), save_all=True, append_images=full[1:], duration=100, loop=0)
# the frame with the brightest glint, as a still
import numpy as np
def amber(im):
    a = np.array(im).astype(int); return int(((abs(a[...,0]-232)<6)&(abs(a[...,1]-160)<6)&(abs(a[...,2]-32)<6)).sum())
print([amber(c) for c in crops])
best = max(range(len(crops)), key=lambda i: amber(crops[i]))
crops[best].save(os.path.join(OUT, "ingame2-shelf-still.png")); full[best].save(os.path.join(OUT, "ingame2-view-still.png"))
print("best", best)
