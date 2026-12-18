"""The goal from elsewhere: from deck 11 under the bar and from outside (O), a goal on; and the link walked exactly as given. fan-seen.png"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image
S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fan_12')"
b = pt.Browser(stepped=True)
try:
    b.open("?play&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(1)
    print("start", b.state()["x"] / 48 - 10, b.eval(f"{Q}.state().stage"))
    b.key("left", True); b.wait(2.2); b.key("left", False); print("ran left to", b.state()["x"] / 48 - 10, b.eval(f"{S}.lastMishap?.id ?? null"))
    b.teleport(pt.exact_x(94.8), pt.floor_y(11)); b.wait(0.6); b.eval(f"{Q}.t = {Q}.marks.land + 0.1; 1"); b.wait(0.3); a = walk.snap(b).convert("RGB"); print(b.eval(f"{Q}.state()")["stage"])
    b.teleport(pt.exact_x(97), pt.D12); b.wait(0.6); b.eval(f"{Q}.t = {Q}.marks.goal - 0.02; 1"); b.wait(0.1); b.tap("o"); b.wait(1.5); c = walk.snap(b).convert("RGB")
    o = Image.new("RGB", (970, 270)); o.paste(a, (0, 0)); o.paste(c, (490, 0)); o.resize((1940, 540), 0).save(Path(__file__).with_name("fan-seen.png")); print(b.errors[:3])
finally: b.close()
