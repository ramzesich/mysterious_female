"""Where the old lady's two tangerines could go (the user, 2026-12-14): the aft ends of the decks and the ball pit, as the game has them."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image  # noqa: E402
b = begin("?reset&play&cards=all")
try:
    rows = []
    for deck, a, z in ((8, 196, 248), (9, 196, 246), (10, 190, 243)):
        b.eval(f"{S}.player.setAlpha(0)")
        im = walk.panorama(b, deck, a, z)
        rows.append(walk.rows_of(im, a, width=1200, label=f"deck {deck}, {a} to {z} m"))
    s = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 8 for r in rows)), (20, 20, 28)); y = 0
    for r in rows: s.paste(r, (0, y)); y += r.height + 8
    s.save(OUT / "tan-aft.png"); print(s.size)
finally:
    b.close()
