"""Row 83, the technician's clips in his place (2026-12-03): each frame of a clip (`assets/source/people/technician-raw/
clips/<clip>/`, him in his own chair) drawn in the running game where his desk's chair stands (the map's chair hidden,
the desk's near part over his legs as over the surfer's), from the renderer's snapshot.

    python docs/part-11-round-3/deck6/r83_clips.py type-1 turn-1 [...]
Into docs/part-11-round-3/deck6/r83-clips.png (every frame, 3x) and r83-clips.gif (typing, the turn to face forward,
a hold, the turn back, typing; 2x).
"""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
CLIPS = ROOT / "assets" / "source" / "people" / "technician-raw" / "clips"
S = "window.__ship"
CX, LEFT, TOP = 3618, 3592, 1220          # (his chair's middle; the clip canvas's top left: chair middle at 26, floor row 60)
BOX = (3580, 1200, 3680, 1286)


def frames(clip):
    d = CLIPS / clip
    return [d / f"{i}.png" for i in range(len(list(d.glob("*.png"))))]


def main():
    clips = sys.argv[1:] or ["type-1", "turn-1"]
    b = pt.Browser(stepped=True)
    shots = {}
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"""(() => {{ const s = {S}; s.player.setAlpha(0); s.viewOverride = 6; s.cameras.main.stopFollow();
            s.cameras.main.centerOn({CX + 40}, {D6 - 65});
            const walk = o => {{ if (!o) return; if (o.frame && o.frame.name === 'office-chair-side-w20' && o.x === {CX}) o.setVisible(false); (o.list || []).forEach(walk); }};
            s.children.list.forEach(walk);
            const cov = s.add.image({CX + 26}, {D6}, 'shipart', 'cafe-desk-under-w20').setOrigin(0.5, 1).setDepth(3.125); s.world.add([cov]); }})()""")
        wait(2.0)
        for clip in clips:
            for k, path in enumerate(frames(clip)):
                key = f"preview:{clip}-{k}"
                data = base64.b64encode(path.read_bytes()).decode()
                b.eval(f"""new Promise(done => {{ const s = {S}; const put = () => {{
                    window.__techPrev = s.add.image({LEFT}, {TOP}, '{key}').setOrigin(0, 0).setDepth(3.12); s.world.add([window.__techPrev]); done(true); }};
                    s.textures.once('addtexture-{key}', put); s.textures.addBase64('{key}', 'data:image/png;base64,{data}'); }})""", settle=True)
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                shots[(clip, k)] = img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1])))
                b.eval("window.__techPrev.destroy()")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    n = max(k for _, k in shots) + 1
    Z = 3
    sheet = Image.new("RGB", (n * (w * Z + 4), len(clips) * (h * Z + 14)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for r, clip in enumerate(clips):
        for (c, k), im in shots.items():
            if c == clip:
                sheet.paste(im.resize((w * Z, h * Z), Image.NEAREST), (k * (w * Z + 4), r * (h * Z + 14)))
        d.text((2, r * (h * Z + 14) + h * Z + 1), clip, fill=(0, 0, 0))
    sheet.save(OUT / "r83-clips.png")
    # The GIF: typing twice (10 a second), the turn (8 frames in 0.5 s), hold 0.6 s, the turn back, typing.
    seq = []
    tc = next((c for c in clips if c.startswith("turn")), None)
    ty = next((c for c in clips if c.startswith("type")), None)
    if ty and tc:
        typ = [shots[(ty, k)] for k in range(max(k for c, k in shots if c == ty) + 1)]
        turn = [shots[(tc, k)] for k in range(max(k for c, k in shots if c == tc) + 1)]
        step = round(500 / (len(turn) - 1) / 10) * 10      # (the turn in about 0.5 s)
        seq = [(f, 120) for f in typ * 4] + [(f, step) for f in turn[1:]] + [(turn[-1], 600)] + \
              [(f, step) for f in turn[::-1][1:]] + [(f, 120) for f in typ * 4]
    if seq:
        big = [f.resize((w * 2, h * 2), Image.NEAREST) for f, _ in seq]
        big[0].save(OUT / "r83-clips.gif", save_all=True, append_images=big[1:], duration=[t for _, t in seq], loop=0)


if __name__ == "__main__":
    main()
