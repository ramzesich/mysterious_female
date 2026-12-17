"""The tai chi class moving on its spot in the running game, before it is built: the rhythm once round (taichi-rhythm.gif), and her real dash past the three
in the pose, the man's wobble (taichi-dash.gif); a sheet of each. Run from tools/: python ../docs/part-11-round-3/deck12/taichi_clips.py"""
import base64, io, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw, ImageFont
RAW, HERE = R / "assets/source/people/taichi-raw", Path(__file__).parent
FPS, S, Y = 20, "window.__ship", floor_y(12); font = ImageFont.load_default(13)
AT = {"12AB": 116.5, "12AC": 119, "12AD": 121.5}
STEP = {"12AB": [("slow", 1), ("slow", 2), ("slow", 3), ("slow", 4), ("step", 4), ("step", 5), ("step", 6)], "12AC": [("slow", i) for i in range(1, 9)], "12AD": [("slow", i) for i in range(1, 10)]}
RAIL, IN, HOLD = 3.0, 0.9, 2.0; ROUND = RAIL + IN + HOLD + IN
def frame(l, t, wob=None):
    """(clip, frame, how washed 0 to 1) at `t` s into the round, from the rail on; `wob` s into his wobble."""
    if wob is not None and 0 <= wob < 1.5: return "wobble", min(16, int(wob * 16 / 1.5)), 0
    t %= ROUND; n = len(STEP[l])
    if t < RAIL: return "arms", min(12, int(t / RAIL * 13)), min(1, t / 0.22)
    t -= RAIL
    if t < IN: return *STEP[l][int(t / IN * n)], max(0, 1 - t / 0.22)
    t -= IN
    if t < HOLD: return "hold", min(8, int(t / HOLD * 9)), 0
    return *STEP[l][n - 1 - min(n - 1, int((t - HOLD) / IN * n))], 0
def stage(b, her):
    b.open("?reset&play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(1)
    b.teleport(exact_x(her), Y); b.wait(1.2)
    b.eval(f"(c => {{ c.stopFollow(); c.centerOn({exact_x(120.4)}, {Y - 65}); }})({S}.cameras.main)")
    for l in AT:
        for c in ("arms", "slow", "step", "hold", "wobble"):
            for f in sorted((RAW / "clean" / f"{l}-{c}").glob("*.png")):
                d = base64.b64encode(f.read_bytes()).decode(); k = f"tc-{l}-{c}-{int(f.stem)}"
                b.eval(f"new Promise(q => {{ const t = {S}.textures; t.once('addtexture-{k}', () => q(1)); t.addBase64('{k}', 'data:image/png;base64,{d}'); }})", settle=True)
    b.eval(f"""(s => {{ window.__tc = {{}}; for (const [l, x] of {[[l, round(exact_x(m))] for l, m in AT.items()]}) {{
        const a = s.add.image(x, {Y + 1}, 'tc-' + l + '-arms-0').setOrigin(0.5, 76 / 80).setFlipX(true).setDepth(8.3), w = s.add.image(x, {Y + 1}, 'tc-' + l + '-arms-0').setOrigin(0.5, 76 / 80).setFlipX(true).setDepth(8.301);
        w.setTint(15327180).setTintMode(Phaser.TintModes.FILL); s.world.add([a, w]); window.__tc[l] = [a, w]; }} }})({S})""")
def show(b, t, wob=None):
    for l in AT:
        c, i, k = frame(l, t, wob if l == "12AC" else None); b.eval(f"(([a, w]) => {{ a.setTexture('tc-{l}-{c}-{i}'); w.setTexture('tc-{l}-{c}-{i}').setAlpha({0.2 * k}); }})(window.__tc['{l}'])")
def save(name, shots, cols, rows, box):
    g = [i.crop((0, 60, 480, 225)).resize((960, 330), Image.NEAREST) for i in shots]; g[0].save(HERE / f"{name}.gif", save_all=True, append_images=g[1:], duration=1000 // FPS, loop=0)
    n = cols * rows; w, h = box[2] - box[0], box[3] - box[1]; o = Image.new("RGB", (cols * (w + 4), rows * (h + 4)), "white"); d = ImageDraw.Draw(o)
    for k in range(n): j = k * (len(shots) - 1) // (n - 1); p = (k % cols * (w + 4), k // cols * (h + 4)); o.paste(shots[j].crop(box), p); d.text((p[0] + 4, p[1] + 2), f"{j / FPS:.2f} s", fill=(180, 0, 0), font=font)
    o = o.resize((o.width * 2, o.height * 2), Image.NEAREST); o.save(HERE / f"{name}.png")
tick = lambda b: b.advance(1 / FPS - 1 / 60)
b = pt.Browser(stepped=True)
try:
    stage(b, 124.9); b.hold("left", 0.1); b.wait(0.5); shots = []
    for n in range(round(ROUND * FPS)): show(b, n / FPS); tick(b); shots.append(walk.snap(b))
    save("taichi-rhythm", shots, 3, 6, (0, 110, 480, 205))
    stage(b, 125.3); shots = []; wob = None; show(b, RAIL + IN + 0.1); b.wait(0.3); b.key("left", True)
    for n in range(int(FPS * 3.4)):
        if n == 5: b.key("d", True)
        if n == 8: b.key("d", False)
        if n == 60: b.key("left", False)
        her = b.state()["x"]
        if wob is None and her < exact_x(119) + 18: wob = n
        show(b, RAIL + IN + min(1.95, 0.1 + n / FPS * 0.55), None if wob is None else (n - wob) / FPS); tick(b); shots.append(walk.snap(b))
    print("her", her, b.state()["mode"], "wobble from", wob, b.errors[:2]); save("taichi-dash", shots, 3, 5, (0, 110, 480, 205))
finally: b.close()
