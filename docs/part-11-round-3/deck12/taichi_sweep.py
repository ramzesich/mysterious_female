"""How close the tai chi three can stand and each still be hopped: three standing people of the game's own line (Queue, bounce), the middle one
at 119 m, at several spacings; she runs through, jumping a set distance short of each, and from a standstill midway between two.
Run from tools/: python ../docs/part-11-round-3/deck12/taichi_sweep.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt
from playtest import exact_x, floor_y
S = "window.__ship"; W = f"{S}.world"; b = pt.Browser(stepped=True); Y = floor_y(12); MID = exact_x(119)
try:
    b.open("?reset&play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); b.wait(1)
    b.teleport(exact_x(125), Y); b.wait(1)
    b.eval(f"""import('./src/world/hazards.js').then(m => {{ window.__q = new m.Queue({W}, {{ id: 'haz_try', x: {MID}, x0: {MID}, x1: {MID}, y: {Y}, v: 0, who: ['birdwatcher','birdwatcher','birdwatcher'], stand: true, bounce: true, gaps: [-120, 0, 120], dy: -1 }});
        {W}.movers.push(window.__q); window.__hits = 0; const o = {S}.scareContact.bind({S}); {S}.scareContact = (x, n, r) => {{ window.__hits++; window.__who = n; return null; }}; return 1; }})""", settle=True)
    b.eval(f"{W}.people.refresh?.(); 1"); b.wait(0.5); print("there:", b.eval("window.__q.people.map(p => [p.x, p.on, p.blocking])"), b.errors[:2])
    def run(d, way, t):
        sg = -1 if way == "left" else 1
        b.eval(f"window.__q.people.forEach((p, i) => p.x = {MID} + (i - 1) * {d}); window.__hits = 0; 1")
        b.teleport(MID - sg * (d + 190), Y); b.wait(1.2); b.eval("window.__hits = 0; 1"); b.key(way, True); ok = []
        for k in range(3):
            px = MID + sg * (k - 1) * d
            # (Down on the floor and `t` px short of them: a jump; landed later than that, at once, if there is room.)
            at = None
            for _ in range(200):
                b.wait(1 / 60); q = b.eval(f"[{S}.player.x, {S}.player.body.blocked.down || {S}.player.body.touching.down, window.__hits]")
                gap = (px - q[0]) * sg
                if q[2] or gap < -20: break
                if gap <= t and q[1]: at = round(gap); break
            if at is None: break
            b.key("space", True); b.wait(0.3); b.key("space", False); ok.append(at)
        b.wait(0.5); b.key(way, False); h = b.eval("window.__hits")
        return h == 0 and len(ok) == 3, ok, b.eval('window.__who')
    G = f"{W}.winds.find(g => g.def?.x0 === 5784)"
    print("wind:", b.eval(f"!!{G}")); b.eval(f"{G}.push0 = {G}.push; {G}.push = () => {{}}; 1")
    for d in (144, 132, 120, 108, 96):
        for way in ("left", "right"):
            res = {t: run(d, way, t) for t in range(36, 84, 4)}
            print(d, "px", round(d / 48, 2), "m", way, "clear from", [t for t, r in res.items() if r[0]], {t: r[1] for t, r in res.items() if not r[0]})
    # The wind on: one hop over the middle one, taken off 56 px short at 14 moments of the gusts' round of 7 s.
    b.eval(f"{G}.push = {G}.push0; window.__q.people.forEach((p, i) => p.x = {MID} + (i - 1) * 4000); 1")
    for way in ("left", "right"):
        sg = -1 if way == "left" else 1; out = []
        for k in range(14):
            b.teleport(MID - sg * 150, Y); b.wait(1.2); pt.wait_js(b, f"({S}.time.now / 1000) % 7 < 0.03", 9); b.wait(k * 0.5); b.eval("window.__hits = 0; 1")
            b.key(way, True); pt.wait_js(b, f"({MID} - {S}.player.x) * {sg} <= 56", 3); ph = b.eval(f"({S}.time.now / 1000) % 7"); x0 = b.eval(f"{S}.player.x")
            b.key("space", True); b.wait(0.3); b.key("space", False); b.wait(0.6); b.key(way, False)
            out.append((round(ph, 1), "hit" if b.eval("window.__hits") else "clear", round((b.eval(f"{S}.player.x") - x0) * sg)))
        print("wind on,", way, out)
finally: b.close()
