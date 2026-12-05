"""Row 88's art in place before it goes into the game (2026-12-05): the barman's four clips (fetch-a, shake-a, pop-b,
away-a of assets/source/people/barman-raw/cork/raw/) palettized and set in cells as the people's build sets them, played
on his own sprite in the running game, turned to face forward (aft is the way his idle faces today); the cork cut from
pop-b's frame 4 (the gold head the bottle loses at frame 5), tumbling a quarter turn each 60 ms along the arc the
bottle's line gives it (45 degrees up, forward), down to the floor forward of the bar, one small bounce, lying.

    python docs/part-11-round-3/deck7/r88_preview.py
Into docs/part-11-round-3/deck7/r88-preview.gif (2x, 10 a second), r88-preview.png (frames, 2x), r88-cells.png and
r88-cork.png (what the page loads).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from build_people import cell_of, lowest_row, CELL  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import D7, wait, exact_x  # noqa: E402

OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/barman-raw/cork/clean"
S = "window.__ship"
X = exact_x
BOX = (int(X(108.0)), D7 - 110, int(X(117.0)), D7 + 6)
HER = 108.3
LAND = 111.2
LAND_AFT = 115.0    # (aft: between the aft stool, 114.6 m, and the pianist's bench, 115.35 m)
FLY, FLY_AFT = 0.35, 0.22   # (s in the air: the user, "The cork has to fly faster"; 0.6 in the first preview)
CLIPS = [("fetch-a", 12), ("shake-a", 10), ("pop-b", 12), ("away-a", 10)]
LULL = 1.5          # (s polishing between one bottle and the next, in this preview)
CORK_AT = 4         # (pop-b's frame from which the cork is gone: frames 1..8 played, so 5 is the 13th + ...)
CORK_BOX = (47, 17, 53, 20)   # (the cork's head in pop-b/04, x0 y0 x1 y1 exclusive, the 64 px canvas)


def cells():
    seq, frames = [], []
    for name, fps in CLIPS:
        for i in range(1, 9):
            frames.append(palettize(Image.open(RAW / name / f"{i:02d}.png").convert("RGBA")))
            seq.append((name, i, fps))
    # (Every frame is on the standing canvas: its feet where the idle's are, as the build does for such clips.)
    feet = lowest_row(palettize(Image.open(RAW / "fetch-a/00.png").convert("RGBA")))
    sheet = Image.new("RGBA", (CELL * len(frames), CELL))
    for n, f in enumerate(frames):
        sheet.alpha_composite(cell_of(f, feet, False), (n * CELL, 0))
    sheet.save(OUT / "r88-cells.png")
    src = palettize(Image.open(RAW / "pop-b/04.png").convert("RGBA"))
    cork = src.crop(CORK_BOX)
    cork.save(OUT / "r88-cork.png")
    # The neck's mouth in the cell (unflipped): the cork's middle.
    mx = (CELL - 64) // 2 + (CORK_BOX[0] + CORK_BOX[2]) / 2
    my = CELL - 1 - feet + (CORK_BOX[1] + CORK_BOX[3]) / 2
    return seq, cork.size, (mx, my)


PATCH = """(() => {
  const s = %(S)s, P = s.world.people.byId['amb_barman_mag'], spr = P.sprite;
  const SEQ = %(seq)s, LULL = %(lull)s, CELL = %(cell)s, MOUTH = %(mouth)s, CW = %(cw)s, CH = %(ch)s;
  const floor = %(floor)s, X1 = { '-1': %(x1)s, '1': %(x1a)s }, TT = { '-1': %(fly)s, '1': %(flya)s };
  // (The frames' times: each clip at its own fps; the cork leaves where pop-b's frame 5 starts.)
  const at = []; let t = 0, leave = 0;
  SEQ.forEach(([name, i, fps], n) => { at.push(t); if (name === 'pop-b' && i === 5) leave = t; t += 1 / fps; });
  const ROUND = t + LULL;
  const tex = s.textures.get('r88cells');
  SEQ.forEach((_, n) => tex.add('f' + n, 0, n * CELL, 0, CELL, CELL));
  const ck = s.add.image(0, 0, 'r88cork').setOrigin(0.5).setDepth(s.DEPTH.player + 0.05).setVisible(false);
  s.world.add([ck]);
  const t0 = s.time.now;
  // The cork's way: out of the neck along the bottle's line (45 degrees up, the way he faces), down to the floor.
  // Rounds take turns: forward (he faces forward, she comes from the atrium), aft (from the casino).
  const way = side => {
    const fx = spr.x - CELL / 2 + (side < 0 ? CELL - 1 - MOUTH[0] : MOUTH[0]) + 0.5, fy = floor - CELL + MOUTH[1] + 0.5;
    const x1 = X1[side], T = TT[side], dx = x1 - fx, dy = floor - 2 - fy, u = Math.abs(dx) / T, g = 2 * (dy + Math.abs(dx)) / (T * T);
    return { fx, fy, x1, T, dx, u, g, peak: floor - (fy - u * u / (2 * g)) };
  };
  window.__r88 = { fore: way(-1), aft: way(1) };
  s.events.on('postupdate', time => {
    const r = Math.floor((time - t0) / 1000 / ROUND), side = r %% 2 ? 1 : -1, W = way(side);
    const k = ((time - t0) / 1000) %% ROUND;
    spr.anims.stop();
    P.dir = side; spr.setFlipX(side < 0);
    let n = at.findIndex((a, j) => k >= a && (j === at.length - 1 || k < at[j + 1]));
    if (k >= t) spr.setTexture('people', s.cache.json.get('people-meta').people.barman.anims.idle[0]);
    else spr.setTexture('r88cells', 'f' + n);
    const c = k - leave, B = 0.2;
    window.__r88s = [side, c, W.T];
    ck.setVisible(c >= 0 && c < W.T + B + 1.4);
    if (c < 0) return;
    let x, y, turn = 0;
    if (c < W.T) { x = W.fx + Math.sign(W.dx) * W.u * c; y = W.fy - W.u * c + W.g * c * c / 2; turn = Math.floor(c / 0.04); }
    else if (c < W.T + B) { const b = (c - W.T) / B; x = W.x1 + Math.sign(W.dx) * 8 * b; y = floor - 2 - 6 * 4 * b * (1 - b); turn = Math.floor(c / 0.04); }
    else { x = W.x1 + Math.sign(W.dx) * 8; y = floor - 2; turn = 1; }
    ck.setPosition(Math.round(x), Math.round(y)).setAngle(-90 * (turn %% 4)).setFlipX(side < 0);
  });
  return window.__r88;
})()"""


def main():
    seq, (cw, ch), mouth = cells()
    b = pt.Browser(stepped=True)
    frames, tags = [], []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(HER)}, y: {D7}, route: 'inside'}})")
        wait(1.0)
        b.eval(f"(() => {{ const s = {S}; s.load.spritesheet('r88cells', 'docs/part-11-round-3/deck7/r88-cells.png', {{ frameWidth: {CELL}, frameHeight: {CELL} }});"
               f" s.load.image('r88cork', 'docs/part-11-round-3/deck7/r88-cork.png'); s.load.start(); }})()")
        for _ in range(50):
            if b.eval(f"{S}.textures.exists('r88cells') && {S}.textures.exists('r88cork')"):
                break
            wait(0.1)
        b.eval(f"{S}.player.setFlipX(false)")
        print(b.eval(PATCH % dict(S=S, seq=[list(x) for x in seq], lull=LULL, cell=CELL, mouth=list(mouth), cw=cw, ch=ch,
                                  x1=X(LAND), x1a=X(LAND_AFT), fly=FLY, flya=FLY_AFT, floor=D7)))
        b.eval(f"(() => {{ const s = {S}; s.viewOverride = 7; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(BOX[0] + BOX[2]) // 2}, {D7 - 65}); }})()")
        wait(0.3)
        for _ in range(180):
            b.advance(1 / 20, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            tags.append(b.eval('window.__r88s'))
            frames.append(img.crop((int(BOX[0] - v[0]), int(BOX[1] - v[1]), int(BOX[2] - v[0]), int(BOX[3] - v[1]))))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    big = [f.resize((w * 2, h * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r88-preview.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    # The key frames: each way, the shake, the pop, the cork half way, landing, lying (by the page's own clock).
    keys = []
    for side in (-1, 1):
        for want in (-0.45, 0.0, 0.5, 1.0, 1.0001, 3.0):
            best = min((abs((c - (want * T if 0 < want <= 1 else want)) if s_ == side else 99), i)
                       for i, (s_, c, T) in enumerate(tags))
            keys.append(best[1])
    kz = []
    for i in keys:
        s_, c, T = tags[i]
        kz.append((frames[i], f"{'forward' if s_ < 0 else 'aft'} {c:+.2f} s from the pop"))
    kw = 3
    ks = Image.new("RGB", (kw * (w * 2 + 4), ((len(kz) + kw - 1) // kw) * (h * 2 + 14)), (255, 255, 255))
    kd = ImageDraw.Draw(ks)
    for n, (f, label) in enumerate(kz):
        x, y = (n % kw) * (w * 2 + 4), (n // kw) * (h * 2 + 14)
        ks.paste(f.resize((w * 2, h * 2), Image.NEAREST), (x, y))
        kd.text((x + 2, y + h * 2 + 1), label, fill=(0, 0, 0))
    ks.save(OUT / "r88-preview-keys.png")
    # Close-up frames of the bar and the cork's way, 3x.
    cx0, cx1 = int(X(110.4)) - BOX[0], int(X(114.6)) - BOX[0]
    Z, cols, pick = 3, 6, list(range(0, 36))
    cw_, chh = (cx1 - cx0) * Z, h * Z
    sheet = Image.new("RGB", (cols * (cw_ + 4), ((len(pick) + cols - 1) // cols) * (chh + 14)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for n, i in enumerate(pick):
        x, y = (n % cols) * (cw_ + 4), (n // cols) * (chh + 14)
        sheet.paste(frames[i].crop((cx0, 0, cx1, h)).resize((cw_, chh), Image.NEAREST), (x, y))
        dr.text((x + 2, y + chh + 1), f"{(i + 1) / 10:.1f} s", fill=(0, 0, 0))
    sheet.save(OUT / "r88-preview.png")


if __name__ == "__main__":
    main()
