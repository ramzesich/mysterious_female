"""Magnum's new pianist at his piano in place before it goes in (the user, 2026-12-05, E of four; his playing loop
`assets/source/people/pianist-raw/piano/clean/`): the old pianist and the old piano hidden, Magnum's props in their own
colours (the user's C), the pair's bench where the old one was (115.35 m), his loop at 8 a second; she stands forward of
the bar for scale. 20 frames a second from the renderer's snapshot.

    python docs/part-11-round-3/deck7/piano_preview.py
Into docs/part-11-round-3/deck7/piano-preview.gif (2x) and piano-preview.png (one frame, 3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
BOX = (int(X(111.0)), D7 - 100, int(X(119.4)), D7 + 6)
LEFT = X(115.35) - 2          # (the frame's left: its bench's first column, 2, at 115.35 m)


def main(cells='piano-cells', name='piano-preview'):
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?play&at=cork7", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(110.2)}, y: {D7}, route: 'inside'}}); {S}.player.setFlipX(false)")
        wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.load.spritesheet('pianocells', 'docs/part-11-round-3/deck7/' + '{cells}' + '.png', {{ frameWidth: 96, frameHeight: 64 }}); s.load.start(); }})()")
        for _ in range(50):
            if b.eval(f"{S}.textures.exists('pianocells')"):
                break
            wait(0.1)
        b.eval(f"""(() => {{ const s = {S}, w = s.world;
          s.children.list.concat(w.layer?.list ?? []).forEach(o => {{
            if (o.texture?.key === 'shipart' && /-lt$/.test(o.frame?.name) && o.x > {X(109)} && o.x < {X(130)} && Math.abs(o.y - {D7}) < 140)
              o.setFrame(o.frame.name.replace(/-lt$/, ''));
          }});
          const P = Object.values(w.people.byId);
          P.forEach(p => {{ if (p.x > {X(109)} && p.x < {X(130)}) p.washAt = {{ x: p.x, k: 0, wall: p.washAt?.wall ?? 0 }}; }});
          const old = w.people.byId['amb_pianist']; old.gone = true; w.people.refresh(); old.sprite.setVisible(false);
          w.things.find(t => t.id === 'prop_piano_mag').img.setVisible(false);
          const spr = s.add.sprite({LEFT}, {D7} + 1, 'pianocells', 0).setOrigin(0, 1).setDepth(s.DEPTH.decor + 0.11);
          w.add([spr]);
          const t0 = s.time.now;
          s.events.on('update', time => spr.setFrame(Math.floor((time - t0) / 125) % 8));
          s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 60});
        }})()""")
        wait(1.0)
        for _ in range(40):
            b.advance(1 / 20, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGB"))
        print("errors:", b.errors[-3:])
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    frames[0].resize((w * 3, h * 3), Image.NEAREST).save(OUT / f"{name}.png")


if __name__ == "__main__":
    main(*sys.argv[1:3]) if len(sys.argv) > 2 else main()
