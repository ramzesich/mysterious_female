"""Row 89 as a rough moving in the running game (2026-12-05), before any art: the two at the plaques
(`amb_couple_7_her`, `amb_couple_7_him`) pulled apart, one to each plaque wall, each walking between two plaques of
their wall at the gallery browsers' pace (0.3 m/s) and standing at each with their back to us (3 s). No walk clip yet:
their standing picture glides. Out of step: he starts on his way while she stands.

    python docs/part-11-round-3/deck7/r89_rough.py
Into docs/part-11-round-3/deck7/r89-rough.gif (the two walls side by side, 2x, 10 a second) and r89-rough.png (frames).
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

PATCH = """(() => {
  const s = %(S)s, W = s.world, M = 48, WAYS = %(ways)s, SPEED = %(speed)s, LOOK = %(look)s, t0 = s.time.now;
  const meta = s.cache.json.get('people-meta').people;
  s.events.on('postupdate', time => {
    for (const [id, [a, b, phase]] of Object.entries(WAYS)) {
      const p = W.people.byId[id], m = meta[p.who], walkS = (b - a) / SPEED, round = 2 * (walkS + LOOK);
      let k = ((time - t0) / 1000 + phase * round) %% round, x, back = false, dir = 1;
      if (k < LOOK) { x = a; back = true; }
      else if (k < LOOK + walkS) { x = a + (k - LOOK) * SPEED; dir = 1; }
      else if (k < 2 * LOOK + walkS) { x = b; back = true; }
      else { x = b - (k - 2 * LOOK - walkS) * SPEED; dir = -1; }
      p.state = 'acting'; p.sprite.anims.stop();
      p.x = 480 + x * M; p.dir = dir;
      p.sprite.setFrame(back ? m.back : m.stand);
      W.people.place(p);
    }
  });
})()"""


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(90.5)}, y: {D7}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        b.eval(PATCH % dict(S=S, ways={k: list(v) for k, v in WAYS.items()}, speed=SPEED, look=LOOK))
        b.eval(f"(() => {{ const s = {S}; s.viewOverride = 7; s.cameras.main.stopFollow(); }})()")
        b.wait(1.0)
        for _ in range(int(2 * (2.04 / SPEED + LOOK) * 10)):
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
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r89-rough.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    pick = list(range(0, len(frames), 20))
    frames = big
    w, h = frames[0].size
    sheet = Image.new("RGB", (w, len(pick) * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        sheet.paste(frames[i], (0, n * (h + 12)))
        d.text((2, n * (h + 12) + h), f"{i / 10:.0f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r89-rough.png")


if __name__ == "__main__":
    main()
