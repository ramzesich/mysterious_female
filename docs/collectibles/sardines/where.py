"""Where 7, Bumbot's tin of sardines (his flamingo since 2026-12-02), is in the game: the Sushi Bar on deck 12, the chef's trade by E, the close-up, and
the tin set on his glass case after a throw. where.py OUT"""
import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = sys.argv[1]; S = "window.__ship"; C = f"{S}.world.people.byId['amb_sushi_chef']"
b = P.Browser(stepped=True, closeups=True)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
def cam(): return json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
try:
    b.open("?reset&play&at=sushi&tangerines=infinite"); b.wait(1.5)
    b.eval(f"{S}.scareContact = () => false")
    print("chef", b.eval(f"!!{C}"), b.eval(f"{C} && [{C}.x, {C}.y]"), "her", b.state()["x"], b.state()["y"])
    view = snap(); vcam = cam(); view.save(os.path.join(OUT, "where-view.png"))
    cx, cy = b.eval(f"{C}.x"), b.eval(f"{C}.y")
    b.teleport(cx - 40, cy); b.advance(0.6)
    trade = []
    b.tap("e")
    for i in range(80):
        if b.eval(f"!!{S}.viewing"): break
        trade.append((snap(), cam())); b.advance(4/60)
    b.advance(0.6); close = snap(); close.save(os.path.join(OUT, "where-closeup.png"))
    # The other way: a lob from 1.3 m caught, and the tin set on his case.
    b.open("?reset&play&at=sushi&tangerines=infinite"); b.wait(1.5)
    b.eval(f"{S}.scareContact = () => false")
    b.teleport(cx - 62, cy); b.advance(0.6)
    b.eval(f"{S}.player.setFlipX(false)")
    b.key("up", True); b.tap("f"); b.key("up", False)
    throw = []
    after = None
    for i in range(160):
        throw.append((snap(), cam())); b.advance(2/60)
        if after is None and b.eval(f"{S}.world.progress.has('sushi_tin')"): after = i
        if after is not None and i > after + 15: break
    b.advance(0.5); oncase = snap(); ocam = cam()
    print("on case:", b.eval(f"{S}.world.progress.has('sushi_tin')"))
    print("errors", b.errors)
finally:
    b.close()
def crop(im, c, k=4):
    ox, oy = cx - c[0], cy - c[1]
    return im.crop((int(ox) - 90, int(oy) - 80, int(ox) + 50, int(oy) + 6)).resize((140 * k, 86 * k), Image.NEAREST)
cr = [crop(im, c) for im, c in trade]
cr[0].save(os.path.join(OUT, "where-trade.gif"), save_all=True, append_images=cr[1:], duration=67, loop=0)
n = len(cr); sel = [int(i * (n - 1) / 7) for i in range(8)]
sheet = Image.new("RGB", (4 * 568, 2 * 352), (240, 238, 232))
for k, i in enumerate(sel): sheet.paste(cr[i], ((k % 4) * 568, (k // 4) * 352))
sheet.save(os.path.join(OUT, "where-trade-frames.png"))
crop(oncase, ocam).save(os.path.join(OUT, "where-on-case.png"))
tc = [crop(im, c) for im, c in throw]
tc[0].save(os.path.join(OUT, "where-throw.gif"), save_all=True, append_images=tc[1:], duration=33, loop=0)
m = len(tc); sel = [int(i * (m - 1) / 7) for i in range(8)]
sheet = Image.new("RGB", (4 * 568, 2 * 352), (240, 238, 232))
for k, i in enumerate(sel): sheet.paste(tc[i], ((k % 4) * 568, (k // 4) * 352))
sheet.save(os.path.join(OUT, "where-throw-frames.png"))
s2 = Image.new("RGB", (6 * 568, 2 * 352), (240, 238, 232))
for k, i in enumerate(range(max(0, after - 9), min(m, after + 3))): s2.paste(tc[i], ((k % 6) * 568, (k // 6) * 352))
s2.save(os.path.join(OUT, "where-setdown-frames.png"))
print("frames", n)
