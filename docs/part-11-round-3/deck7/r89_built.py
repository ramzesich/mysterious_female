"""Row 89 as built (2026-12-05): the two at the plaques as the game plays them (`haz_plaques_7f`, `haz_plaques_7a`), she
standing out of sight on the atrium's floor at 90.5 m; each given a tangerine at their feet once (she at 4 s, he at
12 s) to eat by the game's own way (`Queue.offered`). Both walls side by side, from the renderer.

    python docs/part-11-round-3/deck7/r89_built.py
Into docs/part-11-round-3/deck7/r89-built.gif, r89-built.png (every 2 s) and r89-built-eat.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
BOXES = [(int(X(82.0)), D7 - 110, int(X(88.0)), D7 + 6), (int(X(96.4)), D7 - 110, int(X(102.4)), D7 + 6)]   # (the two walls: wider than a screen apart)
# (Each one's two plaques: the plaque columns of tools/build_ship_map.py, 83.35 + 0.68 n and 97.75 + 0.68 n.)
WAYS = {"amb_couple_7_her": (83.35, 85.39, 0.0), "amb_couple_7_him": (97.75, 99.79, 0.45)}
SPEED, LOOK = 0.3, 3.0
EAT = {"haz_plaques_7f": 4.0, "haz_plaques_7a": 12.0}

PATCH = """(() => {
  const s = %(S)s, W = s.world, t00 = window.__t00 = s.time.now, EAT = %(eat)s, done = {};
  s.events.on('postupdate', time => {
    for (const [id, at] of Object.entries(EAT)) {
      if (done[id] || (time - t00) / 1000 < at) continue;
      done[id] = true;
      const q = W.movers.find(m => m.def && m.def.id === id), p = q.people[0];
      s.loose.throw(p.x + p.dir * 6, q.def.y - 20, 0, 0, false);
    }
  });
})()"""


def main():
    b = pt.Browser(stepped=True)
    frames, tags = [], []
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(90.5)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(PATCH % dict(S=S, eat=EAT))
        b.eval(f"(() => {{ const s = {S}; s.viewOverride = 7; s.cameras.main.stopFollow(); }})()")
        b.wait(1.0)
        for _ in range(150):
            b.advance(0.1, draw=False)
            parts = []
            for B in BOXES:
                b.eval(f"{S}.cameras.main.centerOn({(B[0] + B[2]) // 2}, {D7 - 65})")
                img = walk.snap(b)
                v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
                parts.append(img.crop((int(B[0] - v[0]), int(B[1] - v[1]), int(B[2] - v[0]), int(B[3] - v[1]))))
            f = Image.new("RGB", (parts[0].width + parts[1].width + 6, parts[0].height), (20, 20, 28))
            f.paste(parts[0], (0, 0)); f.paste(parts[1], (parts[0].width + 6, 0))
            frames.append(f)
            tags.append(b.eval(f"({S}.time.now - window.__t00) / 1000"))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r89-built.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    pick = list(range(0, len(frames), 20))
    frames = big
    w, h = frames[0].size
    sheet = Image.new("RGB", (w, len(pick) * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        sheet.paste(frames[i], (0, n * (h + 12)))
        d.text((2, n * (h + 12) + h), f"{tags[i]:.1f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r89-built.png")
    # Each one's eating, a frame every 0.2 s (hers 4.0 to 8.6 s, his 12.0 to 16.6 s), their own wall cut to 4 m round them.
    half = (frames[0].width - 12) // 2
    near = lambda t: min(range(len(tags)), key=lambda i: abs(tags[i] - t))
    eat = [(near(4.0 + 0.2 * k), 0) for k in range(24)] + [(near(12.0 + 0.2 * k), 1) for k in range(24)]
    cw = 4 * 48 * 2
    crops = []
    for i, side in eat:
        f = frames[i]
        x0 = 0 if side == 0 else half + 12
        crops.append(f.crop((x0 + 40, 0, x0 + 40 + cw, f.height)))
    cols = 6
    es = Image.new("RGB", (cols * (cw + 4), ((len(crops) + cols - 1) // cols) * (h + 14)), (255, 255, 255))
    de = ImageDraw.Draw(es)
    for n, (c, (i, side)) in enumerate(zip(crops, eat)):
        x, y = (n % cols) * (cw + 4), (n // cols) * (h + 14)
        es.paste(c, (x, y))
        de.text((x + 2, y + h + 1), f"{'her' if side == 0 else 'him'} {tags[i]:.1f} s", fill=(0, 0, 0))
    es.save(OUT / "r89-built-eat.png")


if __name__ == "__main__":
    main()
