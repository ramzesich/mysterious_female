"""The built class: the hops swept (2.5 m apart), the cake walked by at the rail, and recordings of play (taichi-play.gif: hopped one by one; a close look at the
hop in frames, taichi-hop.png). Run from tools/: python ../docs/part-11-round-3/deck12/taichi_built.py [--pictures]"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_taichi_12')"; HERE = Path(__file__).parent; Y = pt.D12
b = pt.Browser(stepped=True)
try:
    b.open("?play&reset&at=taichi12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(0.5); xs = b.eval(f"{Q}.state()")["x"]
    scene = lambda: b.eval(f"{S}.lastMishap?.id ?? null")
    def again():
        for k in ("left", "right", "space"): b.key(k, False)
        pt.wait_js(b, f"{S}.mode === 'play'", 9); b.eval(f"{S}.lastMishap = null; 1")
    def hops(way, t, shots=None):
        sg = -1 if way == "left" else 1; b.teleport((xs[2] if way == "left" else xs[0]) - sg * 130, Y); pt.wait_js(b, f"({S}.time.now / 1000) % 7 < 0.1", 9); b.eval(f"{Q}.t = 3.95; {Q}.graceUntil = 0; 1"); b.key(way, True); n = 0; down = 0
        for k in range(260):
            b.eval(f"{Q}.t = 3.9 + ({Q}.t - 3.9) % 1.9; 1"); b.advance(1 / 60); q = b.eval(f"[{S}.player.x, {S}.player.body.blocked.down]")
            nxt = next((x for x in (reversed(xs) if way == "left" else xs) if (x - q[0]) * sg > 0), None); gap = (nxt - q[0]) * sg if nxt else 999
            if down: down -= 1; down or b.key("space", False)
            elif q[1] and gap <= t: b.key("space", True); down = 18; n += 1
            if shots is not None and k % 3 == 0: shots.append(walk.snap(b))
            if scene() or (nxt is None and q[1]): break
        r = scene(); x = q[0]; again(); return r is None and n == 3
    b.wait(1)
    if "--pictures" not in sys.argv:
        for way in ("left", "right"): print("hops", way, {t: hops(way, t) for t in range(36, 104, 4)})
        b.wait(3)
        for start in (0.05, 0.4, 0.8, 1.2):
            b.teleport(xs[2] + 40, Y); b.eval(f"{S}.world.carryBox.take('cake'); {Q}.t = {start}; {Q}.graceUntil = 0; 1"); b.key("left", True); t0 = b.eval(f"{S}.time.now")
            while b.state()["x"] > xs[0] - 22 and not scene() and b.eval(f"{S}.time.now") - t0 < 9000: b.advance(1 / 30); b.eval(f"{S}.world.carryBox.lean = 0; 1")
            print("the cake, from", start, "s into the rail:", "caught" if scene() else f"by in {(b.eval(f'{S}.time.now') - t0) / 1000:.1f} s", "x", b.state()["x"], b.eval(f"{Q}.state()")["stage"]); again(); b.eval(f"{S}.world.carryBox.drop?.(); 1")
    shots = []; print("pictures:", hops("left", 58, shots))
    g = [i.crop((0, 60, 480, 225)).resize((960, 330), 0) for i in shots]; g[0].save(HERE / "taichi-play.gif", save_all=True, append_images=g[1:], duration=50, loop=0)
    o = Image.new("RGB", (4 * 364, 4 * 244), "white"); d = ImageDraw.Draw(o)
    for k in range(16):
        j = 8 + k; im = shots[j]; o.paste(im.crop((90, 85, 270, 205)).resize((360, 240), 0), (k % 4 * 364, k // 4 * 244)); d.text((k % 4 * 364 + 4, k // 4 * 244 + 2), str(j), fill=(180, 0, 0))
    o.save(HERE / "taichi-hop.png"); print(b.errors[:2])
finally: b.close()
