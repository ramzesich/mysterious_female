"""80 (plan-the-rest §7f, "Deck 6 forward of the trunk"): the DJ's flight case in Bliss, 115.7 m, between the cocktail
table's stool and the speaker's stand. A preview in the running game before anything is placed: the case (the one made
for the aisle, `assets/source/things/tries/deck6/case.png`, trimmed, in its own colours as Bliss's props are) added to
the page as a solid would stand (its middle on the floor, the depth of deck 6's towel basket), she beside it; the
game's full view from the renderer's snapshot, and the spot enlarged.

    python docs/part-11-round-3/deck6/f80_case_preview.py [m]
Into docs/part-11-round-3/deck6/f80-case-view.png, f80-case-close.png.
"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = float(sys.argv[1]) if len(sys.argv) > 1 else 115.7


def main():
    case = Image.open(ROOT / "assets/source/things/tries/deck6/case.png").convert("RGBA")
    case = case.crop(case.getbbox())
    buf = io.BytesIO()
    case.save(buf, "PNG")
    data = base64.b64encode(buf.getvalue()).decode()
    x = exact_x(M)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"""new Promise(r => {{ const s = {S}; s.textures.once('addtexture', () => r(1)); s.textures.addBase64('f80case', 'data:image/png;base64,{data}'); }})""")
        b.eval(f"""(() => {{ const s = {S}, w = s.world, ref = w.solids.find(t => t.id === 'haz_basket_6').items[0];
            const img = s.add.image({x}, {D6}, 'f80case').setOrigin(0.5, 1).setDepth(ref.depth); w.add([img]); window.__f80 = img; }})()""")
        b.eval(f"{S}.spawnAt({{x: {x + 70}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1).setFlipX(true)")
        b.advance(1 / 60, draw=True)
        view = walk.snap(b).convert("RGB")
        view.save(OUT / "f80-case-view.png")
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        cx, cy = round(x - v[0]), round(D6 - v[1])
        box = (max(0, cx - 110), max(0, cy - 80), min(view.width, cx + 110), min(view.height, cy + 12))
        close = view.crop(box)
        close.resize((close.width * 4, close.height * 4), Image.NEAREST).save(OUT / "f80-case-close.png")
        print("case", case.size, "at", M, "m, x", x, "depth", b.eval("window.__f80.depth"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
