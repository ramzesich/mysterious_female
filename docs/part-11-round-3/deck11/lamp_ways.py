"""The lamp by the spa's door (L8): the ways into the spa in region 9 walked with real keys, and where a hit in it puts her; the link: lamp-play.png"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"
b = pt.Browser(stepped=True)
pt_m = lambda: (round(b.state()["x"] / 48 - 10, 1), round(12 - (b.state()["y"] - 416) / 144, 1))
cp = lambda: b.eval(f"{S}.save.lastCheckpoint")
DID = "did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all"
def into_spa(tag):
    print(tag, "deck 11 lobby", pt_m(), cp())
    print("  to the stove:", repr(pt.walk_to(b, 11, 51.7, limit=40)), pt_m(), cp(), b.eval(f"{S}.lastMishap && {S}.lastMishap.id"))
    n = 0
    while not b.eval(f"{S}.lastMishap && {S}.lastMishap.id") and n < 100: b.wait(0.2); n += 1
    print("  hit:", b.eval(f"{S}.lastMishap && {S}.lastMishap.id"), pt_m())
    b.wait(14); print("  back at:", pt_m(), cp(), b.state()["mode"])
(x10, _), (x11, _) = pt.flight_feet("stairs-forward-10-11")
print("flight", x10 / 48 - 10, x11 / 48 - 10)
try:
    b.open("?reset&play&at=cagneys&" + DID, start=None); b.wait(0.5)
    print("start", pt_m(), cp())
    print("past Cagney's lamp:", repr(pt.walk_to(b, 12, 162.0)), pt_m(), cp())
    b.teleport(pt.exact_x(100), pt.floor_y(12)); b.wait(0.4)
    print("to the forward lobby:", repr(pt.walk_to(b, 12, x10 / 48 - 10, limit=30)), pt_m(), cp())
    print("down:", pt.stairs_to(b, 11, at=x10), pt_m(), cp())
    into_spa("from deck 12:")
    b.open("?reset&play&at=bridge&" + DID, start=None); b.wait(1.0)
    print("\nbridge start", pt_m(), cp())
    b.teleport(pt.exact_x(68), pt.floor_y(10)); b.wait(0.3)
    print("to the lobby:", repr(pt.walk_to(b, 10, x10 / 48 - 10, limit=40)), pt_m(), cp())
    print("up:", pt.stairs_to(b, 11, at=x10), pt_m(), cp())
    into_spa("from the bridge:")
    print("errors", b.eval("window.__errors || []"))
    b.open("?play&at=gym&cards=all", start=None); b.wait(1.0)
    print("\nthe link", pt_m(), cp())
    print("  into the spa:", repr(pt.walk_to(b, 11, 72.6, limit=40)), pt_m(), cp()); b.wait(1.2)
    walk.snap(b).convert("RGB").resize((960, 540), 0).save(Path(__file__).resolve().parent / "lamp-play.png")
    into_spa("from the gym:")
    b.wait(12); print("  twelve seconds there:", b.eval(f"{S}.lastMishap && {S}.lastMishap.id"), pt_m(), b.eval("window.__errors || []"))
finally:
    b.close()
