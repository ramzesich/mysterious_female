"""The whole cake sequence by the very link the user gets, with real keys: the planner's wish, aft to Cagney's, the cake balanced back, handed over, the party's walk, into the chapel, the bouquet. Shots to TMP/seq."""
import sys, os, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; Q = f"{W}.story.cer"; OUT = Path(os.environ["TMP"]) / "seq"; shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
LINK = "?play&at=wedding12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8"
b = pt.Browser(stepped=True); t0 = None; n = 0
X = lambda: b.state()["x"]; M = lambda: round(X() / 48 - 10, 1); C = lambda: b.eval(f"{W}.carry?.kind ?? null"); L = lambda: b.eval(f"{W}.carryBox.lean ?? 0"); has = lambda f: b.eval(f"{W}.progress.has('{f}')")
def shot(t):
    global n; n += 1; walk.snap(b).convert("RGB").save(OUT / f"{n:02d}-{t}.png"); print(f"{pt.now() - t0:6.1f} s  {M():6.1f} m  {t}")
def go(to, cake=False, limit=90):
    """Along the deck to `to` m with the keys, doors with E; after a hit, on again. With the cake, a step back at a lean. Whether she is there."""
    d = "right" if to > M() else "left"; o = "left" if d == "right" else "right"; s = 1 if d == "right" else -1; end = pt.now() + limit; x0 = X(); still = 0; hits = 0; down = False
    b.key(d, True)
    while pt.now() < end:
        pt.wait(0.05); st = b.state()
        if (to - M()) * s <= 0: break
        if st["mode"] != "play":
            if not down: hits += 1; down = True; print("     held or hit at", M(), b.eval(f"{S}.lastMishap?.id ?? null"))
            continue
        down = False
        if cake and C() != "cake": break
        if cake and L() * -s > 0.6:
            b.key(d, False); b.key(o, True); u = pt.now()
            while abs(L()) > 0.12 and pt.now() - u < 2 and C() == "cake": pt.wait(0.05)
            b.key(o, False); b.key(d, True)
        still = still + 1 if abs(st["x"] - x0) < 1 else 0; x0 = st["x"]
        if still == 3: b.tap("e", 0.05); still = 0
    b.key(d, False); b.key(o, False); pt.wait(0.3); return (to - M()) * s <= 0.6
try:
    b.open(LINK, start=None); pt.wait(1.0); t0 = pt.now(); shot("start"); print("lamp", b.state()["activated"], "cake asked", has("cake_asked"))
    print(go(84.4), "asked", has("cake_asked")); shot("the planner's wish"); pt.wait(0.5)
    for k in range(6):
        if go(167.6): break
    shot("Cagney's"); src = b.eval(f"{W}.things.find(t => t.id === 'src_cake').x")
    for k in range(5):
        while abs(X() - src) > 14: go((src / 48 - 10)); pt.wait(0.2)
        b.tap("e"); pt.wait(1.7); print("took", C()); shot("the cake hers"); ok = go(84.1, cake=True)
        if C() == "cake": break
        print("lost at", M()); pt.wait(2.5 + 1.3 * k); go(167.9)
    shot("at the planner"); pl = b.eval(f"{W}.people.byId.npc_planner.x"); pt.hold_until(b, "left", lambda s: s["x"] < pl + 38, 4); pt.wait(0.3); b.tap("e"); pt.wait(1.2); shot("handed over"); print("wedding", pt.wait_flag(b, "wedding", 25)); shot("hers again")
    go(68.75); pt.wait(0.3); shot("the chapel's door"); b.tap("e"); pt.wait(1.9); shot("the kiss"); pt.wait_js(b, f"{S}.mode === 'play'", 4); x0 = b.eval(f"{Q}.x0"); pt.hold_until(b, "right", lambda s: s["x"] > x0 + 128, 3); pt.wait_js(b, f"{Q}.T > 5.0", 4); b.key("space", True); pt.wait(0.35); b.key("space", False); pt.wait(1.0); shot("the bouquet"); pt.wait_js(b, f"{S}.mode === 'play'", 6); pt.wait(0.6); shot("after"); print("bouquet", has("bouquet"), "errors", b.errors[:3], b.state())
finally: b.close()
