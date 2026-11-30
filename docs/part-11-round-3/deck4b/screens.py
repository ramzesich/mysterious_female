"""Deck 4's fill, the GIFs' backgrounds: the game's own screen (480 x 270, the renderer's snapshot halved) at each spot,
the deck cut open, she hidden, the washed tourist who stood at 24 m hidden (42 replaces him). Its left edge at the
metre given, the floor line on row 200."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import playtest as pt
import walk
from playtest import exact_x as x_of, floor_y

OUT = Path(__file__).parent / "screens"
OUT.mkdir(exist_ok=True)
SPOTS = {"42": 22.0, "49": 82.0, "44": 148.0, "45": 171.2, "46": 184.0, "47": 203.0}
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play", start=None)
    b.wait(1.0)
    b.eval(f"{walk.S}.player.setAlpha(0)")
    b.eval(f"(() => {{ const p = {walk.W}.people.list.find(q => q.id === 'amb_lost'); if (p) {{ p.gone = true; p.sprite.setVisible(false); }} return !!p; }})()")
    fy = floor_y(4)
    for name, m in SPOTS.items():
        x = int(x_of(m))
        b.eval(f"(() => {{ const s = {walk.S}, c = s.cameras.main; s.viewOverride = 4; c.stopFollow(); c.centerOn({x + 240}, {fy - 65}); }})()")
        b.wait(2.0)
        img = walk.snap(b)
        sx, sy = walk.js(b, f"[{walk.S}.cameras.main.worldView.x, {walk.S}.cameras.main.worldView.y]")
        print(name, "view at", sx, sy, "left edge m", round((sx - 480) / 48, 3), "floor row", fy - sy)
        img.save(OUT / f"{name}.png")
finally:
    b.close()
