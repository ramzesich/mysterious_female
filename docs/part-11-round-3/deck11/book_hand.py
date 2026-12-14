"""The old lady's book taken as the honeymooners' (takesBook in src/world/honeymoon.js), from E with the mojito: book-hand.gif (the game's full view at 2x, every
other frame, its own pace) and book-hand.png (the moments, close, beside the couple's)."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 18); HERE = Path(__file__).resolve().parent
OL = f"{W}.story.oldLady"; film, marks = [], []


def record(b, until, every=4, n=1400, keep=lambda o: True):
    out = []
    for i in range(n):
        if i % every == 0:
            o = b.eval(f"(() => {{ const s = {S}, l = s.world.worldLayer ?? s.worldLayer, h = l.list.find(o => o.texture?.key === 'honeymoon-her'), k = l.list.find(o => o.texture?.key === 'oldlady-book' || o.texture?.key === 'book-4' && o.visible); return {{ x: s.player.x, y: s.player.y, hand: h?.visible ? h.frame.name : null, book: k?.visible ? [k.x, k.y, k.alpha] : null, clip: s.world.story.oldLady.clip, at: s.world.story.oldLady.at, carry: s.world.carry?.kind ?? null, T: s.world.story.wed?.T ?? null, sx: s.cameras.main.worldView.x, sy: s.cameras.main.worldView.y }}; }})()")
            if keep(o): out.append((i, o, walk.snap(b).convert("RGB")))
            else: b.advance(1 / 60, draw=False)
            if until(o): break
        else: b.advance(1 / 60, draw=False)
    return out


b = begin("?play&at=sundeck&did=morsow,bb5")
try:
    w = Walker(b); at(w, 12, 131.0, "left", "cocktail"); b.hold("left", 0.8); b.tap("e")
    lady = record(b, lambda o: o["clip"] == "doze", keep=lambda o: o["clip"] in ("back", "give", "nod", "doze") )
    print("books", b.eval(f"JSON.stringify({S}.save.books)"), b.eval("window.__errors || []"))
finally: b.close()
b = begin("?play&at=honeymoon9")
try:
    w = Walker(b); b.key("right", True)
    for i in range(200):
        b.advance(1 / 60, draw=False)
        if b.eval(f"(g => Math.abs(g.x - {S}.player.x))({W}.people.byId.npc_bride)") < 50: break
    b.key("right", False); b.tap("e")
    pair = record(b, lambda o: o["T"] is not None and o["T"] >= 8460 or False, n=900, keep=lambda o: (o["T"] or 0) > 7200)
    print("the couple's", len(pair))
finally: b.close()
last = None
for i, o, _ in lady:
    k = (o["clip"], o["at"], o["hand"], o["book"] and (round(o["book"][0] - o["x"], 1), round(o["y"] - o["book"][1], 1)), o["carry"])
    if k != last: print(f"  {i / 60:5.2f}", k, round(m(o["x"]), 2))
    last = k
for i, o, _ in pair: print("   c", round(o["T"]), o["hand"], o["book"] and (round(o["book"][0] - o["x"], 1), round(o["y"] - o["book"][1], 1)))
big = [f.resize((960, 540), 0) for _, _, f in lady]; big[0].save(HERE / "book-hand.gif", save_all=True, append_images=big[1:], duration=67, loop=0)
# The moments side by side: the couple's and the old lady's at the same point of her reach, then the tray.
def first(L, f): return next(x for x in L if f(x[1]))
def cut(x, left, right, Z=5):
    _, o, im = x; cx, fy = round(o["x"] - o["sx"]), round(o["y"] - o["sy"]); return im.crop((cx - left, fy - 66, cx + right, fy + 6)).resize(((left + right) * Z, 72 * Z), 0)
rows = [("the couple: her arm out", first(pair, lambda o: o["hand"] == 2), 20, 56), ("he lets go", first(pair, lambda o: (o["T"] or 0) >= 7800), 20, 56), ("to her chest", first(pair, lambda o: (o["T"] or 0) >= 8260), 20, 56), ("hers", pair[-1], 20, 56)]
own = [("the old lady: the tray away first", first(lady, lambda o: o["clip"] == "give" and o["carry"] is None), 56, 20), ("her arm out", first(lady, lambda o: o["hand"] == 2), 56, 20), ("she lets go", first(lady, lambda o: o["clip"] == "nod" and o["hand"] == 4), 56, 20), ("to her chest", first(lady, lambda o: o["clip"] == "nod" and o["hand"] == 2), 56, 20), ("hers", first(lady, lambda o: o["clip"] == "nod" and o["hand"] is None and o["book"]), 56, 20)]
s = Image.new("RGB", (5 * 384, 2 * 364), (20, 20, 28)); d = ImageDraw.Draw(s)
for r, L in enumerate((rows, own)):
    for n, (t, x, a, c) in enumerate(L):
        X, Y = (n + (1 if r == 0 else 0)) * 384, r * 364; s.paste(cut(x, a, c), (X, Y)); d.rectangle((X, Y, X + d.textlength(t, font=F) + 12, Y + 26), fill=(0, 0, 0)); d.text((X + 6, Y + 1), t, font=F, fill=(255, 255, 255))
s.save(HERE / "book-hand.png")
