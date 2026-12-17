"""The refill in the running game, frame by frame (icecream-refill.gif, icecream-refill.png), and the machine's bubble with the real can."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; W = f"{S}.world"; F = ImageFont.truetype("arialbd.ttf", 18); b = pt.Browser(stepped=True)
try:
    b.open("?play&at=icecream&did=bb5&cards=all", start=None); pt.wait(1.2)
    X, Y = b.eval(f"(L => [L.machineX, L.y])({W}.story.L)"); b.teleport(X - 40, Y); pt.wait(0.8)
    def grab(): v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)"); x, y = round(X - 70 - v[0]), round(Y - 112 - v[1]); return walk.snap(b).convert("RGB").crop((x, y, x + 140, y + 124)).resize((560, 496), 0)
    G = [grab()]
    b.teleport(X - 18, Y); pt.wait(0.4); b.tap("e"); 
    for _ in range(14): pt.wait(0.07); G.append(grab())
    pt.wait(2.0); b.eval(f"{W}.carryBox.take('canister'); 1"); b.teleport(X - 44, Y); pt.wait(0.3); n0 = len(G); G.append(grab()); b.key("right", True); pt.wait(0.18); b.key("right", False); pt.wait(0.1); b.tap("e")
    for _ in range(46): pt.wait(0.07); G.append(grab())
    print(b.eval(f"{S}.progress.has('refilled')"), b.eval("window.__errors || []"), b.state()["mode"])
finally:
    b.close()
G[0].save(HERE / "icecream-refill.gif", save_all=True, append_images=G[1:], duration=70, loop=0)
pick = [5] + [n0 + k for k in (1, 5, 7, 9, 11, 13, 15, 17, 19, 22, 30)]
o = Image.new("RGB", (4 * 424, 3 * 376), "white")
for k, i in enumerate(pick):
    c = G[min(i, len(G) - 1)].resize((420, 372), 0); d = ImageDraw.Draw(c); d.rectangle((0, 0, 30, 24), fill="white"); d.text((8, 2), str(k + 1), fill="black", font=F); o.paste(c, (k % 4 * 424, k // 4 * 376))
o.save(HERE / "icecream-refill.png")
