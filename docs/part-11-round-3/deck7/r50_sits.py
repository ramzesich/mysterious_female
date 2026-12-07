"""Row 50's two sits beside the game's other sits (the user, 2026-12-07: "her ground level should match that in other cases"):
the floor's row marked, her skirt's lowest row measured. Into r50-sits.png (4x)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D7, exact_x as X  # noqa: E402
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_cards_7')"
CASES = [("slip (chips)", "S.scareContact(S.player.x+8,'chips',{vx:0})", 1.6),
         ("bounce (a passenger)", "S.scareContact(S.player.x+8,'passenger',{vx:0})", 1.3),
         ("pillow", "S.scareContact(S.player.x+8,'pillow',{ride:{}})", 2.0),
         ("stuck card (new)", "(m=>{S.scareContact(S.player.x+8,'card',{ride:m.grope()});m.face={img:S.add.image(0,0,'cards',0),t0:S.time.now,from:{x:0,y:0},dropAt:null};S.worldLayer.add(m.face.img);m.face.img.setDepth(S.player.depth+.002)})(M)", 3.6),
         ("outburst (new)", "(m=>{S.scareContact(S.player.x+8,'cards',{ride:m.thrown()});m.face={img:S.add.image(0,0,'cards',0),t0:S.time.now,from:{x:0,y:0},dropAt:null};S.worldLayer.add(m.face.img);m.face.img.setDepth(S.player.depth+.002)})(M)", 2.6)]
out = []
b = pt.Browser(stepped=True)
try:
    for name, js, t in CASES:
        b.open("?reset&play&at=chips7", start=None)
        pt.wait(0.5)
        b.teleport(X(155.6), D7)
        pt.wait(1.0)
        b.eval(f"{S}.player.setFlipX(false)")
        bare = walk.snap(b)
        v0 = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        b.eval("(() => { const S = window.__ship, M = %s; %s; })()" % (Q, js))
        b.advance(t, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        x0, y0 = int(X(155.6) - v[0]) - 40, int(D7 - v[1])
        c = img.crop((x0, y0 - 50, x0 + 80, y0 + 8))
        # her skirt's navy, its lowest row with six px or more
        best = None
        for y in range(58):
            n = sum(1 for x in range(80) if (lambda p: abs(p[0] - 48) < 14 and abs(p[1] - 48) < 16 and abs(p[2] - 83) < 24 and p[2] > p[0] + 20)(c.getpixel((x, y))))
            if n >= 6:
                best = y - 50
        print(name, "skirt's lowest row, from the floor line:", best, b.eval(f"{S}.lastMishap?.id"))
        out.append((name, c, best))
finally:
    b.close()
sh = Image.new("RGB", (len(out) * 330, 270), (255, 255, 255))
d = ImageDraw.Draw(sh)
for i, (n, c, best) in enumerate(out):
    sh.paste(c.resize((320, 232), Image.NEAREST), (i * 330, 24))
    d.line([(i * 330, 24 + 50 * 4), (i * 330 + 320, 24 + 50 * 4)], fill=(0, 255, 0))
    d.text((i * 330 + 4, 6), n, fill=(0, 0, 0))
sh.save(Path(__file__).with_name("r50-sits.png"))
