"""The built fan: hops swept both ways, her dash both ways, tangerines thrown from both sides at several distances (and at her back), the cake; recordings of play
(fan-play.gif; fan-built.png). Run from tools/: python ../docs/part-11-round-3/deck12/fan_built.py [--pictures]"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fan_12')"; HERE = Path(__file__).parent; Y = pt.D12; X = pt.exact_x(94.7917)
b = pt.Browser(stepped=True); font = ImageFont.load_default(16)
try:
    b.open("?play&reset&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(0.5); print(b.eval(f"{Q}.state()"), "x", X)
    M = b.eval(f"{Q}.marks"); scene = lambda: b.eval(f"{S}.lastMishap?.id ?? null"); put = lambda t: b.eval(f"{Q}.t = {t}; {Q}.graceUntil = 0; {Q}.act = null; {Q}.p.lets = false; 1")
    def again():
        for k in ("left", "right", "space"): b.key(k, False)
        pt.wait_js(b, f"{S}.mode === 'play'", 9); b.eval(f"{S}.lastMishap = null; 1")
    def hop(way, t):
        sg = -1 if way == "left" else 1; b.teleport(X - sg * 130, Y); b.wait(1.1); b.eval(f"{S}.lastMishap = null; 1"); put(M["up"]); b.key(way, True); down = 0; n = 0
        for k in range(140):
            b.eval(f"{Q}.t = {M['up']}; 1"); b.advance(1 / 60); q = b.eval(f"[{S}.player.x, {S}.player.body.blocked.down]"); gap = (X - q[0]) * sg
            if down: down -= 1; down or b.key("space", False)
            elif not n and q[1] and gap <= t: b.key("space", True); down = 18; n = 1
            if scene() or (gap < -30 and q[1]): break
        r = scene(); again(); return r is None and gap < -20
    shots = []; G = []
    def rec(n, every=4, label=""):
        for k in range(n):
            b.advance(1 / 60)
            if k % every == 0: im = walk.snap(b).convert("RGB"); G.append((im, label))
    def throw(way, dist, t, key="f", up=False, record=None):
        sg = -1 if way == "left" else 1; b.teleport(X - sg * dist, Y); b.wait(0.4); b.teleport(X - sg * dist - sg * 6, Y); b.hold(way, 0.04); put(t)
        if up: b.key("up", True)
        b.tap(key); out = []
        for k in range(100):
            b.advance(1 / 60); s = b.eval(f"(() => {{ const t = {S}.loose.all.at(-1) ?? null, q = {Q}.state(); return [t && Math.round(t.img.x - {X}), t && Math.round({Y} - t.img.y), q.act, q.blocking, q.frame]; }})()"); out.append(s)
            if record is not None and k % 4 == 0: record.append(walk.snap(b).convert("RGB"))
        if up: b.key("up", False)
        b.eval(f"[...{S}.loose.all].forEach(t => {S}.loose.remove(t)); 1"); return out
    if "--pictures" not in sys.argv:
        for way in ("left", "right"): print("hops", way, {t: hop(way, t) for t in range(36, 104, 4)})
        b.wait(2)
        for t in (0.1, 1.5, 2.6, M["land"] - 0.3, M["up"]):
            b.teleport(X + 110, Y); b.eval(f"{S}.world.carryBox.take('cake'); 1"); put(t); b.key("left", True); t0 = b.eval(f"{S}.time.now")
            while b.state()["x"] > X - 24 and not scene() and b.eval(f"{S}.time.now") - t0 < 9000: b.advance(1 / 30); b.eval(f"{S}.world.carryBox.lean = 0; 1")
            print("the cake, she starts 110 px aft at", round(t, 2), "caught" if scene() else f"by in {(b.eval(f'{S}.time.now') - t0) / 1000:.1f} s", b.eval(f"{Q}.state()")["stage"]); again(); b.eval(f"{S}.world.carryBox.drop?.(); 1")
    # The recordings: the round watched from beside, run into, hopped, dashed both ways, tangerines.
    b.teleport(X + 90, Y); b.hold("left", 0.05); b.wait(0.8); put(2.2); rec(300, 4, "the round")
    for way in ("left", "right"):
        sg = -1 if way == "left" else 1; b.teleport(X - sg * 90, Y); b.hold(way, 0.04); b.wait(0.3); put(M["up"] - 0.3); b.key(way, True); b.advance(0.15); b.tap("d"); rec(80, 4, f"dash {way}"); again()
    for way in ("left", "right"):
        r = []; throw(way, 130, M["land"] + 0.15, record=r); G += [(i, f"tangerine {way}") for i in r]
    b.wait(1); b.teleport(X + 130, Y); b.wait(1.2); put(M["land"] - 0.1); b.key("left", True); rec(150, 4, "run into"); again()
    g = [i.crop((0, 30, 480, 225)).resize((960, 390), 0) for i, _ in G]
    for im, (_, l) in zip(g, G): ImageDraw.Draw(im).text((8, 4), l, fill=(255, 230, 120), font=font)
    g[0].save(HERE / "fan-play.gif", save_all=True, append_images=g[1:], duration=67, loop=0)
    n = [0, 8, 16, 20, 22, 23, 24, 25, 26, 27, 28, 30, 34, 44, 50, 53, 56, 60]; L = [G[i] for i in n] + [G[75 + i] for i in (2, 4, 6, 8, 10, 13)] + [G[95 + i] for i in (2, 4, 6, 8, 10, 13)] + [G[115 + i] for i in (3, 4, 5, 6, 7, 9)] + [G[140 + i] for i in (3, 4, 5, 6, 7, 9)] + [G[165 + i] for i in (2, 5, 8, 10, 14, 20)]
    o = Image.new('RGB', (6 * 324, 8 * 262)); d = ImageDraw.Draw(o)
    for k, (im, l) in enumerate(L):
        v = 1; c = im.crop((im.width // 2 - 81, 55, im.width // 2 + 81, 180)); o.paste(c.resize((324, 250), 0), (k % 6 * 324, k // 6 * 262)); d.text((k % 6 * 324 + 4, k // 6 * 262 + 2), l, fill=(255, 230, 120), font=font)
    o.save(HERE / 'fan-built.png')
    import pickle; pickle.dump([(i.tobytes(), i.size, l) for i, l in G], open(Path(__import__("tempfile").gettempdir()) / "fan-g.pkl", "wb")); print(len(G), b.errors[:3])
finally: b.close()
