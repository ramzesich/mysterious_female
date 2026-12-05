"""Magnum's wash, three strengths in the running game (the user, 2026-12-05: "Reduce the wash of the props and NPC's"):
today's 12%, 6% (the theatre's), and its props' own colours (Bliss's, La Cucina's, Cagney's), the barman and the pianist
with them. 0 and 12 drawn by the game (the props' `-lt` frames swapped for their own, the people's wash set to 0);
6 their mean (both are straight mixes toward the wall).

    python docs/part-11-round-3/deck7/mag_wash.py
Into docs/part-11-round-3/deck7/mag-wash.png (2x, three rows).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
BOX = (int(X(109.8)), D7 - 128, int(X(119.6)), D7 + 6)


def shot(b):
    img = walk.snap(b)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))).convert("RGB")


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?play&at=cork7", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(131.5)}, y: {D7}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 60}); }})()")
        wait(0.5)
        a = shot(b)
        b.eval(f"""(() => {{ const s = {S};
          s.children.list.concat(s.world.layer?.list ?? []).forEach(o => {{
            if (o.texture?.key === 'shipart' && /-lt$/.test(o.frame?.name) && o.x > {BOX[0]} && o.x < {BOX[2]} && Math.abs(o.y - {D7}) < 140)
              o.setFrame(o.frame.name.replace(/-lt$/, ''));
          }});
          const P = s.world.people.list ?? Object.values(s.world.people.byId);
          P.forEach(p => {{ if (p.x > {BOX[0]} && p.x < {BOX[2]}) {{ p.washAt = {{ x: p.x, k: 0, wall: p.washAt?.wall ?? 0 }}; }} }});
          s.highlight.props = null;
        }})()""")
        wait(1.5)
        z = shot(b)
        print("errors:", b.errors[-3:])
    finally:
        b.close()
    six = Image.blend(a, z, 0.5)
    w, h = a.size
    sheet = Image.new("RGB", (w * 2, 3 * (h * 2 + 16)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (img, label) in enumerate(((a, "1. today: 12%"), (six, "2. 6%"), (z, "3. their own colours (0%)"))):
        y = i * (h * 2 + 16)
        d.text((4, y + 2), label, fill=(0, 0, 0))
        sheet.paste(img.resize((w * 2, h * 2), Image.NEAREST), (0, y + 14))
    sheet.save(OUT / "mag-wash.png")


if __name__ == "__main__":
    main()
