"""Row 84, the technician's thump in his place at the printer (2026-12-03): each frame of
`assets/source/people/technician-raw/clips/thump/frames/` (64 px, the chair's middle at x 26, the floor on row 60) drawn in
the running game where his chair stands at the printer (his own sprite hidden), the whole printer desk drawn over him as
the game does there; from the renderer's snapshot.

    python docs/part-11-round-3/deck6/r84_thump.py
Into docs/part-11-round-3/deck6/r84-thump.gif (3x: his hands on his knees, the thump at 15 a second, his hands back on
his knees) and r84-thump.png (every frame, 4x).
"""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
FR = ROOT / "assets" / "source" / "people" / "technician-raw" / "clips" / "thump" / "frames"
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_tech_6')"
CX = 3870
LEFT, TOP = CX - 26, D6 - 60
BOX = (3820, D6 - 64, 3930, D6 + 4)


def main():
    n = len(list(FR.glob("*.png")))
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"""(() => {{ const s = {S}, m = {M}; s.player.setAlpha(0); s.viewOverride = 6; s.cameras.main.stopFollow();
            s.cameras.main.centerOn({CX + 20}, {D6 - 65});
            m.update = () => {{}}; m.p.sprite.setVisible(false); m.covers[1].setVisible(true); }})()""")
        wait(1.0)
        for k in range(n):
            key = f"thump-{k}"
            data = base64.b64encode((FR / f"{k}.png").read_bytes()).decode()
            b.eval(f"""new Promise(done => {{ const s = {S}, m = {M}; const put = () => {{
                window.__thumpPrev = s.add.image({LEFT}, {TOP}, '{key}').setOrigin(0, 0).setDepth(m.at); s.world.add([window.__thumpPrev]); done(true); }};
                s.textures.once('addtexture-{key}', put); s.textures.addBase64('{key}', 'data:image/png;base64,{data}'); }})""", settle=True)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
            b.eval("window.__thumpPrev.destroy()")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    Z = 4
    sheet = Image.new("RGB", (7 * (w * Z + 4), 2 * (h * Z + 4)), (255, 255, 255))
    for k, im in enumerate(shots):
        sheet.paste(im.resize((w * Z, h * Z), Image.NEAREST), ((k % 7) * (w * Z + 4), (k // 7) * (h * Z + 4)))
    sheet.save(OUT / "r84-thump.png")
    seq = [(shots[0], 600)] + [(f, 70) for f in shots[1:]] + [(shots[0], 600)]
    big = [f.resize((w * 3, h * 3), Image.NEAREST) for f, _ in seq]
    big[0].save(OUT / "r84-thump.gif", save_all=True, append_images=big[1:], duration=[t for _, t in seq], loop=0)


if __name__ == "__main__":
    main()
