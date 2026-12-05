"""Row 87: the new kid in deck 9's swinging door (haz_swing_9), looking out both ways, at game px.
    python docs/part-11-round-3/deck6/r87_swing9.py  ->  r87-swing9.png (3x)"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D9, wait  # noqa: E402

S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_swing_9')"
OUT = Path(__file__).resolve().parent


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        x = b.eval(f"{M}.def.x")
        b.eval(f"{S}.spawnAt({{x: {x} + 160, y: {D9}, route: 'inside'}})")
        wait(1.0)
        for dx in (60, -60):
            b.eval(f"(m => {{ m.shut.setVisible(false); m.dark.setVisible(false); m.pic.setVisible(true); m.pic.setFrame({S}.cache.json.get('gags-meta').anims['door-burst'][2]); m.lookOut({dx}); }})({M})")
            b.eval(f"(c => {{ {S}.player.setAlpha(0); c.stopFollow(); c.centerOn({x}, {D9} - 60); }})({S}.cameras.main)")
            wait(0.3)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            ox, oy = int(x - v[0]), int(D9 - v[1])
            shots.append(img.crop((ox - 60, oy - 90, ox + 60, oy + 6)))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = shots[0].size
    out = Image.new("RGB", (w * 6 + 8, h * 3), "white")
    for i, s in enumerate(shots):
        out.paste(s.resize((w * 3, h * 3), Image.NEAREST), (i * (w * 3 + 8), 0))
    out.save(OUT / "r87-swing9.png")


if __name__ == "__main__":
    main()
