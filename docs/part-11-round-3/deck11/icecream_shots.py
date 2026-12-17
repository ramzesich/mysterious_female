"""The ice cream's new order in the running game (the user, 2026-12-17): icecream-order.png."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 22); b = pt.Browser(stepped=True); OUT = []
def shot(t): i = walk.snap(b).convert("RGB").crop((0, 40, 480, 250)).resize((960, 420), 0); d = ImageDraw.Draw(i); d.rectangle((0, 0, d.textlength(t, font=F) + 14, 30), fill="white"); d.text((7, 3), t, fill="black", font=F); OUT.append(i)
try:
    b.open("?play&at=icecream&did=bb5&cards=all", start=None); pt.wait(1.2)
    X, Y, H = b.eval(f"(L => [L.machineX, L.y, {W}.people.byId.npc_husband.x])({W}.story.L)"); b.teleport(X - 14, Y); pt.wait(0.5); b.tap("e"); pt.wait(0.5); shot("1  Empty: E, and it shows the mix can")
    b.teleport(H - 34, Y); pt.wait(0.4); b.tap("e"); pt.wait(0.25); print(b.eval(f"(h => [h.sprite.anims.currentAnim?.key, h.state, h.sprite.anims.isPlaying, Object.keys(h.meta.anims)])({W}.people.byId.npc_husband)"), b.state()); pt.wait(0.3); shot("2  E at him, hands empty: he waves")
    b.eval(f"{W}.carryBox.take('canister'); 1"); b.teleport(X - 14, Y); pt.wait(0.4); b.tap("e"); pt.wait(0.9); shot("3  She pours it in, once"); pt.wait(1.8)
    b.eval(f"{W}.carryBox.take('cone'); 1"); b.teleport(X - 70, Y); b.tap("left", 0.05); pt.wait(0.4); shot("4  A cone in her hands"); b.tap("e"); pt.wait(0.25); shot("5  E with nothing near: down it goes"); pt.wait(0.45); shot("6  On the floor")
    b.eval(f"{W}.carryBox.take('cone'); 1"); b.teleport(H - 30, Y); pt.wait(0.4); b.tap("e"); pt.wait(3); pt.wait_js(b, f"{S}.mode === 'play'", 20); pt.wait(0.6); shot("7  Fed: his bubble is gone")
    b.open("?play&at=icecream&did=bb5&cards=all", start=None); pt.wait(1.2)
    for m in (203.0, 188.0, 171.0):
        for _ in range(4):
            r = pt.walk_to(b, 11, m, limit=20); print("walk to", m, repr(r), round(b.state()["x"] / 48 - 10, 1), b.eval(f"{S}.lastMishap?.id"))
            if not r: break
            pt.wait(3)
finally:
    b.close()
o = Image.new("RGB", (968 * 2, 428 * 4), "white"); [o.paste(i, (k % 2 * 968, k // 2 * 428)) for k, i in enumerate(OUT)]; o.save(HERE / "icecream-order.png")
