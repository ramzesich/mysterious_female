import sys, io, base64, os
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = os.path.dirname(os.path.abspath(__file__)); S = "window.__ship"
src = os.path.join(OUT, "..", "3-pro.png")
im = Image.open(src).convert("RGBA"); im = im.crop(im.getbbox()); buf = io.BytesIO(); im.save(buf, "PNG")
b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
b = P.Browser(stepped=True, closeups=True)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
try:
    b.open("?reset&play&at=store4&cards=all"); b.wait(1.0)
    b.eval(f"window.__tx = false; {S}.textures.once('addtexture-snack-d', () => window.__tx = true); {S}.textures.addBase64('snack-d', '{b64}')")
    b.wait_for("window.__tx", timeout=10)
    b.eval(f"{S}.world.showCloseup('__BASE', null, {{ texture: 'snack-d' }}); window.__pic = {S}.uiLayer.list[{S}.uiLayer.list.length - 1]; window.__pic.setScale(1)")
    b.advance(0.6)
    shot = snap(); print(shot.size, b.errors)
    if shot.width > 960: shot = shot.resize((shot.width // 2, shot.height // 2), Image.NEAREST)
    shot.save(os.path.join(OUT, "d-in-game.png"))
finally:
    b.close()
