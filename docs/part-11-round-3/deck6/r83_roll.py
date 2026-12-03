"""Row 83, the technician's roll from his desk to the printer's (2026-12-03), in the running game's picture (the
renderer's snapshot): facing forward, his hands on his knees (`push/0`), he pushes off (push frames 1 to 5, 25 a second,
the chair moved by the clip's own `DX` so his feet stay on the floor), glides back first at 2.6 m/s (frame 6 held, easing
to a stop over the last 0.35 s) to the printer's spot (x 3870), lets his feet down (push frames 5 to 0), and swivels to
face the printer (the approved swivel backwards). The map's chair at his desk hidden, the desk's near part over his legs
there; he is drawn over the other stations as he passes (3.13).

    python docs/part-11-round-3/deck6/r83_roll.py
Into docs/part-11-round-3/deck6/r83-roll.gif (2x) and r83-roll.png (every 4th frame, 2x).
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
CLIPS = ROOT / "assets" / "source" / "people" / "technician-raw" / "clips"
S = "window.__ship"
X0, X1 = 3618, 3870
DX = [0, 3, 9, 15, 18, 21, 22, 22, 21]
SPEED, EASE, STEP = 125.0, 0.35, 0.04
BOX = (3560, 1196, 3960, 1286)


def plan():
    """(file, chair x, canvas chair-middle x, ms) per GIF frame."""
    seq = [("push/0.png", X0, 42, 400)]
    for i in range(1, 6):
        seq.append((f"push/{i}.png", X0 + DX[i], 42, 40))
    x, v = X0 + DX[5], SPEED
    while x < X1:
        left = X1 - x
        stop = v * EASE / 2                        # (the distance an even ease to 0 over EASE takes)
        if left <= stop:
            v = max(20.0, v - SPEED * STEP / EASE)
        x = min(X1, x + v * STEP)
        seq.append(("push/6.png", round(x), 42, 40))
    for i in (5, 4, 3, 2, 1, 0):
        seq.append((f"push/{i}.png", X1, 42, 60))
    seq.append(("push/0.png", X1, 42, 300))
    for i in range(12, -1, -1):
        seq.append((f"turn-8/{i}.png", X1, 26, 40))
    seq.append(("turn-8/0.png", X1, 26, 900))
    return seq


def main():
    seq = plan()
    files = sorted({f for f, *_ in seq})
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"""(() => {{ const s = {S}; s.player.setAlpha(0); s.viewOverride = 6; s.cameras.main.stopFollow();
            s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D6 - 65});
            const walk = o => {{ if (!o) return; if (o.frame && o.frame.name === 'office-chair-side-w20' && o.x === {X0}) o.setVisible(false); (o.list || []).forEach(walk); }};
            s.children.list.forEach(walk);
            const cov = s.add.image({X0 + 26}, {D6}, 'shipart', 'cafe-desk-under-w20').setOrigin(0.5, 1).setDepth(3.125); s.world.add([cov]); }})()""")
        wait(2.0)
        for k, f in enumerate(files):
            data = base64.b64encode((CLIPS / f).read_bytes()).decode()
            b.eval(f"""new Promise(done => {{ const s = {S}; s.textures.once('addtexture-tech{k}', () => done(true));
                s.textures.addBase64('tech{k}', 'data:image/png;base64,{data}'); }})""", settle=True)
        b.eval(f"(() => {{ const s = {S}; window.__techRoll = s.add.image(0, 0, 'tech0').setOrigin(0, 0).setDepth(3.13); s.world.add([window.__techRoll]); }})()")
        for f, cx, mid, ms in seq:
            k = files.index(f)
            b.eval(f"window.__techRoll.setTexture('tech{k}').setPosition({cx - mid}, {D6 - 60})")
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append((img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))), ms))
        print("errors:", b.eval("window.__errors || []"), "frames", len(shots))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [s.resize((w * 2, h * 2), Image.NEAREST) for s, _ in shots]
    big[0].save(OUT / "r83-roll.gif", save_all=True, append_images=big[1:], duration=[ms for _, ms in shots], loop=0)
    pick = big[::4] + [big[-1]]
    sheet = Image.new("RGB", (w * 2, len(pick) * (h * 2 + 2)), (255, 255, 255))
    for i, im in enumerate(pick):
        sheet.paste(im, (0, i * (h * 2 + 2)))
    sheet.save(OUT / "r83-roll.png")


if __name__ == "__main__":
    main()
