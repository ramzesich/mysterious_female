"""Row 83, the technician (try a, the user's choice, 2026-12-03: "The candidate sits on his chair, doesn't he?"):
three seated tries (`assets/source/people/technician-raw/seated/s1..s3.png`) built as the people's build builds a
seated figure (on the palette, shrunk 0.8, the feet on the cell's bottom row) and set in the forward chair, his desk's,
as the surfer sits in hers (her sprite's place, depth and covers, 84 px forward), in the running game's own picture
(the renderer's snapshot). One panel a try, the surfer beside him.

    python docs/part-11-round-3/deck6/r83_seated.py
Into docs/part-11-round-3/deck6/r83-seated.png (3x).
"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import build_people as bp  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets" / "source" / "people" / "technician-raw" / "seated"
S = "window.__ship"
P = f"{S}.world.people.byId['amb_surfer']"
TRIES = ["s1", "s2", "s3"]
X0, X1 = 3540, 3990


def frame(name):
    img = bp.shrunk(bp.palettize(Image.open(SRC / f"{name}.png").convert("RGBA")), 0.8)
    return bp.cell_of(img, bp.lowest_row(img), False)


def main():
    b = pt.Browser(stepped=True)
    panels = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"{S}.player.setAlpha(0); {S}.viewOverride = 6; {S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({(X0 + X1) // 2}, {D6 - 65})")
        wait(2.0)
        for name in TRIES:
            buf = io.BytesIO()
            frame(name).save(buf, "PNG")
            data = base64.b64encode(buf.getvalue()).decode()
            key = f"preview:tech-{name}"
            b.eval(f"""new Promise(done => {{ const s = {S}, p = {P}; const put = () => {{
                const t = s.add.sprite(p.sprite.x - 84, p.sprite.y, '{key}').setOrigin(p.sprite.originX, p.sprite.originY)
                    .setDepth(p.sprite.depth).setFlipX(p.sprite.flipX);
                const cov = p.coverPics.map(c => s.add.image(c.x - 84, c.y, c.texture.key, c.frame.name).setOrigin(c.originX, c.originY).setDepth(c.depth).setFlipX(c.flipX));
                s.world.add([t, ...cov]); window.__prev = [t, ...cov]; done(true); }};
                if (s.textures.exists('{key}')) put(); else {{ s.textures.once('addtexture-{key}', put); s.textures.addBase64('{key}', 'data:image/png;base64,{data}'); }} }})""", settle=True)
            b.advance(0.2, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            fy = D6 - v[1]
            panels.append((name, img.crop((int(X0 - v[0]), int(fy - 90), int(X0 - v[0]) + (X1 - X0) // 2 + 10, int(fy + 6)))))
            b.eval("window.__prev.forEach(o => o.destroy())")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    Z = 3
    w, h = panels[0][1].size
    out = Image.new("RGB", (w * Z, len(panels) * (h * Z + 14)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (name, im) in enumerate(panels):
        out.paste(im.resize((w * Z, h * Z), Image.NEAREST), (0, k * (h * Z + 14)))
        d.text((4, k * (h * Z + 14) + h * Z + 1), name, fill=(0, 0, 0))
    out.save(OUT / "r83-seated.png")


if __name__ == "__main__":
    main()
