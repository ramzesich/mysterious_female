"""The wedding cake's delivery as it is, played with real keys as she meets it (no cards=all): frames and numbers."""
import sys, os, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; W = f"{S}.world"; OUT = Path(os.environ["TMP"]) / "cake"
b = pt.Browser(stepped=True); n = 0
m = lambda: round(b.state()["x"] / 48 - 10, 1)
def snap(t):
    global n; n += 1; walk.snap(b).convert("RGB").save(OUT / f"{n:03d}-{t}.png")
wob = lambda: b.eval(f"{W}.carryBox.wobble")
carry = lambda: b.eval(f"{W}.carry?.kind ?? null")
Q = "?reset&play&at=champs&did=bb1,bb5,engineer,horn,lady,table&regions=1,2,3,4,5,6,7,8"
try:
    b.open(Q, start=None); pt.wait(1.0)
    print("start", m(), b.eval(f"JSON.stringify({S}.save.flags)"))
    b.key("left", True)
    for i in range(40):
        pt.wait(0.1)
        if b.eval(f"{S}.save.flags.includes('cake_asked')"): break
    snap("asked-first"); print("asked at", m()); pt.wait(1.2); b.key("left", False); pt.wait(0.5); print("stopped at", m()); snap("at-planner")
    b.tap("e"); pt.wait(0.35); snap("e-empty"); pt.wait(1)
    # A player who simply runs aft.
    t = pt.now(); b.key("right", True); x0 = 0; log = []
    while pt.now() - t < 60 and m() < 167.4:
        pt.wait(0.1); s = b.state()
        if s["mode"] != "play": log.append((round(pt.now() - t, 1), m(), s["mode"], b.eval(f"{S}.lastMishap?.id")))
        if abs(s["x"] - x0) < 2 and s["mode"] == "play": log.append((round(pt.now() - t, 1), m(), "stuck")); b.tap("e")
        x0 = s["x"]
    b.key("right", False); print("aft in", round(pt.now() - t, 1), "s at", m(), log, len(log))
    b.teleport(b.eval(f"{W}.things.find(t => t.id === 'src_cake').x") + 8, 416); pt.wait(0.8); snap("cagneys"); b.tap("e"); pt.wait(0.3); snap("taken"); print("carrying", carry())
    # Straight back, the key held all the way.
    for tries in range(3):
        if carry() != "cake": b.teleport(b.eval(f"{W}.things.find(t => t.id === 'src_cake').x") + 8, 416); pt.wait(0.5); b.tap("e"); pt.wait(0.3)
        t = pt.now(); b.key("left", True); row = []; lost = None; k = 0; x0 = 0; stuck = []
        while pt.now() - t < 60 and m() > 84.2:
            pt.wait(0.1); k += 1; s = b.state()
            if abs(s["x"] - x0) < 2 and s["mode"] == "play" and k > 4: stuck.append((m(), round(wob(), 2))); b.tap("e")
            x0 = s["x"]
            if k % 10 == 0: row.append((m(), round(wob(), 2)))
            if tries == 0 and k % 25 == 0: snap(f"carry{k}")
            if carry() != "cake": lost = (m(), b.eval(f"{S}.lastMishap?.id")); snap(f"lost-{tries}"); pt.wait(0.4); snap(f"lost2-{tries}"); break
        b.key("left", False); print("try", tries, "in", round(pt.now() - t, 1), "s lost:", lost, "at", m(), "stuck:", stuck); print("  ", row); pt.wait(2.5)
        if not lost: break
    if carry() != "cake": b.eval(f"{W}.carryBox.take('cake'); 1"); b.teleport(b.eval(f"{W}.people.byId.npc_planner.x") + 34, 416)
    pt.wait(0.8); snap("before-give"); t = pt.now(); b.tap("e")
    while pt.now() - t < 25:
        pt.wait(0.25); snap(f"give{pt.now() - t:05.2f}")
        if b.state()["mode"] == "play" and b.eval(f"{S}.save.flags.includes('wedding')"): break
    print("scene", round(pt.now() - t, 1), "s", b.errors[:2])
finally:
    b.close()
