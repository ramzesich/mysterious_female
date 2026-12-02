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
    b.open("?reset&play&cards=all"); b.wait(1.0)
    fl = json.loads(b.eval(f"JSON.stringify({S}.world.data.flashes)")); print(fl)
    for i, f in enumerate(fl):
        mid = (f["x0"] + f["x1"]) / 2
        b.teleport(mid - 40, f["y"], "inside"); b.wait(1.5)
        b.wait_for(f"{ST}.flashOf && {ST}.flashOf[{i}].at - {S}.time.now < 300", timeout=15)
        snap().save(f"{OUT}/f{i}-tell.png")
        b.wait_for(f"{ST}.flashOf[{i}].at - {S}.time.now > 3000", timeout=5)
        snap().save(f"{OUT}/f{i}-flash.png")
        b.advance(0.15); snap().save(f"{OUT}/f{i}-after.png")
        b.advance(0.5); snap().save(f"{OUT}/f{i}-pose.png")
    print("errors", b.errors)
finally:
    b.close()
