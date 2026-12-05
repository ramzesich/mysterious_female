"""Row 87, the water pistol, as a rough moving in the running game (2026-12-05), before any art: the sticker door at
40.9 m opens a little (its own ajar picture), a small hand (a flat shape) with a pistol (a flat green and blue shape)
comes out of the gap, a jet forward (the deck 11 kid's rule) to 38.9 m in an arc down to the floor at 37.6 m for 1.2 s (the user: longer, and to the floor), the hand back, the door
shut; every 4.5 s. Her hit is the kid's (16, soaked).
    python docs/part-11-round-3/deck6/r87_rough.py watch|walk|hop
  watch  she stands forward of it, the cycle twice;  walk  she walks forward into it;  hop  she hops it in a lull's end
-> r87-rough-<case>.gif (2x, 10 a second, the game's whole view)"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
END = walk.x_of(37.6)
CYCLE, TELL, JET, BACK, JET_UP = 4500, 400, 1200, 300, 22

PATCH = f"""(() => {{
  const s = {S}, D = s.DEPTH;
  const d = s.cabinDoorsDrawn.filter(t => Math.abs(t.y - {D6}) < 4).sort((a, b) => Math.abs(a.x - {walk.x_of(40.9)}) - Math.abs(b.x - {walk.x_of(40.9)}))[0];
  const img = d.img, shut = d.frame, ajar = shut.replace('-bg', '-ajar-bg');
  const left = img.x, floor = img.y, gap = left + 5;
  const g = s.add.graphics().setDepth(D.decor + 0.13);
  s.world.add([g]);
  import('./src/world/movers.js').then(m => {{ window.__soakRide = m.soakRide; }});
  const t0 = s.time.now; let hitAt = -1e9;
  s.events.on('update', time => {{
    g.clear();
    const t = (time - t0) % {CYCLE};
    const open = t < {TELL + JET + BACK};
    img.setFrame(open ? ajar : shut);
    if (!open) return;
    // the hand: out of the gap over the tell, held through the jet, back after it
    const out = t < {TELL} ? t / {TELL} : t < {TELL + JET} ? 1 : 1 - (t - {TELL + JET}) / {BACK};
    const hx = gap - Math.round(6 * out), hy = floor - {JET_UP} - 2;
    g.fillStyle(0xfca790, 1).fillRect(hx, hy, 4, 3);
    if (out > 0.5) g.fillStyle(0x3ca370, 1).fillRect(hx - 5, hy - 1, 5, 2).fillStyle(0x4d9be6, 1).fillRect(hx - 2, hy + 1, 2, 2);
    if (t < {TELL} || t > {TELL + JET}) return;
    // the jet: the kid's stream, 2 px thick, a point every 2 px, glints moving along it; an arc from the pistol down to
    // the floor at 37.6 m (h: its height over the floor along it, rising a little first)
    const k = (t - {TELL}) / {JET}, x0 = hx - 5, x1 = {END}, H0 = floor - hy;
    const h = f => H0 + 10 * f - (H0 + 10) * f * f, X = f => x0 + (x1 - x0) * f, Y = f => floor - h(f);
    // (it stops at her where she stands in its way)
    const her = s.player, fh = (x0 - (her.x + 6)) / (x0 - x1), feet = her.body.bottom;
    const inLine = fh > 0 && fh < 1 && feet > Y(fh) && feet - 56 < Y(fh);
    // (and at the robot's near side when it is in the way: its top, 49 px, is over the whole arc)
    const R = s.world.movers.find(m => m.def && m.def.id === 'haz_robot');
    const fr = R ? (x0 - (R.x + R.w / 2 - 3)) / (x0 - x1) : 2;
    const stop = Math.min(inLine ? fh : 1, fr > 0 && fr < 1 ? fr : 1);
    const reach = Math.min(stop, k * 6), n = Math.max(4, Math.ceil(Math.abs(x1 - x0) * reach / 2));
    for (let i = 0; i <= n; i++) {{
      const f = (i / n) * reach, x = X(f), y = Math.min(floor - 2, Y(f));
      g.fillStyle(0x8fd3ff, 1).fillRect(x - 1, y, 2, 1).fillStyle(0x4d9be6, 1).fillRect(x - 1, y + 1, 2, 1);
      if ((i + Math.floor(time / 40)) % 6 < 2) g.fillStyle(0xffffff, 1).fillRect(x - 1, y, 2, 1);
    }}
    // the splash where it meets her or the floor (on the floor, drops kicked up off it)
    if (reach >= stop) {{
      const sx = X(reach), sy = Math.min(floor - 2, Y(reach));
      for (let i = 0; i < 5; i++) {{
        const a = (time / 70 + i * 0.37) % 1;
        const dx = stop < 1 ? Math.cos(i * 1.7 + time / 50) * 5 : (i - 2) * 2.5 * a * 2;
        const dy = stop < 1 ? Math.sin(i * 2.1 + time / 59) * 4 : -Math.sin(a * Math.PI) * (4 + i % 3 * 2);
        g.fillStyle(i % 2 ? 0xffffff : 0x4d9be6, 1).fillRect(sx + dx - 1, sy + dy, 2, 2);
      }}
    }}
    // her hit: in its way where it has reached
    if (s.mode === 'play' && inLine && fh <= reach + 0.001 && fh <= k * 6 && time - hitAt > 3000 && window.__soakRide) {{
      hitAt = time;
      s.scareContact(x0, 'jet', {{ ride: window.__soakRide(s, floor, -1) }});
    }}
  }});
  return [d.frame, Math.round(left), Math.round(floor)];
}})()"""


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "watch"
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        start = {"watch": walk.x_of(35.6), "walk": walk.x_of(42.6), "hop": walk.x_of(43.4), "robot": walk.x_of(44)}[case]
        b.eval(f"{S}.spawnAt({{x: {start}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        print(b.eval(PATCH))
        b.eval(f"{S}.player.setFlipX(true)")
        if case == "robot":
            # (The robot set at 44 m going forward, she put on its top: it carries her through the jet.)
            R = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_robot')"
            b.eval(f"(R => {{ R.x = {walk.x_of(44)}; R.dir = -1; R.pausedUntil = 0; R.sprite.x = R.zone.x = R.x; R.zone.body.updateFromGameObject(); }})({R})")
            b.eval(f"(R => {S}.spawnAt({{x: R.x, y: {D6} - R.h - 2, route: 'inside'}}))({R})")
            b.advance(0.5, draw=False)
            b.eval(f"{S}.player.setFlipX(true)")
            print("on top:", b.eval(f"(R => [Math.round(R.x), R.h, Math.round({S}.player.body.bottom), {D6}])({R})"))
        cam = walk.x_of(39.6)
        held = None
        b.eval(f"(c => {{ c.stopFollow(); c.centerOn({cam}, {D6 - 60}); }})({S}.cameras.main)"); b.advance(0.1, draw=True)
        for i in range(130 if case == 'robot' else 100):
            b.eval(f"(c => {{ c.stopFollow(); c.centerOn({cam}, {D6 - 60}); }})({S}.cameras.main)")
            if case == "walk" and i == 4:
                b.key("left", True); held = "left"
            if case == "hop" and i == 42:
                b.key("left", True); held = "left"
            if case == "hop" and i == 44:
                b.key("space", True); b.advance(0.2, draw=False); b.key("space", False)
            if held and b.eval(f"{S}.mode") != "play":
                b.key(held, False); held = None
            b.advance(0.1, draw=False)
            frames.append(walk.snap(b))
            if case == 'robot' and i % 10 == 0:
                print(i / 10, b.eval(f"[Math.round({S}.player.x), Math.round({S}.player.body.bottom), {S}.mode, ({S}.lastMishap || {{}}).id || '']"))
        if held:
            b.key(held, False)
        print("errors:", b.eval("window.__errors || []"), "mishap:", b.eval(f"({S}.lastMishap || {{}}).id || ''"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r87-rough-{case}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    print(OUT / f"r87-rough-{case}.gif")


if __name__ == "__main__":
    main()
