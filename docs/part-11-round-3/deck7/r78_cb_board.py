"""CB's storyboard (2026-12-06): the tarp's flap catching her on the boat walkway, composed over the bay as the renderer
draws it (r78_tarp_loop.py's two shots: the railing kept in front), the tarp's approved frames and her own sheet's frames
at their places; the canvas on her head drawn flat by rule (a rough of what the clip will show). The case she meets
first: running aft from the walkway's ladder (125 m), into the flapping tip. Into docs/part-11-round-3/deck7/
r78-cb-board.png (3x).

    python docs/part-11-round-3/deck7/r78_cb_board.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import r78_tarp_loop as T  # noqa: E402

OUT = Path(__file__).resolve().parent
FR = ROOT / "assets" / "source" / "things" / "tarp" / "frames"
meta = json.load(open(ROOT / "assets/sprites/her.json"))
sheet = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
CELL, COLS = meta["cell"], meta["cols"]
MID, DARK, OUTL = (150, 145, 102, 255), (118, 114, 78, 255), (39, 37, 25, 255)


def her(clip, i):
    n = meta["anims"][clip][i]
    return sheet.crop(((n % COLS) * CELL, (n // COLS) * CELL, (n % COLS + 1) * CELL, (n // COLS + 1) * CELL))


def main():
    a, m = T.shots()
    mp = m.load()
    front = Image.new("L", a.size, 0)
    fp = front.load()
    ox, oy = T.LEFT - T.L, (T.D7 - 80) - T.TOP
    for y in range(a.height):
        for x in range(a.width):
            if ox <= x < ox + 256 and oy <= y < oy + 80 and mp[x, y] != (255, 0, 255):
                fp[x, y] = 255
    floor = oy + 79                     # the floor row in the shot
    tip = ox + 2                        # the flap's reach (flutter-1's tip)

    def panel(tarp, pose, cx, wrap=None, note=""):
        t = a.copy()
        t.alpha_composite(Image.open((FR.parent / "board-bare.png") if tarp == "bare" else (FR / f"{tarp}.png")).convert("RGBA"), (ox, oy))
        t.alpha_composite(her(*pose), (cx - CELL // 2, floor - CELL + 1 + 1))
        if wrap:
            d = ImageDraw.Draw(t)
            hx, hy = cx + wrap[0], floor - wrap[1]
            d.polygon([(ox + 100, oy + 40), (hx + 6, hy - 6), (hx + 6, hy + 6), (ox + 100, oy + 52)], fill=MID, outline=OUTL)
            d.ellipse([hx - 11, hy - 10, hx + 9, hy + 12], fill=MID, outline=OUTL)
            d.line([(hx - 8, hy + 2), (hx + 4, hy - 4)], fill=DARK)
        t.paste(a, (0, 0), front)
        return t, note

    P = [panel("flutter-3", ("run", 2), tip - 46, note="1. she runs aft at the flapping canvas"),
         panel("flutter-1", ("run", 5), tip - 9, note="2. the tip slaps across her face"),
         panel("bare", ("hit", 1), tip - 7, wrap=(1, 50), note="3. it wraps her head: she stops dead"),
         panel("bare", ("reel", 2), tip - 16, wrap=(-2, 49), note="4. blind, she staggers back, tugging"),
         panel("settle-b-2", ("start-back", 3), tip - 18, note="5. she pulls it off; it whips back"),
         panel("settle-b-5", ("hair", 3), tip - 18, note="6. it settles; she smooths her hair. Then her checkpoint")]
    Z = 3
    w, h = a.width * Z, a.height * Z
    out = Image.new("RGB", (w * 2 + 8, (h + 16) * 3), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (t, note) in enumerate(P):
        x, y = (k % 2) * (w + 8), (k // 2) * (h + 16)
        out.paste(t.convert("RGB").resize((w, h), Image.NEAREST), (x, y))
        d.text((x + 3, y + h + 2), note, fill=(0, 0, 0))
    out.save(OUT / "r78-cb-board.png")


if __name__ == "__main__":
    main()
