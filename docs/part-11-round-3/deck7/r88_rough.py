"""Row 88, Magnum's champagne cork, as a rough moving in the running game (2026-12-05), before any art: the barman
behind his bar shakes a bottle (a bottle by rule at his hands, the tell), the cork pops and flies forward over the
stools in an arc to the floor forward of the bar, foam out of the bottle's neck. On a clock here (every CYCLE s);
in the game it answers her coming, as the flares do. She stands forward of where it lands, facing aft.

    python docs/part-11-round-3/deck7/r88_rough.py
Into docs/part-11-round-3/deck7/r88-rough.gif (2x, 10 a second) and r88-rough.png (frames, 2x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, wait, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
X = lambda m: exact_x(m)  # noqa: E731
BOX = (int(X(107.5)), D7 - 110, int(X(115.5)), D7 + 6)
HER = 108.3
LAND = 111.2
CYCLE, TELL, FLY, FOAM = 4.0, 0.9, 0.55, 1.3

PATCH = f"""(() => {{
  const s = {S}, D = s.DEPTH, P = s.world.people.byId['amb_barman_mag'];
  const b = P.sprite.getBounds();
  const hx = Math.round(P.x - 5), hy = {D7} - 38;                     // (his hands, at the counter's top)
  const g = s.add.graphics().setDepth(P.sprite.depth + 0.01);
  const fx = s.add.graphics().setDepth(D.player + 0.05);
  s.world.add([g, fx]);
  const x1 = {X(LAND)}, y1 = {D7} - 1, t0 = s.time.now;
  window.__r88 = {{ hx, hy, top: b.top }};
  s.events.on('update', time => {{
    g.clear(); fx.clear();
    const t = ((time - t0) / 1000) % {CYCLE};
    let tilt = 0, sx = 0;
    if (t < {TELL}) sx = Math.floor(time / 60) % 2 ? 1 : -1;            // the tell: the bottle shaken
    else tilt = 1;                                                      // popped: its neck tipped forward
    // The bottle: dark green, a gold foil neck; upright while shaken, neck forward after.
    const bx = hx + sx, by = hy;
    if (!tilt) {{
      g.fillStyle(0x1e4044, 1).fillRect(bx - 2, by - 8, 4, 10).fillStyle(0xf9c22b, 1).fillRect(bx - 1, by - 12, 2, 4);
    }} else {{
      for (let i = 0; i < 10; i++) g.fillStyle(0x1e4044, 1).fillRect(bx + 2 - i, by - 2 - Math.floor(i / 2), 4, 3);
      g.fillStyle(0xf9c22b, 1).fillRect(bx - 11, by - 8, 3, 2);
    }}
    const nx = tilt ? bx - 11 : bx, ny = tilt ? by - 9 : by - 13;       // (the neck's mouth)
    // The cork: out of the neck in an arc over the stools to the floor, one small bounce, lying a moment.
    const tc = t - {TELL};
    if (tc >= 0) {{
      let cx, cy;
      if (tc < {FLY}) {{
        const k = tc / {FLY};
        cx = nx + (x1 - nx) * k;
        cy = ny + (y1 - ny) * k - 30 * 4 * k * (1 - k);
      }} else if (tc < {FLY} + 0.25) {{
        const k = (tc - {FLY}) / 0.25;
        cx = x1 - 10 * k; cy = y1 - 8 * 4 * k * (1 - k);
      }} else if (tc < {FLY} + 1.6) {{ cx = x1 - 10; cy = y1; }}
      if (cx !== undefined) fx.fillStyle(0x2e222f, 1).fillRect(Math.round(cx) - 2, Math.round(cy) - 3, 4, 4)
                               .fillStyle(0xe4d2aa, 1).fillRect(Math.round(cx) - 1, Math.round(cy) - 2, 2, 2);
      // The foam: white spurts out of the neck, forward and up, falling back.
      if (tc < {FOAM}) for (let i = 0; i < 10; i++) {{
        const a = ((tc * 2.2) + i * 0.1) % 1, e = 1 - tc / {FOAM};
        const x = nx - a * (6 + (i % 3) * 3), y = ny - a * 8 + a * a * 14;
        fx.fillStyle(i % 3 ? 0xffffff : 0xc7dcd0, e).fillRect(Math.round(x), Math.round(y), 2, 2);
      }}
    }}
  }});
  return window.__r88;
}})()"""


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(HER)}, y: {D7}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"{S}.player.setFlipX(false)")
        print(b.eval(PATCH))
        b.eval(f"(() => {{ const s = {S}; s.viewOverride = 7; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 65}); }})()")
        wait(0.5)
        for _ in range(int(CYCLE * 10) * 2):
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r88-rough.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    pick = list(range(0, 40, 2))[:16]
    Z, cols = 2, 4
    rows = (len(pick) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w * Z + 4), rows * (h * Z + 14)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        x, y = (n % cols) * (w * Z + 4), (n // cols) * (h * Z + 14)
        sheet.paste(frames[i].resize((w * Z, h * Z), Image.NEAREST), (x, y))
        dr.text((x + 2, y + h * Z + 1), f"{(i + 1) / 10:.1f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r88-rough.png")


if __name__ == "__main__":
    main()
