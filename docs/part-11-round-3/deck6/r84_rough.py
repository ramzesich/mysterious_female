"""Row 84, the toner, as a rough moving in the running game (2026-12-03), before any art: at the printer the technician
thumps it twice (his fist a flat shape on a flat arm), the printer shakes and its light goes red (the tell), then it
coughs a soot cloud across her lane (by rule, the soot's greys) for about a second while he sits, and he rolls back.
His approved round is patched in the page only: the moment at the printer (`sit`) becomes `thump` and `cough`.
She stands aft of the printer to show the cloud's reach.

    python docs/part-11-round-3/deck6/r84_rough.py
Into docs/part-11-round-3/deck6/r84-rough.gif (2x, 10 a second) and r84-rough.png (frames of the tell and the cloud, 3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_tech_6')"
BOX = (3570, 1186, 3970, 1286)
THUMP = 0.8

PATCH = f"""(() => {{
  const s = {S}, m = {M}, d = m.def, L = m.legs, D = s.DEPTH;
  const k12 = () => ['turnk', 12, d.printer, m.at, false, 0];
  const i = L.findIndex(l => l.what === 'sit');
  L.splice(i, 1, {{ what: 'thump', s: {THUMP}, at: k12 }});
  m.round = L.reduce((t, l) => t + l.s, 0);
  let pr = null;
  const find = o => {{ if (!o || pr) return; if (o.frame && /^printer-small/.test(o.frame.name)) pr = o; (o.list || []).forEach(find); }};
  s.children.list.forEach(find);
  const px0 = pr.x, b = pr.getBounds();
  const top = Math.round(b.top), left = Math.round(b.left), right = Math.round(b.right), bottom = Math.round(b.bottom);
  window.__r84 = {{ top, left, right, bottom, px0 }};
  const arm = s.add.graphics().setDepth(D.decor + 0.126);
  const fx = s.add.graphics().setDepth(D.decor + 0.127);
  const lamp = s.add.graphics().setDepth(D.decor + 0.2);
  s.world.add([arm, fx, lamp]);
  const lerp = (a, b, t) => a + (b - a) * Math.max(0, Math.min(1, t));
  // The fist's way: from his knee up over the printer, down onto its top once, back to the knee.
  const keys = [[0, -16, 16], [0.3, 0, -10], [0.45, 7, 0], [0.6, 5, -4], [0.9, -16, 16], [1, -16, 16]];
  const fist = t => {{ for (let j = 1; j < keys.length; j++) if (t <= keys[j][0]) {{
      const [a, ax, ay] = keys[j - 1], [c, cx, cy] = keys[j], k = (t - a) / (c - a);
      return [left + lerp(ax, cx, k), top + lerp(ay, cy, k)]; }} return [left - 16, top + 16]; }};
  const HIT = 0.45, JAM = 1.5;          // (the thump's moment; how long before his turn the printer jams)
  const BEFORE = ['turn', 'push', 'glide', 'feet', 'turnk'];
  const wisps = []; let last = 0;
  s.events.on('update', time => {{
    arm.clear(); fx.clear(); lamp.clear(); pr.x = px0;
    const [l, t] = m.where(time);
    const k = l.what === 'thump' ? t / {THUMP} : 0;
    const jammed = (l.what === 'type' && t >= l.s - JAM) || BEFORE.includes(l.what) || (l.what === 'thump' && k < HIT);
    if (l.what === 'thump') {{
      const [x, y] = fist(k), sx = m.p.cx + 2, sy = top + 3;
      arm.lineStyle(3, 0x2e222f, 1).lineBetween(sx, sy, x, y).lineStyle(1, 0xffffff, 1).lineBetween(sx, sy, x, y);
      arm.fillStyle(0x2e222f, 1).fillRect(x - 3, y - 3, 6, 6).fillStyle(0xfca790, 1).fillRect(x - 2, y - 2, 4, 4);
      if (k > HIT && k < HIT + 0.15) pr.x = px0 + (Math.floor(time / 40) % 2 ? 1 : -1);
    }}
    // The light: red blinking while jammed; green after the thump, until he is back at his desk.
    if (jammed) {{ if (Math.floor(time / 200) % 2 === 0) lamp.fillStyle(0xe83b3b, 1).fillRect(left + 19, top + 9, 1, 1); }}
    else if (l.what === 'thump' || l.what.startsWith('push') || l.what.startsWith('glide')) lamp.fillStyle(0x75cd5c, 1).fillRect(left + 19, top + 9, 1, 1);
    // A little smoke, thin: a wisp out of the paper slot every 0.25 s while jammed, rising and fading over 1.4 s.
    if (jammed && time - last > 250) {{ last = time; wisps.push({{ born: time, i: wisps.length }}); }}
    for (const w of wisps) {{
      const a = (time - w.born) / 1400;
      if (a < 0 || a > 1) continue;
      const x = left + 9 + (w.i % 3) * 2 + Math.sin(time / 260 + w.i) * (1 + a * 2) - a * 3;
      const y = top - 1 - a * 16, r = 1.5 + a * 2.5;
      fx.fillStyle([0x2e222f, 0x3e3546, 0x625565][w.i % 3], 0.5 * (1 - a)).fillCircle(x, y, r);
    }}
  }});
  return [L.map(l => l.what + ':' + l.s.toFixed(2)).join(' '), m.round.toFixed(2), window.__r84];
}})()"""


def main():
    b = pt.Browser(stepped=True)
    frames, tags = [], []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: 2400, y: {D6}, route: 'inside'}})")
        wait(1.0)
        print(b.eval(PATCH))
        for _ in range(400):
            if b.eval(f"(m => m.p.leg === 'type' && m.where(window.__ship.time.now)[1] > 0.8)({M})"):
                break
            b.advance(0.05, draw=False)
        b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); s.viewOverride = 6; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D6 - 65}); }})()")
        for i in range(85):
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
            tags.append(b.eval(f"{M}.p.leg"))
        print(" ".join(tags))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r84-rough.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    # A sheet: every other frame from the thump's start to the cough's end.
    pick = [i for i, t in enumerate(tags) if t != "in"][::5]
    Z, cols = 2, 4
    rows = (len(pick) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w * Z + 4), rows * (h * Z + 14)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        x, y = (n % cols) * (w * Z + 4), (n // cols) * (h * Z + 14)
        sheet.paste(frames[i].resize((w * Z, h * Z), Image.NEAREST), (x, y))
        dr.text((x + 2, y + h * Z + 1), f"{tags[i]} {i / 10:.1f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r84-rough.png")


if __name__ == "__main__":
    main()
