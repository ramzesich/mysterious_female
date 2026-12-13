"""Deck 9's five, how far each is washed: in her dash, and stood aside for her with a load; read in the running game as she goes by
(r34-washes.png: the dash over, the load under)."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt, walk  # noqa: E402
OUT = Path(__file__).resolve().parent; S = "window.__ship"; tiles = []
b = pt.Browser(stepped=True, closeups=False)
try:
    for pid, at in (("haz_waltz_9_1", "waltz9"), ("haz_officer_9_1", "officer9"), ("haz_scooter_9_1", "scooter9"), ("haz_breakfast_9", "service9"), ("haz_capekid_9_1", "capekid9")):
        b.open(f"?play&at={at}&cards=all&tangerines=infinite&stay", start=None); b.wait(1.0)
        P = f"{S}.world.people.byId['{pid}']"
        got = []
        for how in ("dash", "load"):
            top, img = 0, None
            if how == "load":
                b.open(f"?play&at={at}&cards=all&tangerines=infinite&stay", start=None); b.wait(1.0); b.eval(f"{S}.world.carryBox.take('lunch')"); b.wait(0.3)
            for side in (-1, 1):
                if how == "load" and side == 1: break
                b.eval(f"{S}.player.body.reset({P}.x + {(70 if how == 'dash' else 90) * side}, 848)"); b.wait(0.1)
                key = "right" if side < 0 else "left"; b.key(key, True)
                if how == "dash": b.tap("d")
                for i in range(50 if how == "dash" else 110):
                    b.advance(1 / 60, draw=False); k, here = b.eval(f"[{P}.washK ?? 0, Math.abs({S}.player.x - {P}.x)]")
                    if i in (30, 60) and img is None or (k > top + 0.004 and here < 60):
                        top = max(top, k); f = walk.snap(b); x, vx, vy = b.eval(f"[{P}.x, {S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); img = f.crop((int(x - vx) - 48, int(848 - vy) - 84, int(x - vx) + 48, int(848 - vy) + 8))
                b.key(key, False); b.wait(2.5 if how == "dash" else 0.2)
            got.append(round(top, 3)); tiles.append(img)
        print(f"{pid:18s} in her dash {got[0]}   aside for a load {got[1]}")
    s = Image.new("RGB", (5 * 98, 2 * 94), (20, 20, 28))
    for i, t in enumerate(tiles):
        if t: s.paste(t, (i // 2 * 98, i % 2 * 94))
    s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(OUT / "r34-washes.png")
finally: b.close()
