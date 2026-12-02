import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = os.path.dirname(os.path.abspath(__file__)); S = "window.__ship"; ST = f"{S}.world.story"
b = P.Browser(stepped=True, closeups=True)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
try:
    b.open("?reset&play&cards=all&flash=B"); b.wait(1.0)
    print("skip", b.eval("window.__skipCloseups"))
    f = json.loads(b.eval(f"JSON.stringify({S}.world.data.flashes[0])"))
    b.teleport((f["x0"] + f["x1"]) / 2, f["y"], "inside"); b.wait(1.5)
    b.wait_for(f"{ST}.flashOf && {ST}.flashOf[0].at - {S}.time.now < 50", timeout=15)
    fr = []
    for i in range(40): fr.append(snap()); b.advance(1/20)
    shown = []
    for k in range(3):
        b.wait_for(f"{ST}.photos && {ST}.photos.length === {8 - k}", timeout=8)
        b.advance(0.5); shown.append((b.eval(f"{ST}.lastPhoto"), snap()))
        b.tap("e"); b.advance(0.8)
        b.eval(f"{ST}.flashOf[0].at = {S}.time.now + 100")
    print("shown", [n for n, _ in shown], "left", b.eval(f"JSON.stringify({ST}.photos)"), "errors", b.errors)
    fr[0].save(f"{OUT}/caught.gif", save_all=True, append_images=fr[1:], duration=50, loop=0)
    for k, (n, im) in enumerate(shown): im.save(f"{OUT}/caught-photo{k}-{n}.png")
finally:
    b.close()
