"""The bouquet nobody caught: the old man's toss back and the bride's next throw, in the running game. A strip and a GIF at 70 ms a frame."""
import sys, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
W = "window.__ship.world"; F = ImageFont.truetype("arialbd.ttf", 18); b = pt.Browser(stepped=True); fr = []
try:
    b.open("?reset&play&at=chapel&did=bb1,bb5,engineer,horn,lady,wedding&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(.6); b.teleport(b.eval(f"{W}.data.bow.wedding.chapelX") + 4, pt.D12); pt.wait(.3); b.tap("e"); pt.wait(1.2)
    x0 = b.eval(f"{W}.story.cer.x0"); pt.hold_until(b, "right", lambda s: s["x"] > x0 + 60, 3); pt.wait_js(b, f"{W}.story.cerR() > 7.9", 9)
    for k in range(int(5.2 / .07)): fr.append((b.eval(f"{W}.story.cerR()"), b.eval(f"{W}.story.cer.shift"), walk.snap(b).convert("RGB"))); pt.wait(.07)
    print(len(fr), b.errors[:2])
finally: b.close()
v = [(r if s == 0 else r + s, im) for r, s, im in fr]; g = [im.resize((im.width * 2, im.height * 2), 0) for _, im in v]; g[0].save(HERE / "toss-again.gif", save_all=True, append_images=g[1:], duration=70, loop=0)
pick = [8.15, 8.45, 8.9, 9.55, 9.7, 9.85, 10.1, 10.4, 10.7, 10.9, 11.0, 11.2, 11.5, 11.8, 12.2, 12.5]; o = Image.new("RGB", (4 * 484, 4 * 184), "white"); d = ImageDraw.Draw(o)
for k, t in enumerate(pick):
    r, im = min(v, key=lambda q: abs(q[0] - t)); x, y = k % 4 * 484, k // 4 * 184; o.paste(im.crop((0, 45, 480, 205)), (x, y + 20)); d.text((x + 4, y), f"{r - 8.15:.1f} s", fill="black", font=F)
o.save(HERE / "toss-again.png")
