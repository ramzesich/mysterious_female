import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt
S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fan_12')"; Y = pt.D12; X = pt.exact_x(94.7917)
b = pt.Browser(stepped=True)
try:
    b.open("?play&reset&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(0.5); M = b.eval(f"{Q}.marks")
    for way, dist, up, jump in [(w, d, u, j) for w in ("left", "right") for d in (50, 80, 120, 170) for u, j in ((False, False), (True, False), (False, True))]:
        sg = -1 if way == "left" else 1; b.eval(f"[...{S}.loose.all].forEach(t => {S}.loose.remove(t)); 1")
        b.teleport(X - sg * (dist + 8), Y); b.wait(1); b.hold(way, 0.05); b.wait(0.3); b.teleport(X - sg * dist - sg * 6, Y); b.hold(way, 0.04); b.eval(f"{Q}.t = {M['land'] + 0.2 - (0.2 if jump else 0)}; {Q}.graceUntil = 0; {Q}.act = null; {Q}.p.lets = false; 1")
        if up: b.key("up", True)
        if jump: b.key("space", True); b.wait(0.2)
        b.tap("f"); o = []
        for k in range(110):
            b.advance(1 / 60); o.append(b.eval(f"(() => {{ const t = {S}.loose.all.at(-1), q = {Q}.state(); return [t ? Math.round(t.img.x - {X}) : null, t ? Math.round({Y} - t.img.y) : null, q.act, q.blocking, q.stage, {S}.player.flipX]; }})()"))
        b.key("up", False); b.key("space", False)
        seen = [(i, s) for i, s in enumerate(o) if s[0] is not None]; acts = [i for i, s in enumerate(o) if s[2]]; turn = next((i for (i, s), (j, r) in zip(seen, seen[1:]) if (r[0] - s[0]) * sg < 0), None)
        print(way, dist, "lob" if up else "jump" if jump else "roll", "| first", seen[0] if seen else None, "| act", acts[:1], o[acts[0]][2] if acts else None, "| back at", turn, o[turn][:2] if turn else None, "| end", o[-1][:2], "| over her at", next((s[1] for _, s in seen if s[0] * -sg < 4), None))
finally: b.close()
