import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = os.path.dirname(os.path.abspath(__file__)); S = "window.__ship"; ST = f"{S}.world.story"
look = sys.argv[1]
b = P.Browser(stepped=True, closeups=True)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
try:
    b.open(f"?reset&play&cards=all&flash={look}"); b.wait(1.0)
    fl = json.loads(b.eval(f"JSON.stringify({S}.world.data.flashes)"))
    for i, f in enumerate(fl):
        mid = (f["x0"] + f["x1"]) / 2
        b.teleport(mid - 30, f["y"], "inside"); b.wait(1.5)
        b.wait_for(f"{ST}.flashOf && {ST}.flashOf[{i}].at - {S}.time.now < 350", timeout=15)
        fr = [snap()]
        b.wait_for(f"{ST}.flashOf[{i}].at - {S}.time.now > 3000", timeout=5)
        for j in range(8): fr.append(snap()); b.advance(1/30)
        fr[0].save(f"{OUT}/{look}-f{i}.gif", save_all=True, append_images=fr[1:] + [fr[-1]] * 6, duration=[300] + [70] * 8 + [70] * 6, loop=0)
        S2 = Image.new("RGB", (5 * 482, 272), (30, 30, 30))
        for k, j in enumerate([0, 1, 2, 4, 7]): S2.paste(fr[j], (k * 482, 0))
        S2.save(f"{OUT}/{look}-f{i}-strip.png")
    print("errors", b.errors)
finally:
    b.close()
