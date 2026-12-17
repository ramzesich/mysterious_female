"""The cake's fall in the running game: back over her, ahead of her, knocked out of her hands. cake-fall.png (a strip), cake-fall.gif (70 ms frames of game time)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw, ImageFont
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 20); R = []; GIF = []
b = pt.Browser(stepped=True)
def run(name, start):
    b.eval(f"{W}.carryBox.take('cake'); 1"); b.teleport(pt.exact_x(125 - 6 * len(R)), 416); b.hold("left", 0.5); pt.wait(0.4); b.key("left", True); pt.wait(0.3); start(); fr = []
    for i in range(26):
        fr.append(walk.snap(b).convert("RGB")); pt.wait(0.07)
        if i == 12: b.key("left", False)
        if i in (4, 24): print(name, i, b.state()["mode"], b.eval(f"{S}.player.frame.name"))
    R.append((name, fr)); pt.wait(1)
try:
    b.open("?reset&play&at=cagneys&did=bb1,bb5,engineer,horn,lady,cake_asked&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1)
    run("Falls back, over her", lambda: b.eval(f"{W}.carryBox.lean = 0.995; 1")); pt.wait(0.5)
    run("Falls ahead", lambda: b.eval(f"{W}.carryBox.lean = -1.1; 1")); pt.wait(0.5)
    run("Knocked out of her hands", lambda: b.eval(f"{W}.carryBox.spill({S}.player.x - 20); 1"))
    pt.wait(0.6); b.hold("right", 0.9); pt.wait(0.2); walk.snap(b).convert("RGB").save(HERE / "cake-left-behind.png"); print(b.errors[:3])
finally: b.close()
pick = [0, 3, 6, 8, 10, 12, 14, 18]; box = (150, 60, 300, 196); w, h = 150 * 2, 136 * 2
o = Image.new("RGB", (len(pick) * (w + 4), len(R) * (h + 34)), "white"); d = ImageDraw.Draw(o)
for r, (t, fr) in enumerate(R):
    d.text((4, r * (h + 34) + 6), t, fill="black", font=F)
    for k, i in enumerate(pick): o.paste(fr[i].crop(box).resize((w, h), 0), (k * (w + 4), r * (h + 34) + 30))
o.save(HERE / "cake-fall.png"); print(o.size)
G = []
for t, fr in R:
    for f in fr:
        g = Image.new("RGB", (600, 576), "white"); ImageDraw.Draw(g).text((6, 6), t, fill="black", font=F); g.paste(f.crop(box).resize((600, 544), 0), (0, 32)); G.append(g)
G[0].save(HERE / "cake-fall.gif", save_all=True, append_images=G[1:], duration=70, loop=0)
