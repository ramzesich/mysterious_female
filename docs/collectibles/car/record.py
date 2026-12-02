"""A thing to find in the game, recorded with its glint: record.py OUT THING_ID QUERY NAME"""
import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import numpy as np
import playtest as P
OUT, TID, Q, NAME = sys.argv[1:5]; S = "window.__ship"
b = P.Browser(stepped=True)
frames = []
try:
    b.open(Q, start=None); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    T = f"{S}.world.things.find(t => t.id === '{TID}')"
    t = json.loads(b.eval(f"JSON.stringify((t => ({{x: t.x, y: t.y, route: t.route}}))({T}))"))
    b.teleport(t["x"] - 90, t["y"], t["route"] or "inside"); b.wait(1.5)
    for i in range(45):
        b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
        b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
        im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",",1)[1]))).convert("RGB")
        frames.append(im.resize((im.width // 2, im.height // 2), Image.NEAREST))
        b.wait(0.1 - 1/60)
    cam = json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    box = json.loads(b.eval(f"JSON.stringify((r => [r.x, r.y, r.width, r.height])({T}.pick.getBounds()))"))
    print("cam", cam, "box", box, "errors", b.errors)
finally:
    b.close()
bx, by = box[0] - cam[0], box[1] - cam[1]
crops = [f.crop((int(bx) - 50, int(by) - 35, int(bx) + 60, int(by) + 30)).resize((110 * 4, 65 * 4), Image.NEAREST) for f in frames]
crops[0].save(os.path.join(OUT, f"{NAME}-shelf.gif"), save_all=True, append_images=crops[1:], duration=100, loop=0)
full = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
full[0].save(os.path.join(OUT, f"{NAME}-view.gif"), save_all=True, append_images=full[1:], duration=100, loop=0)
med = np.median(np.stack([np.array(c).astype(int) for c in crops]), 0)
best = max(range(len(crops)), key=lambda i: int((np.abs(np.array(crops[i]).astype(int) - med).sum(2) > 30).sum()))
crops[best].save(os.path.join(OUT, f"{NAME}-still.png")); full[best].save(os.path.join(OUT, f"{NAME}-view-still.png"))
