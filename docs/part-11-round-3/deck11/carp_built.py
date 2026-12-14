"""The carpenter as built, from his own start link (real keys): his round, up at the rope, from outside, after the horn. carp-built.png"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
b = begin(); cells = []
K = f"{W}.movers.find(m => m.def?.id === 'blk_carpenter')"
try:
    b.open("?reset&play&at=carpenter11&did=bb1,bb5&regions=7", start=None); b.wait(1.0); w = Walker(b)
    print("start", w.st()["x"], w.st()["y"], b.eval(f"{K}.state()"))
    seen, shots = set(), {}
    for f in range(400):
        st = b.eval(f"{K}.state()"); seen.add(st["step"])
        if st["step"] in (3, 18, 27, 38) and st["step"] not in shots: shots[st["step"]] = walk.snap(b)
        b.advance(1 / 60, draw=False)
    print("steps of the round seen:", len(seen))
    cells += [("he admires it", shots[3]), ("it slips", shots[18]), ("he heaves it back", shots[27]), ("he presses it in", shots[38])]
    b.key("left", True); b.wait(0.55); b.key("left", False); b.wait(0.3)
    b.teleport(X(107.0), floor_y(11)); b.wait(0.4); b.tap("up", 0.2); b.wait(0.35); cells.append(("up at the rope", walk.snap(b)))
    print("at the rope", w.st(), "y stays", floor_y(11)); b.wait(1.5)
    b.teleport(X(109.0), floor_y(11)); b.wait(0.3); b.eval(f"{W}.story.P.setFlag('horn')"); b.wait(3); b.eval(f"{W}.refresh()"); b.wait(0.4)
    cells.append(("after the horn", walk.snap(b))); print("after", b.eval(f"{K}.state()")); print(b.eval("window.__errors || []"))
finally:
    b.close()
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22); S = Image.new("RGB", (2 * 968 - 8, 3 * 548 - 8), (20, 20, 28)); d = ImageDraw.Draw(S)
for n, (t, p) in enumerate(cells):
    x, y = n % 2 * 968, n // 2 * 548; S.paste(p.convert("RGB").resize((960, 540), 0), (x, y)); L = d.textlength(t, font=F)
    d.rectangle((x + 330, y, x + 346 + L, y + 32), fill=(0, 0, 0)); d.text((x + 338, y + 2), t, font=F, fill=(255, 255, 255))
S.save(OUT.parent / "carp-built.png")
