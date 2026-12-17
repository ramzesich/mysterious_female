"""The studio from round it: outside (O), decks 10 and 12, the forward lobby, the salon, each glass door open: aerobics-round.png; what of the band's is seen each time."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; B = f"{S}.world.movers.find(m => m.def?.id === 'haz_band_11')"; b = pt.Browser(stepped=True); out = []
def shot(t):
    i = walk.snap(b).convert("RGB"); d = ImageDraw.Draw(i); d.rectangle((0, 0, 479, 12), fill="black"); d.text((4, 1), t, fill="white"); out.append(i)
    print(t, b.eval(f"(q => [q.people[0].sprite.alpha, q.people[0].sprite.visible, q.far.alpha, q.near.alpha])({B})"))
try:
    b.open("?reset&play&at=salon11&cards=all", start=None); b.wait(1.0)
    b.eval(f"{S}.reachCheckpoint('cp_spa')")
    if "all" in sys.argv:
        for t, d, m in (("in it", 11, 68.2), ("deck 12 over it", 12, 70), ("deck 10 under it", 10, 70), ("the forward lobby", 11, 76), ("the salon", 11, 60)):
            b.teleport(pt.exact_x(m), pt.floor_y(d)); b.tap("right", .04); b.wait(1.8); shot(t)
    b.teleport(pt.exact_x(65) + 14, pt.floor_y(11)); b.tap("left", .05); b.tap("e"); b.wait(1.2); shot("forward door open")
    b.teleport(pt.exact_x(74) - 14, pt.floor_y(11)); b.wait(1.2); b.tap("right", .05); b.tap("e"); b.wait(1.2); shot("aft door open")
    b.teleport(pt.exact_x(68.2), pt.floor_y(11)); b.wait(1.5); shot("in it"); b.tap("o"); b.wait(2); shot("outside"); b.tap("o"); b.wait(2); shot("back in it")
    b.eval(f"{S}.progress.setFlag?.('catch')"); b.wait(1); shot("after the catch"); print(b.eval(f"{B}.state()"))
    print("errors", b.eval("window.__errors || []"))
finally: b.close()
w, h = out[0].size; o = Image.new("RGB", (w * 3, h * -(-len(out) // 3))); [o.paste(i, (k % 3 * w, k // 3 * h)) for k, i in enumerate(out)]; o.save(HERE / "aerobics-round.png")
