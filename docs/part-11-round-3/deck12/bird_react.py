"""The birdwatcher's two reactions in the running game, before he is built: her real dash past him, his look after her (`level`); a tangerine, his hand up
(`offer`), the pool's real gull down to his palm for it (`FoodGulls.grab`), his delight (`joy`). The fruit's way to his palm is this script's. -> bird-dash.gif,
bird-tangerine.gif and a sheet of each."""
import base64, io, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y
from PIL import Image, ImageDraw
RAW, HERE = R / "assets/source/people/birdwatcher-raw", Path(__file__).parent
FPS, S, G, Y = 20, "window.__ship", "window.__ship.world.foodGulls.gull_pool", floor_y(12)
PALM, HIGH = 17, 53                        # his palm from his middle and over the floor
clips = {n: [Image.open(f) for f in sorted((RAW / "clean" / n).glob("*.png"))] for n in ("walk", "level", "offer", "joy")}
def stage(b, at):
    b.open("?reset&play&at=sundeck&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(1.5)
    b.teleport(exact_x(at), Y); b.wait(1)
    b.eval(f"(c => {{ c.stopFollow(); c.centerOn({exact_x(142.4)}, {Y - 65}); }})({S}.cameras.main)")
    for n, fr in clips.items():
        for i, im in enumerate(fr):
            f = io.BytesIO(); im.save(f, "PNG"); d = base64.b64encode(f.getvalue()).decode()
            b.eval(f"new Promise(q => {{ const t = {S}.textures, k = 'bw-{n}{i}'; if (t.exists(k)) return q(1); t.once('addtexture-' + k, () => q(1)); t.addBase64(k, 'data:image/png;base64,{d}'); }})", settle=True)
    b.eval(f"(s => {{ window.__bw = s.add.image(0, 0, 'bw-walk0').setOrigin(0.5, 68 / 72).setDepth(s.DEPTH.player - 0.2);"
           f" window.__fr = s.add.image(0, 0, 'tangerine').setDepth(s.DEPTH.player - 0.1).setVisible(false); s.world.add([window.__bw, window.__fr]); }})({S})")
def show(b, key, x, left=False): b.eval(f"window.__bw.setTexture('bw-{key}').setPosition({round(x)}, {Y}).setFlipX({str(left).lower()})")
def save(name, shots, cols=4, rows=3):
    g = [i.crop((0, 20, 480, 220)).resize((960, 400), Image.NEAREST) for i in shots]
    g[0].save(HERE / f"{name}.gif", save_all=True, append_images=g[1:], duration=1000 // FPS, loop=0)
    n = cols * rows; o = Image.new("RGB", (cols * 364, rows * 164)); d = ImageDraw.Draw(o)
    for k in range(n):
        j = k * (len(shots) - 1) // (n - 1); o.paste(shots[j].crop((60, 45, 420, 205)), (k % cols * 364, k // cols * 164)); d.text((k % cols * 364 + 4, k // cols * 164 + 2), f"{j / FPS:.2f} s", fill=(180, 0, 0))
    o.save(HERE / f"{name}.png")
tick = lambda b: b.advance(1 / FPS - 1 / 60)
b = pt.Browser(stepped=True)
try:
    # Her dash past him.
    stage(b, 139.3); shots = []; x, w, t0 = exact_x(142.0), 0.0, None
    b.key("right", True)
    for n in range(int(FPS * 4.4)):
        if n == 12: b.key("d", True)
        if n == 15: b.key("d", False)
        if n == 34: b.key("right", False)
        tick(b); her = b.state()["x"]
        if t0 is None and her > x - 20: t0 = n
        if t0 is None: x += 60 / FPS; w += 60 / FPS; show(b, f"walk{int(w / 4.55) % 12}", x)
        else:
            k = (n - t0) / FPS; i = int(k * 14) if k < 0.6 else 8 if k < 1.7 else 8 - int((k - 1.7) * 14)
            if i >= 0: show(b, f"level{min(8, i)}", x)
            else: x += 60 / FPS; w += 60 / FPS; show(b, f"walk{int(w / 4.55) % 12}", x)
        shots.append(walk.snap(b))
    print("dash: her", her, b.state()["mode"], "him", x); save("bird-dash", shots)
    # The tangerine.
    stage(b, 140.0); shots = []; x, w = exact_x(141.3), 0.0; hx = b.state()["x"]; px, py = None, Y - HIGH
    print(walk.js(b, f"[{G}.state, {G}.diver.x, {G}.off()]")); taken = None
    for n in range(int(FPS * 6.2)):
        k = n / FPS - 0.7
        if k < 0: x += 60 / FPS; w += 60 / FPS; show(b, f"walk{int(w / 4.55) % 12}", x)
        elif taken is None:
            i = min(7, int(k * 12)); show(b, f"offer{i}", x); px = x + PALM
            f = min(1, k / 0.55); fx, fy = hx + 8 + (px - hx - 8) * f, Y - 40 + (py - 4 - Y + 40) * f - 26 * 4 * f * (1 - f)
            b.eval(f"window.__took || window.__fr.setVisible(true).setPosition({round(fx)}, {round(fy)})")
            if k > 1.0 and walk.js(b, f"{G}.state") == "idle":
                print("grab", walk.js(b, f"{G}.grab(window.__fr, 'stub', {G}.def.y, 60, {{ up: 144 + {HIGH} + 8, took: () => {{ window.__fr.setVisible(false); window.__took = 1; }} }})"))
            if walk.js(b, "!!window.__took"): taken = n
        else:
            b.eval(f"{G}.loot.setTexture('tangerine')"); j = (n - taken) / FPS
            i = 7 if j < 0.25 else -1 if int((j - 0.25) * 11) > 16 else int((j - 0.25) * 11)
            if j < 0.25: show(b, "offer7", x)
            elif i >= 0: show(b, f"joy{i}", x)
            else: x += 60 / FPS; w += 60 / FPS; show(b, f"walk{int(w / 4.55) % 12}", x)
        tick(b); shots.append(walk.snap(b))
    print("taken at", taken and taken / FPS, b.errors); save("bird-tangerine", shots)
finally:
    b.close()
