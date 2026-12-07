"""The user's play-test of deck 7, 1 and 2 (2026-12-07): Splash Academy's pillow lying at the kids' toes, and on her in a jump,
in the running game. Into pt1-live.png (3x) and pt2-live.png (the hit, frame by frame), pt2-live.gif."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_siege')"
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&stay&at=deck7&cards=all", start=None)
    pt.wait(0.5)
    print(b.eval(f"(m => m && [m.def, m.kids.map(k => [k.who, k.x])])({Q} ?? {S}.world.movers.find(m => m.constructor.name === 'PillowSiege'))"))
    ims = []
    for hold, m in ((0, 26.4), (1, 39.6)):
        b.teleport(X(m), D7)
        pt.wait(0.6)
        b.eval(f"(m => {{ m.fly = null; m.holder = {hold}; m.phase = 'wait'; m.k = 0; }})({Q})")
        b.advance(0.1, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        kx = b.eval(f"{Q}.kids[{hold}].x")
        ims.append(img.crop((int(kx - v[0]) - 50, int(D7 - v[1]) - 70, int(kx - v[0]) + 60, int(D7 - v[1]) + 10)))
    sh = Image.new("RGB", (2 * 446, 320), (255, 255, 255))
    for i, im in enumerate(ims):
        sh.paste(im.resize((440, 320), Image.NEAREST), (i * 446, 0))
    sh.save(OUT / "pt1-live.png")
    # A jump into it, at the knight's side: stood under the pillow's way down.
    fr = []
    b.teleport(X(36.2), D7)
    pt.wait(0.6)
    b.eval(f"(m => {{ m.fly = null; m.lost = false; m.holder = 0; m.phase = 'wait'; m.k = 0; }})({Q})")
    hit = None
    jumped = False
    for k in range(200):
        b.advance(1 / 30 - 1 / 60, draw=False)
        fr.append(walk.snap(b))
        st = b.eval(f"(m => [m.fly ? m.fly.u : -1, m.pillow.x, m.pillow.y, {S}.player.x, {S}.player.y, !!{S}.gagPending, {S}.mode, {S}.lastMishap?.id ?? null])({Q})")
        if not jumped and st[0] > 0.62 and abs(st[1] - st[3]) < 40 and st[2] < st[4] - 62:
            b.key("space", True)
            jumped = True
        if st[7] and hit is None:
            hit = k
            b.key("space", False)
            print("hit", st)
        if hit is not None and k > hit + 45:
            break
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    print("frames", len(fr), "hit at", hit, b.eval("window.__errors || []"))
    if hit is not None:
        picks = [hit - 1, hit, hit + 1, hit + 3, hit + 5, hit + 7, hit + 9, hit + 11, hit + 13, hit + 16, hit + 20, hit + 30]
        sh = Image.new("RGB", (6 * 244, 2 * 364), (255, 255, 255))
        for i, k in enumerate(picks):
            f = fr[min(k, len(fr) - 1)]
            sh.paste(f.crop((200, 60, 280, 180)).resize((240, 360), Image.NEAREST), (i % 6 * 244, i // 6 * 364))
        sh.save(OUT / "pt2-live.png")
        g = [f.crop((120, 40, 360, 200)).resize((720, 480), Image.NEAREST) for f in fr[max(0, hit - 25):]]
        g[0].save(OUT / "pt2-live.gif", save_all=True, append_images=g[1:], duration=33, loop=0)
finally:
    b.close()
