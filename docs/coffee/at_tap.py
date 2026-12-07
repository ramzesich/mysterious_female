"""The cup held under an urn's tap (the user, 2026-12-06: "Keep the station as it is. Since she is holding the cup in her
hand, while it's being filled, the cup's level can be lower"): in the running game, she beside the nearer urn facing it in
her carry-crouch frames (her fists 23 and 18 px up), the approved cup (the user's `coffee-cup-by-hand.png`) where those
fists hold it, a 1 px coffee stream from the tap's foot to the cup's rim; from both sides. The canvas exactly, enlarged."""
import base64
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


cup = Image.open(ROOT / "assets/source/things/coffee-cup-by-hand.png").convert("RGBA")
cup.putdata([(0, 0, 0, 0) if p[:3] == (255, 0, 255) else p for p in cup.getdata()])
cup = cup.crop(cup.getbbox())
buf = io.BytesIO(); cup.save(buf, "PNG")
data = base64.b64encode(buf.getvalue()).decode()

b = pt.Browser(stepped=True)
b.open("?play&at=diner&regions=8")
pt.wait(0.5)
b.eval(f"""new Promise(r => {{ const s = window.__ship; s.textures.once('addtexture-mock-cup', () => r());
    s.textures.addBase64('mock-cup', 'data:image/png;base64,{data}'); }})""", settle=True)
st = b.eval("""(() => { const s = window.__ship; const o = s.worldLayer.list.find(o => o.frame && /^coffee-station/.test(o.frame.name));
    return { x: o.x - o.displayWidth * o.originX, top: o.y - o.displayHeight * o.originY, w: o.displayWidth, h: o.displayHeight, frame: o.frame.name }; })()""")
print("station", st)
floor = st["top"] + st["h"]
shots = []
for urn, tap in (("left", 18.5), ("right", 32.5)):
    for side in (-1, 1):
        for k in (1, 2):
            tx = st["x"] + tap
            b.eval(f"""(() => {{ const s = window.__ship, p = s.player, w = s.world;
                (window.__mock || []).forEach(o => o.destroy());
                p.body.reset({tx} + {side} * 14, {floor}); s.mode = 'scripted'; s.script = null;
                const fr = s.cache.json.get('her-meta').anims['carry-crouch'];
                p.anims.stop(); p.setTexture('her', fr[{k}]); p.setFlipX({str(side > 0).lower()});
                const up = [27, 23, 18][{k}], top = {floor} - up - {cup.height};
                const c = s.add.image({tx}, {floor} - up, 'mock-cup').setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth + 0.002);
                const spout = {st["top"]} + 17;
                const g = s.add.graphics().setDepth(p.depth + 0.001);
                if (top + 2 > spout) g.fillStyle(0x4c3a2a, 1).fillRect(Math.round({tx}), spout, 1, top + 2 - spout);
                window.__mock = [c, g]; w.add(window.__mock); }})()""")
            pt.wait(0.1)
            im = snap(b)
            cam = b.eval("[window.__ship.cameras.main.worldView.x, window.__ship.cameras.main.worldView.y]")
            cx, cy = (st["x"] + st["w"] / 2 - cam[0]) * 2, (floor - cam[1]) * 2
            shots.append((f"{urn} urn, from the {'stern' if side > 0 else 'bow'} side, fists {[27, 23, 18][k]} px up",
                          im.crop((int(cx - 90), int(cy - 110), int(cx + 90), int(cy + 6)))))
k = 3
sheet = Image.new("RGB", (4 * (180 * k + 10), 2 * (116 * k + 24)), "white")
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(shots):
    x, y = (i % 4) * (180 * k + 10), (i // 4) * (116 * k + 24)
    sheet.paste(im.resize((180 * k, 116 * k), Image.NEAREST), (x, y))
    d.text((x + 4, y + 116 * k + 6), f"{i + 1}: {label}", fill="black")
sheet.save(HERE / "at-tap.png")
print("errors:", b.errors)
