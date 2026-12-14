"""Four looks at the built errand: her wish, the bar with the mojito, what is left without the mojito given, the far side."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image  # noqa: E402
b = begin()
try:
    w = region8(b)
    at(w, 12, 131.9, "left"); w.go("left", 125, secs=4, e=False); b.wait(0.9); w.shot("b1-wish")
    b.tap("e"); b.wait(0.3); w.note(w.st(), "E empty-handed")
    at(w, 12, 125.4, "right"); w.go("right", 130, secs=3, e=False); b.wait(0.8); w.shot("b2-far-side")
    at(w, 11, 153.2, "right"); b.wait(0.3); w.shot("b3-bar")
    w.go("right", 155.3, secs=4); b.tap("e"); b.wait(0.3); w.go("right", 157.4, secs=4); w.shot("b4-tray")
    b.eval(f"{W}.carryBox.drop()")
    b.eval(f"{W}.story.P.setFlag('horn')"); b.wait(0.5)
    at(w, 12, 131.6, "left"); b.wait(0.5); w.shot("b5-left")
    w.go("left", 129.0, secs=3, e=False); b.wait(0.4); w.shot("b6-at-it"); b.tap("e"); b.wait(0.5)
    print(b.eval(f"JSON.stringify([{S}.save.books, {S}.save.verbs, {S}.save.collected.filter(c => c.startsWith('tan_12'))])"))
    w.go("left", 126.0, secs=4, e=False); b.wait(0.3)
    b.tap("e")
    print(b.eval(f"JSON.stringify([{S}.save.books, {S}.save.verbs, {S}.save.collected.filter(c => c.startsWith('tan_12'))])"))
    at(w, 11, 154.0); print("bar after the horn", b.eval(f"{W}.shown({W}.things.find(t => t.id === 'src_cocktail'))"))
    print(b.eval("window.__errors || []"))
finally:
    b.close()
n = ["b1-wish", "b2-far-side", "b3-bar", "b4-tray", "b5-left", "b6-at-it"]
s = Image.new("RGB", (964, 3 * 274), (20, 20, 28))
for i, k in enumerate(n): s.paste(Image.open(OUT / f"{k}.png"), (i % 2 * 484, i // 2 * 274))
s.save(OUT.parent / "ck-built.png")
