"""The user's D8 (2026-12-02): "Place the photographer here, where I stand, facing right (aft). Move every prop to the
left, to make space for the photographer. You can also reduce the spacing between the props, so that they don't cover
the checkpoint door with its card reader." Shot in the running game, her hidden, the camera where the user's shot 8 had
it (the shop and the Photo Studio, the trunk's door with its reader and its lamp at the left).

    python docs/part-11-round-3/deck6_d8_studio.py <name>
Into docs/part-11-round-3/deck6/d8-<name>.png (the screen) and d8-<name>-bounds.json (each piece's span, the figure's
opaque columns, the reader's).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"
NAMES = ["shop-shelves", "mannequin", "towel-basket", "jewellery-counter", "till", "dress-rack", "softbox", "photo-backdrop", "camera-tripod"]


def main(name):
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        # Her out of the picture's way (hidden), the camera on the spot of the user's shot (the shop's middle).
        b.eval(f"{S}.spawnAt({{x: {round(129.6 * 48 + 480)}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(2.0)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(0)")
        img = walk.snap(b)
        img.save(OUT / f"d8-{name}.png")
        spans = b.eval(f"""(() => {{ const s = {S}, out = {{}}, all = [];
            const walk = (list) => list.forEach(o => {{ if (o.list) walk(o.list); else all.push(o); }});
            walk(s.children.list);
            for (const o of all) {{
                if (!o.getBounds || !o.visible) continue;
                const f = String(o.frame?.name ?? ''), k = o.texture?.key;
                const n = {json.dumps(NAMES)}.find(n => f.startsWith(n));
                const q = o.getBounds();
                if (q.bottom < {D6} - 100 || q.top > {D6} + 2 || q.right < 6400 || q.left > 7100) continue;
                if (n) (out[n] ??= []).push([Math.round(q.left), Math.round(q.right)]);
                if (k === 'reader' || k === 'lamp') (out[k] ??= []).push([Math.round(q.left), Math.round(q.right)]);
            }}
            const p = s.world.movers.find(m => m.def?.id === 'haz_studio_6').people[0];
            const pb = p.sprite.getBounds();
            out.studio = {{ x: p.x, flip: p.sprite.flipX, frame: p.sprite.frame.name, box: [pb.left, pb.right, pb.top, pb.bottom] }};
            const c = s.cameras.main, v = c.worldView; out.view = [v.x, v.y, c.zoom * 480 / c.width];
            return out; }})()""")
        # His opaque columns in the shot (by the difference from a shot with him hidden).
        P = f"{S}.world.movers.find(m => m.def?.id === 'haz_studio_6').people[0].sprite"
        b.eval(f"{P}.setAlpha(0)")
        bare = walk.snap(b)
        b.eval(f"{P}.setAlpha(1)")
        vx, vy, k = spans["view"]
        bx0, bx1, by0, by1 = [round((v - o) * k) for v, o in zip(spans["studio"]["box"], (vx, vx, vy, vy))]
        cols = [x for x in range(max(0, bx0), min(img.width, bx1))
                if any(img.getpixel((x, y)) != bare.getpixel((x, y)) for y in range(max(0, by0), min(img.height, by1)))]
        spans["studio"]["cols"] = [round(vx + cols[0] / k), round(vx + cols[-1] / k)] if cols else None
        (OUT / f"d8-{name}-bounds.json").write_text(json.dumps(spans, indent=1), encoding="utf8")
        print(json.dumps(spans))
    finally:
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "now")
