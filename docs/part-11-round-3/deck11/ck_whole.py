"""The mojito's errand whole, from one link exactly as it is given to the user, real keys only, no teleport: the old lady's wish, down to Topsiders' bar, the mojito,
aft past the buffet's queue, up the aft stairs, forward past the two flames and the court, to her."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
LINK = sys.argv[1] if len(sys.argv) > 1 else "?play&at=sundeck&did=morsow,bb5"
print(LINK); b = begin(LINK); w = Walker(b); w.note(w.st(), "start")
try:
    print("regions, flags", b.eval(f"JSON.stringify([{S}.save.regions, {S}.save.flags, {S}.save.verbs])"), "lamp", b.eval(f"JSON.stringify({S}.save.activated)"))
    w.go("left", 130.3, secs=6, e=False); b.wait(0.8); w.shot("w1-wish")
    print("== down to the bar"); w.go("right", 136.0, secs=8, e=False); b.hold("down", 0.6); b.wait(1.2); w.note(w.st(), "down"); w.shot("w2-down")
    w.go("right", 139.6, secs=8, e=False); b.hold(["right", "space"], 0.7); b.wait(0.3); w.note(w.st(), "out of the pool")
    r = w.go("right", 155.3, jumps=(144.9, 150.8), secs=25); b.wait(0.4); w.shot("w3-bar"); b.tap("e"); b.wait(0.4); w.shot("w4-taken")
    print("== to the aft stairs"); t0 = w.st()["t"]; r = w.go("right", 199.0, secs=90, stop_on_loss=True); w.shot("w5-aft-stairs")
    if w.st()["carry"]:
        b.hold("up", 3.6); w.note(w.st(), "up"); print("== forward on deck 12"); w.go("left", 193.5, secs=20); w.flame(1, "left"); w.flame(0, "left")
        w.go("left", 151.6, secs=90, stop_on_loss=True)          # (short of the court: on once the ball has been thrown and come to rest)
        K = f"(m => m.clock({S}.time.now) - m.tR)({W}.movers.find(m => m.constructor.name === 'Balls'))"
        for i in range(1500):
            k = b.eval(K)
            if 2.2 < k < 2.5: break
            b.advance(1 / 60, draw=False)
        print("   the court's round, s past the throw:", k)
        w.go("left", 129.9, secs=90, stop_on_loss=True, e=True); b.wait(0.5); w.shot("w6-at-her"); print("   carried", round((w.st()["t"] - t0) / 1000), "s")
        b.tap("e"); b.wait(16); w.shot("w7-after"); print("   ", b.eval(f"JSON.stringify([{S}.save.books, {S}.save.flags])"), b.eval(f"{W}.story.oldLady.state().clip"))
    print(b.eval("window.__errors || []"))
finally:
    b.close()
