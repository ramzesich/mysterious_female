"""How often the disc catches her walking through unlooked, each way, with the cake and without; the low hop with the cake over it; the slip's pictures."""
import sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
from PIL import Image
S = "window.__ship"; W = f"{S}.world"; H = f"{W}.story.shuffle"; b = pt.Browser(stepped=True)
try:
    b.open("?play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(.5)
    b.eval(f"window.__hits=0; {S}.scareContact=(x,w)=>{{ if(w==='disc') window.__hits++; return null; }}; {W}.carryBox.spill=(x,o,w)=>{{ if(w==='disc') window.__hits++; }}; 1")
    if '--slip' not in sys.argv:
        for load in (False, True):
            for way in ("left", "right"):
                n = 0
                for k in range(20):
                    pt.wait_js(b, f"{H}.turn === 0 && {H}.t < 30", 9); pt.wait(6.05 * k / 20)
                    b.teleport(pt.exact_x(161.4 if way == "left" else 155.3), pt.D12); b.eval(f"window.__hits=0; {W}.carryBox.{'take' if load else 'drop'}({'`cake`' if load else ''}); 1"); b.key(way, True)
                    for _ in range(60):
                        pt.wait(.05); m = b.state()["x"] / 48 - 10
                        if load: b.eval(f"{W}.carryBox.lean = 0; 1")
                        if (m < 155.4 if way == "left" else m > 161.3): break
                    b.key(way, False); n += b.eval("window.__hits") > 0
                print("cake" if load else "free", way, f"caught {n} of 20")
        # The low hop with the cake, taken off from 20 to 70 px before the disc coming at her.
        res = {}
        for d in range(16, 76, 6):
            b.teleport(pt.exact_x(160.2), pt.D12); b.eval(f"{W}.carryBox.take('cake'); 1"); pt.wait_js(b, f"{H}.turn === 0 && {H}.run && {H}.t > 1700", 9); b.eval("window.__hits=0; 1"); b.key("left", True); pt.wait_js(b, f"{S}.player.x - {H}.bodies[0].x < {d}", 2); b.key("space", True); pt.wait(.3); b.key("space", False); pt.wait(.35); b.key("left", False); res[d] = (b.eval("window.__hits") == 0, round(b.eval(f"{W}.carryBox.lean ?? 0"), 2)); b.eval(f"{W}.carryBox.lean=0;1")
        print("hop with the cake, from px before it: (clear, lean after)", res)
    # The slip, as it plays.
    b.open("?play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(.5); fr = []; mid = b.eval(f"({H}.sides[0].rest+{H}.sides[1].rest)/2")
    b.teleport(mid + 60, pt.D12); pt.wait_js(b, f"{H}.turn === 0 && {H}.t < 100", 9); pt.wait_js(b, f"{H}.turn === 0 && {H}.run && {H}.t > 1400", 9); b.key("left", True); pt.wait_js(b, f"{S}.lastMishap?.id === '1'", 2); b.key("left", False)
    for k in range(6): fr.append(walk.snap(b).convert("RGB")); pt.wait(.16)
    x0 = b.eval(f"{S}.cameras.main.worldView.x"); print(b.errors[:2])
finally: b.close()
o = Image.new("RGB", (3 * 484, 2 * 304), "white")
for k, im in enumerate(fr): o.paste(im.crop((110, 60, 350, 210)).resize((480, 300), 0), (k % 3 * 484, k // 3 * 304))
o.save(HERE / "disc-slip.png")
