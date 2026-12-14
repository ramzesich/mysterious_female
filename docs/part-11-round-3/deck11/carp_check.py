"""The carpenter from his links as given: the ship from outside, from the decks round it, a tangerine thrown through him, the dash, after the horn."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image  # noqa: E402
b = begin(); K = f"{W}.movers.find(m => m.def?.id === 'blk_carpenter')"; P = []
try:
    b.open("?play&at=carpenter11&tangerines=infinite", start=None); b.wait(1.0); w = Walker(b)
    print("start", m(w.st()["x"]), b.eval(f"{K}.state()"), b.eval(f"{S}.progress.blockDrawings.filter(d => d.id === 'panel').length"))
    print("walks to the rope:", w.go("left", 107.1, secs=4), m(w.st()["x"])); b.hold("up", 0.6); print("up:", w.st()["y"], "sign lit", b.eval(f"{S}.sign?.visible ?? null")); b.wait(1.5)
    at(w, 11, 108.6, "left"); b.tap("f"); tr = []
    for _ in range(50):
        b.advance(1 / 60 * 2, draw=False); t = b.eval(f"{S}.loose?.list?.[0] ? [{S}.loose.list[0].sprite?.x ?? {S}.loose.list[0].x, {S}.loose.list[0].sprite?.y ?? {S}.loose.list[0].y] : null"); tr.append(t)
    print("tangerine:", tr[::6]); st = b.eval(f"{K}.state()"); print("he goes on:", st)
    b.tap("d"); b.wait(0.2); print("dash by him:", b.eval(f"{K}.state()"), w.st()["hit"])
    at(w, 11, 109.0, "left"); b.tap("o"); b.wait(1.5); P.append(walk.snap(b)); b.tap("o"); b.wait(1)
    for dk, mm in ((12, 112.0), (10, 107.0)):
        b.teleport(X(mm), floor_y(dk)); b.wait(1.2); P.append(walk.snap(b))
    b.open("?play&at=carpenter11&did=horn", start=None); b.wait(1.0); print("after the horn:", b.eval(f"{K}.state()"), w.go("left", 107.0, secs=4)); b.hold("up", 3); print("up the stairs to", w.st()["y"], "deck 12 is", floor_y(12))
    print(b.eval("window.__errors || []"))
finally:
    b.close()
s = Image.new("RGB", (1450, 270)); [s.paste(p.convert("RGB"), (i * 485, 0)) for i, p in enumerate(P)]; s.save(OUT / "carp-x.png")
