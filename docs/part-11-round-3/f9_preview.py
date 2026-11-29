"""F9 (the user, 2026-11-29: of three ways to mend the lunch's hand-over, "1": he takes the tray, lifts the lid, takes
a bite, tucks the tray under his arm, hands her the card): the new clip over its own spot, before it is placed. The
running game gives the picture: she at arm's length with the lunch, he at his post; then her tray slides to his chest,
her arms come down, and the clip's frames (`assets/source/people/officer-raw/lunch/`: `lunch2/`, by `keys.py` and `process.py`) are laid where the game
would set them, his own sprite hidden. Run from the repo's root:

    python docs/part-11-round-3/f9_preview.py

Into docs/part-11-round-3/f9/lunch.gif (the clip at eight frames a second, the game's pixels three times) and
lunch.png (a strip of every second frame)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D4  # noqa: E402

OUT = Path(__file__).resolve().parent / "f9"
T = ROOT / "assets/source/people/officer-raw/lunch"
S, W = "window.__ship", "window.__ship.world"
O = f"{W}.people.byId.npc_officer"
WD, HT, K = 150, 100, 3
MID, FLOOR = 28, 70            # his middle's column and his feet's row in the clip's 80 x 72 frames
GAP = 28                       # px between their middles as she hands it over: her tray is then at his chest


def main():
    # (His frames from the built sheet: palettized and set in their cells as the game has them.)
    import json
    sheet_img = Image.open(ROOT / "assets/sprites/people.png").convert("RGBA")
    meta = json.load(open(ROOT / "assets/sprites/people.json"))
    cell, cols, an = meta["cell"], meta["cols"], meta["people"]["officer"]["anims"]
    built = lambda n: sheet_img.crop(((n % cols) * cell, (n // cols) * cell, (n % cols) * cell + cell, (n // cols) * cell + cell))
    take = [built(n) for n in an["take"]]
    L = [built(n) for n in an["lunch"]]
    lunch = Image.open(ROOT / "assets/source/people/officer-raw/lunch/tray.png").convert("RGBA")
    # (His frames in order, and how long each shows, ms; the clip's parts from `lunch2/marks.json`: he has it; his
    # other hand to the lid, the lid lifted; the lid gone; the sandwich to his mouth, bitten, twice round; the last
    # of it, his hand down; he chews on over the empty tray; the tray gone.)
    M = json.load(open(ROOT / "assets/source/people/officer-raw/lunch2/marks.json"))
    run = lambda k: list(range(M[k][0], M[k][1] + 1))
    seq = [(f, 90) for f in take] + [(L[0], 250)] + [(L[i], 125) for i in run("lid")] + [(L[M["open"]], 300)]
    seq += [(L[i], 125) for i in run("bite") + run("loop") + run("fin")] + [(L[i], 170) for i in run("chew")]
    seq += [(L[M["bare"]], 125)] + [(f, 90) for f in take[::-1]]
    NT = len(take)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=gangway&did=bb1", start=None)
        b.wait(1.0)
        b.eval(f"(p => {{ p.x = p.walk.a; p.dir = -1; p.pausedUntil = {S}.time.now + 600000; {W}.people.place(p); }})({W}.people.byId.haz_porter)")
        b.eval(f"{W}.carryBox.take('lunch')")
        ox, oy = b.eval(f"[{O}.x, {O}.y]")
        b.teleport(ox + GAP, D4)
        b.eval(f"{S}.player.setFlipX(true)")
        b.wait(1.0)
        b.eval(f"(c => {{ c.stopFollow(); c.centerOn({ox + 20}, {D4 - 40}); }})({S}.cameras.main)")
        # (His wish's bubble is off through the scene: in the game it goes as she hands the lunch over.)
        b.eval(f"{O}.bubble.unless = 'flag:bb1'")
        b.wait(0.3)
        cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        x0 = int(round(ox + 12 - cam[0])) - WD // 2
        y0 = int(round(D4 - cam[1])) - HT + 14
        shot = lambda: walk.snap(b).convert("RGBA")
        held = b.eval(f"{S}.worldLayer.list.filter(o => o.texture && (o.texture.key === 'tray' || o.texture.key === 'load-cloche') && o.visible && Math.abs(o.x - {S}.player.x) < 60 && Math.abs(o.y - {S}.player.y) < 80).map(o => [o.texture.key, o.getTopLeft().x, o.getTopLeft().y])")
        tx, ty = min(h[1] for h in held) - cam[0], min(h[2] for h in held) - cam[1]
        ex, ey = ox + 14 - lunch.width // 2 - cam[0], oy - 31 - lunch.height - cam[1]
        print("her tray at", (tx, ty), "his chest's place", (ex, ey), "she", b.eval(f"{S}.player.x") - ox, "px from him")
        a = shot()                                      # she holds it out, he stands at his post
        b.eval(f"{O}.sprite.setVisible(false)")
        b.wait(0.05)
        a2 = shot()                                     # the same, his own sprite hidden
        b.eval(f"{W}.carryBox.give(); {S}.pose('stand')")
        b.wait(0.05)
        d = shot()                                      # her arms down, the tray out of them, his sprite hidden
        b.eval(f"{O}.sprite.setVisible(true)")
        b.wait(0.05)
        e = shot()                                      # after: he at his post again, she standing
        px, py = int(round(ox - cam[0])) - cell // 2, int(round(oy - cam[1])) - cell
        frames, ms = [], []
        # (Is the game's own picture of him the sheet's idle, px for px? The preview is honest only if it is.)
        import numpy as np
        for k, n in enumerate(an["idle"]):
            t = a2.copy()
            t.alpha_composite(built(n), (px, py))
            df = (np.array(t.convert("RGB")).astype(int) - np.array(a.convert("RGB")).astype(int))
            print("idle frame", k, "px that differ from the game's picture of him:", int((abs(df).sum(-1) > 0).sum()))

        def add(img, t):
            frames.append(img.crop((x0, y0, x0 + WD, y0 + HT)).resize((WD * K, HT * K), Image.NEAREST))
            ms.append(t)

        for _ in range(5):
            add(a, 120)
        for n, (f, t) in enumerate(seq):
            if n < NT:
                # (His arm comes up under the tray, which is still in her hands, in front of him.)
                s = a2.copy()
                s.alpha_composite(f, (px, py))
                s.alpha_composite(lunch, (int(round(tx)), int(round(ty))))
            else:
                s = d.copy()
                s.alpha_composite(f, (px, py))
            add(s, t)
        for _ in range(8):
            add(e, 120)
        frames[0].save(OUT / "lunch.gif", save_all=True, append_images=frames[1:], duration=ms, loop=0, disposal=2)
        pick = frames[4:]
        cols = 9
        sheet = Image.new("RGB", (cols * WD, ((len(pick) + cols - 1) // cols) * HT), (20, 20, 28))
        for i, f in enumerate(pick):
            sheet.paste(f.resize((WD, HT), Image.NEAREST), ((i % cols) * WD, (i // cols) * HT))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / "lunch.png")
        print(len(frames), "pictures,", sum(t for _, t in seq), "ms of his frames")
    finally:
        b.close()


if __name__ == "__main__":
    main()
