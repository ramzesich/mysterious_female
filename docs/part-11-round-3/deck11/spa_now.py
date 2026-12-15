"""The spa from the ship's wall to the studio as it is (31 to 66 m): the game's own full views side by side, at 2x: spa-now.png"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11)
b = pt.Browser(stepped=True); HERE = Path(__file__).resolve().parent
try:
    b.open("?reset&play&at=spa&did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all", start=None); b.wait(0.5)
    for m in (33.0, 39.0, 49, 59):
        b.teleport(pt.exact_x(m), Y); b.wait(1.6)
        p = walk.snap(b).convert("RGB"); print(m, p.size, b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y, {S}.player.x]"))
        p.save(HERE / f"spa-now-{int(m)}.png")
    print(b.eval(f"{S}.worldLayer.list.filter(o => o.visible && o.frame && Math.abs(o.y - {Y}) < 130 && o.x > 1980 && o.x < 2420).map(o => [o.texture.key, o.frame.name, Math.round(o.x*10)/10, Math.round(o.y*10)/10, o.displayWidth, o.displayHeight, o.originY, o.depth].join(' ')).join('\\n')"))
finally:
    b.close()
