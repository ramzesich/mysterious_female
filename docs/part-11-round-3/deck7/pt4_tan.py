"""A tangerine thrown to the fitter at each moment of his jump; and the bulge left alone. """
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt
from playtest import D7, exact_x as X, wait, wait_js
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fitter_7')"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=carpet7&tangerines=infinite", start=None)
    wait(1)
    for ms in range(-300, 1400, 100):
        b.eval(f"{Q}.hitAt = 1e12; {Q}.bouncedAt = 1e12")
        b.teleport(X(90.9), D7)
        wait_js(b, f"!{Q}.people[0].eating", 12)
        # he is set beside a bulge 3.4 m from her, and throws are timed to reach him `ms` into the jump
        b.eval(f"(q => {{ const p = q.people[0]; p.x = {X(94)}; p.dir = 1; q.stage = 'walk'; q.boots = 0; q.b = {{ at: 'up', x: {X(94)} + 30, t0: {S}.time.now - 5000 }}; }})({Q})")
        b.eval(f"{S}.player.setFlipX(false)")
        wait_js(b, f"{Q}.stage === 'stomp'", 3)
        target = ms
        # claim by hand: a loose tangerine put in his reach at that moment
        if ms > 0: wait(ms / 1000)
        stage = b.eval(f"[{Q}.stage, Math.round({S}.time.now - {Q}.t0)].join()")
        b.eval(f"{S}.loose.throw({Q}.people[0].x - 14, {D7} - 30, 40, 0, false)")
        got = wait_js(b, f"!!{Q}.people[0].eating", 3.5)
        when = b.eval(f"[{Q}.stage, Math.round({S}.time.now - {Q}.t0)].join()")
        bx = b.eval(f"{Q}.b.x")
        done = wait_js(b, f"!{Q}.people[0].eating", 12)
        img = b.eval(f"!!{Q}.people[0].eatImg")
        print(ms, "at", stage, "| eats", got, when, "| finishes", done, "glued" if img else "", "| jumps again", wait_js(b, f"{Q}.stage === 'stomp'", 8) or (b.eval(f"[{Q}.people[0].x - {S}.player.x, {Q}.b.x - {S}.player.x, {Q}.b.at].join()"), b.teleport(X(84), D7), wait_js(b, f"{Q}.stage === 'stomp'", 8)))
finally:
    b.close()

b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=carpet7", start=None)
    wait(1)
    # She stands by the bulge: he waits, and it stays; forty seconds.
    b.eval(f"{Q}.hitAt = 1e12")
    wait_js(b, f"{Q}.b.at === 'up' && {Q}.stage === 'walk'", 10)
    x = b.eval(f"{Q}.b.x")
    b.teleport(x + 10, D7)
    wait(40)
    print("left alone", x, b.eval(f"{Q}.b.x"), b.eval(f"{Q}.b.at"))
    # And every move of it is at his landing on it.
    b.teleport(X(84), D7)
    b.eval(f"(q => {{ const o = q.off.bind(q); window.__offs = []; q.off = t => {{ window.__offs.push([q.stage, Math.abs(q.people[0].x - q.b.x)]); o(t); }}; }})({Q})")
    wait(60)
    print("moves", b.eval("JSON.stringify(window.__offs)"))
finally:
    b.close()
