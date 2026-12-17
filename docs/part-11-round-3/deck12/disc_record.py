"""The shuffleboard in the running game: a round of it timed, its frames, and the two washes side by side."""
import sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; W = f"{S}.world"; H = f"{W}.story.shuffle"; F = ImageFont.truetype("arialbd.ttf", 20); b = pt.Browser(stepped=True); fr = []
try:
    b.open("?play&at=shuffle12&did=bb1,bb5,engineer,horn,lady&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(.5); print(b.state(), b.errors[:3]); b.eval(f"{S}.scareContact=()=>null; 1"); b.teleport(pt.exact_x(158.2), pt.D12); pt.wait(1)
    pt.wait_js(b, f"{H}.turn === 0 && {H}.t < 60", 9); t0 = pt.now(); last = None
    while pt.now() - t0 < 6.6:
        st = b.eval(f"{H}.state()"); fr.append((pt.now() - t0, st, walk.snap(b).convert("RGB")))
        if (st["turn"], st["sliding"]) != last: last = (st["turn"], st["sliding"]); print(f"{pt.now() - t0:5.2f}", st)
        pt.wait(.07)
    print("wash", b.eval(f"JSON.stringify([{W}.people.byId.amb_shuffle_a, {W}.people.byId.amb_shuffle_b].map(p => p.washK))"), b.errors[:3])
    pics = []
    for v, t in ((.12, "12%"), (.20, "20%")):
        b.eval(f"(() => {{ const h={S}.highlight, f=h.figureLevel.bind(h); h.__f ??= f; h.figureLevel = p => {{ const r = {{...h.__f(p)}}; if (/amb_shuffle/.test(p.id)) r.k = {v}; return r; }}; return 1; }})()"); pt.wait(.8); pt.wait_js(b, f"{H}.turn === 0 && {H}.t < 100", 9); pics.append((t, walk.snap(b).convert("RGB")))
finally: b.close()
g = [im.resize((960, 540), 0) for _, _, im in fr]; g[0].save(HERE / "disc-play.gif", save_all=True, append_images=g[1:], duration=70, loop=0)
pick = [0.1, 1.45, 1.7, 2.1, 2.7, 3.2, 4.4, 4.6, 4.8, 5.1, 5.6, 6.2]; o = Image.new("RGB", (3 * 484, 4 * 128), "white"); d = ImageDraw.Draw(o)
for k, t in enumerate(pick): q = min(fr, key=lambda q: abs(q[0] - t)); x, y = k % 3 * 484, k // 3 * 128; o.paste(q[2].crop((0, 88, 480, 188)), (x, y + 24)); d.text((x + 4, y), f"{q[0]:.1f} s", fill="black", font=F)
o.save(HERE / "disc-play.png")
o = Image.new("RGB", (960, 2 * 250), "white"); d = ImageDraw.Draw(o)
for k, (t, im) in enumerate(pics): d.text((4, k * 250 + 2), "Both players washed " + t, fill="black", font=F); o.paste(im.crop((60, 88, 380, 163)).resize((960, 225), 0), (0, k * 250 + 25))
o.save(HERE / "disc-wash.png")
