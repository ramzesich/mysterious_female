"""Row 89's art in place before it is built (2026-12-05): the approved rough (r89_rough.py: each on a plaque wall,
0.3 m/s, 3 s at each plaque with their back to us) with their new walk at 7 frames a second, and each eating a
tangerine once by the game's own `People.eat` (their new `bite`, the fruit at their traced fist): she as she walks
(4 s in), he at his plaque (12 s in).

    python docs/part-11-round-3/deck7/r89_preview.py
Into docs/part-11-round-3/deck7/r89-preview.gif (the two walls side by side, 2x, 10 a second) and r89-preview.png (frames).
"""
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
EAT = {"amb_couple_7_her": 4.0, "amb_couple_7_him": 12.0}

PATCH = """(() => {
  const s = %(S)s, W = s.world, M = 48, t00 = window.__t00 = s.time.now, EAT = %(eat)s, WAYS = %(ways)s, SPEED = %(speed)s, LOOK = %(look)s, t0 = s.time.now;
  const meta = s.cache.json.get('people-meta').people;
  s.events.on('postupdate', time => {
    for (const [id, [a, b, phase]] of Object.entries(WAYS)) {
      const p = W.people.byId[id], m = meta[p.who], walkS = (b - a) / SPEED, round = 2 * (walkS + LOOK);
      let k = ((time - t0) / 1000 + phase * round) %% round, x, back = false, dir = 1;
      if (k < LOOK) { x = a; back = true; }
      else if (k < LOOK + walkS) { x = a + (k - LOOK) * SPEED; dir = 1; }
      else if (k < 2 * LOOK + walkS) { x = b; back = true; }
      else { x = b - (k - 2 * LOOK - walkS) * SPEED; dir = -1; }
      const tt = (time - t0) / 1000;
      if (p.eating) continue;
      if (!p.ate && tt >= EAT[id]) {
        p.ate = true; p.eating = true; p.state = 'acting';
        p.sprite.anims.stop(); p.sprite.anims.timeScale = 1; p.sprite.setFrame(m.anims.bite[0]);
        const img = s.add.image(p.x, p.y, 'tangerine').setOrigin(0.5, 0.6);
        W.add([img]);
        W.people.eat(p, img, () => { p.eating = false; });
        continue;
      }
      p.state = 'acting'; p.sprite.anims.stop();
      p.x = 480 + x * M; p.dir = dir;
      p.sprite.setFrame(back ? m.back : m.anims.walk[Math.floor(tt * 7) %% 8]);
      if (!back && (k < LOOK + 0.01)) p.sprite.setFrame(m.stand);
      W.people.place(p);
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
        b.eval(PATCH % dict(S=S, eat=EAT, ways={k: list(v) for k, v in WAYS.items()}, speed=SPEED, look=LOOK))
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
    big[0].save(OUT / "r89-preview.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    pick = list(range(0, len(frames), 20))
    frames = big
    w, h = frames[0].size
    sheet = Image.new("RGB", (w, len(pick) * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        sheet.paste(frames[i], (0, n * (h + 12)))
        d.text((2, n * (h + 12) + h), f"{tags[i]:.1f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r89-preview.png")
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
    es.save(OUT / "r89-preview-eat.png")


if __name__ == "__main__":
    main()
