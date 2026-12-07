"""Row 50's rough's ground: the casino from 155 to 168.5 m with her and the cowboy out of the picture, at 1x, into
r50-bg.png.

    python docs/part-11-round-3/deck7/r50_bg.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

S = "window.__ship"
L, R = int(X(155)), int(X(168.5))


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        pt.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(160.2)}, y: {D7}}})")
        pt.wait(1.0)
        a = Image.new("RGB", (R - L, 144))
        for lo, hi in ((155, 161.75), (161.75, 168.5)):
            b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; c.stopFollow(); c.centerOn({X((lo + hi) / 2)}, {D7 - 60});"
                   f" s.player.setAlpha(0); const p = s.world.people.byId['amb_player_cowboy']; p.sprite.setAlpha(0); }})()")
            b.advance(0.2, draw=False)
            b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.world.people.byId['amb_player_cowboy'].sprite.setAlpha(0); }})()")
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, x1 = int(X(lo)), int(X(hi))
            a.paste(img.crop((int(x0 - v[0]), int(D7 - 136 - v[1]), int(x1 - v[0]), int(D7 + 8 - v[1]))), (x0 - L, 0))
        p = b.eval(f"(p => [p.x, p.sprite.x, p.sprite.y, p.sprite.depth, p.sprite.frame.name, p.sprite.flipX])({S}.world.people.byId['amb_player_cowboy'])")
        print(p, L, D7, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    a.save(Path(__file__).with_name("r50-bg.png"))


if __name__ == "__main__":
    main()
