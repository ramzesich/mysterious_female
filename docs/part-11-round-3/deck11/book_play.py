"""Her book in its real cover, in the running game: reading, the glare, the mojito and the book given, the book left lying after the horn.
-> book8-play.png (stills, 3x), book8-play.gif (the whole, the game's full view at 2x)"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw  # noqa: E402
HERE = Path(__file__).resolve().parent
OL = f"{W}.story.oldLady"; b = begin(); ol = lambda: b.eval(f"{OL}.state()")
stills, frames = {}, []
def snap(): return walk.snap(b).convert("RGB")
try:
    w = region8(b)
    at(w, 12, 133.5, "left", "cocktail"); b.wait(0.4); stills["reading"] = snap()
    b.key("left", True); last = None; seen = {}
    for i in range(1500):
        if i == 90: b.key("left", False); stills["the glare"] = snap(); b.tap("e")
        o = ol()
        if i % 6 == 0: frames.append(snap())
        else: b.advance(1 / 60, draw=False)
        if o["clip"] == "sip" and "lying in her lap" not in stills: stills["lying in her lap"] = snap()
        if o["clip"] == "give" and o["at"] == 8 and "held out" not in stills: stills["held out"] = snap()
        if o["clip"] == "nod" and o["at"] == 0 and "given" not in stills:
            seen["n"] = seen.get("n", 0) + 1
            if seen["n"] > 14: stills["given"] = snap()
        if i > 200 and o["clip"] == "doze": break
    b.eval(f"(f => {{ const i = f.indexOf('lady'); if (i >= 0) f.splice(i, 1); f.includes('engineer') || {W}.story.P.setFlag('engineer'); }})({S}.save.flags); {S}.save.books = {S}.save.books.filter?.(n => n != 8) ?? {S}.save.books")
    F = b.eval(f"{W}.data.funnel"); cx = b.eval(f"{W}.story.cordAt.x")
    b.eval(f"(() => {{ const s = {S}; s.spawnAt({{x: {cx} + 20, y: {F['y']}, route: 'inside'}}); }})()"); b.wait(1.2); b.tap("e")
    for i in range(1500):
        o = ol(); b.advance(1 / 60, draw=False)
        if o["clip"] == "upread" and o["at"] == 2 and "Bumbot's leap" not in stills: stills["Bumbot's leap"] = snap()
        if i > 60 and w.st()["mode"] == "play": break
    at(w, 12, 130.6, "left"); b.wait(0.6); stills["left after the horn"] = snap()
    print(b.eval("window.__errors || []"), list(stills))
finally:
    b.close()
big = [f.resize((960, 540), 0) for f in frames]; big[0].save(HERE / "book8-play.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
for n, f in stills.items(): f.save(OUT / f"book8-{n.replace(' ', '-')}.png"); print(n, f.size)
