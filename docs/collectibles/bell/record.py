"""The gull with Bumbot's owl toy on its promenade light, recorded in the game: its flap (as at her cry), a lob caught, the
owl's fall to the deck, and E's close-up. record.py OUT"""
import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = sys.argv[1]; S = "window.__ship"
G = f"{S}.world.movers.find(m => m.def?.id === 'gull_bell')"; T = f"{S}.world.things.find(t => t.id === 'keep_bell')"
b = P.Browser(stepped=True, closeups=True)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
def cam(): return json.loads(b.eval(f"JSON.stringify([{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
shots = []   # (picture, camera)
try:
    b.open("?reset&play&cards=all"); b.wait(1.0)
    b.eval(f"{S}.scareContact = () => false")
    gx, gy, floor = b.eval(f"{G}.def.x"), b.eval(f"{G}.def.y"), b.eval(f"{G}.def.floor")
    b.teleport(gx - 117, floor, "promenade"); b.wait(1.2)
    b.eval(f"{S}.player.setFlipX(false); {S}.save.tangerines = 3; {S}.refreshHud()")
    shots.append((snap(), cam()))                          # perched
    b.eval(f"{G}.scaredUntil = {S}.time.now + 1200")   # (its flap as her cry sets it off; D would dash her away)
    for i in range(30): shots.append((snap(), cam())); b.advance(2/60)   # its flap at her cry
    b.wait_for(f"{G}.rise === 0", timeout=8); b.advance(0.3)
    b.key("up", True); b.tap("f"); b.key("up", False)
    for i in range(60):
        shots.append((snap(), cam())); b.advance(2/60)
        if b.eval(f"!{G}.fall && !{G}.away && {G}.gone"): break
    for i in range(4): shots.append((snap(), cam())); b.advance(4/60)
    lying = snap(); lcam = cam()
    b.teleport(b.eval(f"{T}.x") - 6, floor, "promenade"); b.advance(0.4)
    b.tap("e")
    for i in range(40):
        if b.eval(f"!!{S}.viewing"): break
        b.advance(3/60)
    b.advance(0.6); close = snap()
    print("gull", gx, gy, floor, "owl at", b.eval(f"[{T}.x, {T}.pick.y]"), "viewing", b.eval(f"!!{S}.viewing"), "errors", b.errors)
finally:
    b.close()
def crop(im, c, k=4):
    ox, oy = gx - c[0], floor - c[1]
    return im.crop((int(ox) - 140, int(oy) - 150, int(ox) + 60, int(oy) + 6)).resize((200 * k, 156 * k), Image.NEAREST)
crops = [crop(im, c) for im, c in shots]
crops[0].save(os.path.join(OUT, "ingame-catch.gif"), save_all=True, append_images=crops[1:], duration=60, loop=0)
crops[0].save(os.path.join(OUT, "ingame-perched.png"))
crop(lying, lcam).save(os.path.join(OUT, "ingame-lying.png"))
n = len(crops); pick = [0, 4, 8, 31 + 4, 31 + 10, n - 12, n - 8, n - 5]
sheet = Image.new("RGB", (4 * (800 + 8), 2 * (624 + 8)), (240, 238, 232))
for k, i in enumerate(pick):
    sheet.paste(crops[min(i, n - 1)], ((k % 4) * 808, (k // 4) * 632))
sheet.save(os.path.join(OUT, "ingame-frames.png"))
close.save(os.path.join(OUT, "ingame-closeup.png")); shots[0][0].save(os.path.join(OUT, "ingame-view.png"))
print("frames", n)
