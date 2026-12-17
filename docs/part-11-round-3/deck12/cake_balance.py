"""The cake's balance in the running game, with real keys: the key held, then a player who steps back as it leans. Frames to TMP/cake2."""
import sys, os, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; OUT = Path(os.environ["TMP"]) / "cake2"; shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
LINK = "?reset&play&at=cagneys&did=bb1,bb5,engineer,horn,lady,cake_asked&regions=1,2,3,4,5,6,7,8"
b = pt.Browser(stepped=True); n = 0
m = lambda: round(b.state()["x"] / 48 - 10, 1)
L = lambda: b.eval(f"{W}.carryBox.lean ?? 0"); C = lambda: b.eval(f"{W}.carry?.kind ?? null")
def snap(t):
    global n; n += 1; walk.snap(b).convert("RGB").save(OUT / f"{n:03d}-{t}.png")
def go(limit, smart):
    """Left to the planner; `smart`: at a lean of `limit` back, a step back until it is nearly right."""
    b.open(LINK, start=None); pt.wait(1.0); print("\nstart", m(), "lamp", b.state()["activated"])
    pt.hold_until(b, "left", lambda s: s["x"] < pt.exact_x(167.95), 3); pt.wait(0.4); b.tap("e"); pt.wait(0.4); print("took", C(), "table cake shown", b.eval(f"{W}.things.find(t => t.id === 'src_cake').items.some(i => i.visible)"))
    snap("taken"); t = pt.now(); b.key("left", True); x0 = 0; k = 0; steps = []; log = []; top = 0
    while pt.now() - t < 100 and m() > 84.2:
        pt.wait(0.05); k += 1; s = b.state(); l = L(); top = max(top, abs(l))
        if k % 20 == 0: log.append((m(), round(l, 2)))
        if C() != "cake": snap("lost"); print("LOST at", m(), "after", round(pt.now() - t, 1), "s", b.eval(f"{S}.lastMishap?.id")); pt.wait(0.35); snap("lost2"); break
        if abs(s["x"] - x0) < 1 and s["mode"] == "play" and k > 4: b.tap("e")
        x0 = s["x"]
        if smart and l > limit:
            if len(steps) < 3: snap("leaning")
            b.key("left", False); b.key("right", True); u = pt.now()
            while L() > 0.12 and pt.now() - u < 2 and C() == "cake": pt.wait(0.05)
            b.key("right", False); b.key("left", True); steps.append((m(), round(pt.now() - u, 2), round(L(), 2)))
            if len(steps) < 3: snap("righted")
    b.key("left", False); print("arrived" if C() == "cake" else "gone", "in", round(pt.now() - t, 1), "s, steps back", len(steps), steps, "worst", round(top, 2)); print("  ", log, b.errors[:2], b.eval(f"JSON.stringify({W}.hintLog ?? null)"))
try:
    go(9, False); go(0.6, True); go(0.8, True); pt.wait(1); print("at rest", L()); snap("planner")
finally: b.close()
