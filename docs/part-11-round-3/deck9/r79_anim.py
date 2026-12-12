"""Row 79's card players' loops in place (2026-12-12): each try's frames (`assets/source/things/tries/balc-cards/anim*/`,
the last, the pinned copy of the first, left out) brought to the game's size as the still is (`r79_preview.game_size`),
each frame drawn in the running game on deck 9's balcony 107.1 to 109.7 m at the still's place and depth (the doors'
signs hung, the rule's plant hidden) and shot from the renderer. Into r79-anim<k>.gif (3x, 150 ms a frame, the first
held 1.2 s) and r79-anim-frames.png (every try's frames at 4x, the balcony cut).

    python docs/part-11-round-3/deck9/r79_anim.py"""
import base64
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y  # noqa: E402
from r79_preview import game_size, X0, X1  # noqa: E402

OUT = Path(__file__).resolve().parent
SRC = ROOT / "assets/source/things/tries/balc-cards"
S = "window.__ship"
D9 = floor_y(9)
TRIES = {1: 16, 2: 16, 3: 12}


def main():
    frames = {k: [game_size(SRC / f"anim{k}/{i}.png") for i in range(n)] for k, n in TRIES.items()}
    shots = {k: [] for k in TRIES}
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X0 - 50}, y: {D9}, route: 'promenade'}})")
        b.wait(1.2)
        mid = (X0 + X1) / 2 + 3
        b.eval(f"""(() => {{ const s = {S};
            const all = []; const dig = l => l.forEach(o => {{ all.push(o); if (o.list) dig(o.list); }}); dig(s.children.list);
            all.filter(o => o.frame && /plant|towel/.test(o.frame.name) && o.x > {X0} && o.x < {X1} && Math.abs(o.y - {D9}) < 40)
                .forEach(o => o.setVisible(false));
            for (const x of [{X0 + 3}, {X1 + 3}]) s.world.add([s.add.image(x, {D9 - 76}, 'dnd-hanger').setOrigin(0.5, 0).setDepth(s.DEPTH.player + 0.32)]);
            window.__cards = s.add.image({mid}, {D9}, '__DEFAULT').setOrigin(0.5, 1).setDepth(s.DEPTH.exterior + 0.12);
            s.world.add([window.__cards]);
            const c = s.cameras.main; c.stopFollow(); c.centerOn({(X0 + X1) // 2}, {D9 - 60});
        }})()""")
        for k, fr in frames.items():
            for i, img in enumerate(fr):
                buf = io.BytesIO()
                img.save(buf, "PNG")
                key = f"cards{k}-{i}"
                data = base64.b64encode(buf.getvalue()).decode()
                b.eval(f"""new Promise(done => {{ const s = {S};
                    s.textures.once('addtexture-{key}', () => {{ window.__cards.setTexture('{key}'); done(true); }});
                    s.textures.addBase64('{key}', 'data:image/png;base64,{data}'); }})""", settle=True)
                b.advance(1 / 60, draw=False)
                snap = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                shots[k].append(snap.crop((int(X0 - 40 - v[0]), int(D9 - 100 - v[1]), int(X1 + 40 - v[0]), int(D9 + 6 - v[1]))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    for k, sh in shots.items():
        sh = sh[:-1]                     # (the pinned copy of the first frame)
        big = [s.resize((s.width * 3, s.height * 3), Image.NEAREST) for s in sh]
        big[0].save(OUT / f"r79-anim{k}.gif", save_all=True, append_images=big[1:], duration=[1200] + [150] * (len(big) - 1), loop=0)
    rows = []
    for k, sh in shots.items():
        cut = [s.crop((40, 40, s.width - 40, s.height)) for s in sh[:-1]]
        row = Image.new("RGB", (sum(c.width + 2 for c in cut) * 4, cut[0].height * 4), (40, 40, 40))
        x = 0
        for c in cut:
            row.paste(c.resize((c.width * 4, c.height * 4), Image.NEAREST), (x, 0))
            x += (c.width + 2) * 4
        rows.append(row)
    sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 12 for r in rows)), (40, 40, 40))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 12
    sheet.save(OUT / "r79-anim-frames.png")
    print(OUT / "r79-anim-frames.png")


if __name__ == "__main__":
    main()
