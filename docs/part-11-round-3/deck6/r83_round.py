"""Row 83, the technician's whole round (2026-12-03), in the running game's picture (the renderer's snapshot):
typing at his desk; the swivel (his hands down to his knees, through his back to us); the push and the glide back
first to the printer's spot (x 3870), his feet down; the swivel with his hands on his knees to face the printer; a
moment there (the user: "Let him just sit there for a moment, and then roll back"); the push mirrored and the glide
back first to 18 px past his spot (x 3600: his knees clear of his desk), his feet down, his hands up to the keys,
and the glide in (18 px); typing. Behind his desk's near part at his desk (3.12), over the other stations rolling (3.13).

    python docs/part-11-round-3/deck6/r83_round.py
Into docs/part-11-round-3/deck6/r83-round.gif (2x; the waits shortened) and r83-round.png (every 5th frame, 2x).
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
DESK, PRINTER, PAST = 3618, 3870, 3600
DX = [0, 3, 9, 15, 18, 21, 22, 22, 21]
SPEED, EASE, STEP = 144.0, 0.35, 0.04      # (3 m/s: the user, "Make him roll a little faster"; 2.6 m/s before)
BOX = (3550, 1196, 3960, 1286)
AT, ROLL = 3.12, 3.13


def glide(x0, x1, pic, mid, depth=lambda x: ROLL):
    out, x, v, way = [], x0, SPEED, 1 if x1 > x0 else -1
    while (x1 - x) * way > 0:
        if abs(x1 - x) <= v * EASE / 2:
            v = max(20.0, v - SPEED * STEP / EASE)
        x = x + way * v * STEP
        x = min(x, x1) if way > 0 else max(x, x1)
        out.append((pic, round(x), mid, 40, depth(x)))
    return out


def plan():
    seq = []
    for _ in range(3):
        seq += [(f"type/{i}.png", DESK, 26, 120, AT) for i in range(4)]
    seq += [(f"turn-8/{i}.png", DESK, 26, 40, AT) for i in range(13)] + [("turn-8/12.png", DESK, 26, 200, AT)]
    seq += [(f"push/{i}.png", DESK + DX[i], 42, 40, ROLL) for i in range(1, 6)]
    seq += glide(DESK + DX[5], PRINTER, "push/6.png", 42)
    seq += [(f"push/{i}.png", PRINTER, 42, 60, ROLL) for i in (5, 4, 3, 2, 1, 0)]
    # (At the printer's desk he is behind it, the whole desk drawn again over him, its top over his hands on his knees (the
    # user: "the printer table has to obscure him, the same way as his own desk does", "His hands should be obscured as
    # well"): from his swivel to face it until his legs are
    # out from under it, the chair 24 px forward of his spot, before he reaches the next station.)
    seq += [(f"turnk-1/{i}.png", PRINTER, 26, 40, AT) for i in range(13)] + [("turnk-1/12.png", PRINTER, 26, 1000, AT)]
    seq += [(f"push-aft/{i}.png", PRINTER - DX[i], 42, 40, AT) for i in range(1, 6)]
    seq += glide(PRINTER - DX[5], PAST, "push-aft/6.png", 42, lambda x: AT if x > PRINTER - 24 else ROLL)
    seq += [(f"push-aft/{i}.png", PAST, 42, 60, ROLL) for i in (5, 4, 3, 2, 1, 0)]
    seq += [(f"lift/{i}.png", PAST, 26, 70, ROLL) for i in range(5)]
    n = 8
    seq += [("lift/4.png", round(PAST + (DESK - PAST) * k / n), 26, 40, AT) for k in range(1, n + 1)]
    for _ in range(3):
        seq += [(f"type/{i}.png", DESK, 26, 120, AT) for i in range(4)]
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
            const walk = o => {{ if (!o) return; if (o.frame && o.frame.name === 'office-chair-side-w20' && o.x === {DESK}) o.setVisible(false); (o.list || []).forEach(walk); }};
            s.children.list.forEach(walk);
            const cov = s.add.image({DESK + 26}, {D6}, 'shipart', 'cafe-desk-under-w20').setOrigin(0.5, 1).setDepth(3.125);
            const cov2 = s.add.image({PRINTER + 26}, {D6}, 'shipart', 'cafe-desk-bare-w20').setOrigin(0.5, 1).setDepth(3.125);
            s.world.add([cov, cov2]); }})()""")
        wait(2.0)
        for k, f in enumerate(files):
            data = base64.b64encode((CLIPS / f).read_bytes()).decode()
            b.eval(f"""new Promise(done => {{ const s = {S}; s.textures.once('addtexture-tech{k}', () => done(true));
                s.textures.addBase64('tech{k}', 'data:image/png;base64,{data}'); }})""", settle=True)
        b.eval(f"(() => {{ const s = {S}; window.__techRoll = s.add.image(0, 0, 'tech0').setOrigin(0, 0); s.world.add([window.__techRoll]); }})()")
        for f, cx, mid, ms, depth in seq:
            k = files.index(f)
            b.eval(f"window.__techRoll.setTexture('tech{k}').setPosition({cx - mid}, {D6 - 60}).setDepth({depth})")
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            shots.append((img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))), ms))
        print("errors:", b.eval("window.__errors || []"), "frames", len(shots))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [s.resize((w * 2, h * 2), Image.NEAREST) for s, _ in shots]
    big[0].save(OUT / "r83-round.gif", save_all=True, append_images=big[1:], duration=[ms for _, ms in shots], loop=0)
    pick = big[::5] + [big[-1]]
    sheet = Image.new("RGB", (w * 2 * 2 + 4, ((len(pick) + 1) // 2) * (h * 2 + 2)), (255, 255, 255))
    for i, im in enumerate(pick):
        sheet.paste(im, ((i % 2) * (w * 2 + 4), (i // 2) * (h * 2 + 2)))
    sheet.save(OUT / "r83-round.png")


if __name__ == "__main__":
    main()
