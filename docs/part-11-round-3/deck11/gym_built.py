"""The gym and the man with the barbell in the running game, walked with real keys: gym-built-*.png."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11); K = f"{S}.world.movers.find(m => m.def?.id === 'haz_barbell_11')"; F = ImageFont.truetype("arialbd.ttf", 20)
b = pt.Browser(stepped=True); SHOTS = []
st = lambda: b.eval(f"{K}.state()")
def until(f, limit=8):
    t0 = pt.now()
    while pt.now() - t0 < limit:
        if f(): return True
        b.advance(1 / 60)
    return False
def shot(t):
    i = walk.snap(b).convert("RGB"); v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)"); VX[t] = (max(0, min(330, round(5300 - 75 - v[0]))), Y - v[1] - 106, v[1]); SHOTS.append((t, i))
def stand(x):
    pt.wait_js(b, f"{S}.mode === 'play' && !{S}.respawning && !{S}.isSafe()", 15); pt.wait(0.4); b.eval(f"{S}.lastMishap = null"); b.teleport(x, Y); pt.wait(1.2)
def close(name, cols=3):
    """The same moments close, 4 times, with the floor's own row marked at the edges."""
    out = []
    for t, i in SHOTS:
        v = b.eval(f"{S}.cameras.main.worldView.y"); c = i.crop((VX[t][0], round(VX[t][1]), VX[t][0] + 150, round(VX[t][1]) + 116)).resize((600, 464), 0); d = ImageDraw.Draw(c); d.rectangle((0, 0, d.textlength(t, font=F) + 12, 28), fill="white"); d.text((6, 3), t, fill="black", font=F)
        y = round((Y - VX[t][2] - round(VX[t][1])) * 4); [d.line((a, y, a + 24, y), fill=(255, 0, 255)) for a in (0, 576)]; out.append(c)
    o = Image.new("RGB", (cols * 606, -(-len(out) // cols) * 470), "white"); [o.paste(c, (k % cols * 606, k // cols * 470)) for k, c in enumerate(out)]; o.save(HERE / f"{name}.png"); print(name, o.size)
VX = {}
def sheet(name, cols=3):
    w, h = SHOTS[0][1].size; rows = -(-len(SHOTS) // cols); o = Image.new("RGB", (cols * (w * 2 + 8), rows * (h * 2 + 8)), "white")
    for k, (t, i) in enumerate(SHOTS):
        i = i.resize((w * 2, h * 2), 0); d = ImageDraw.Draw(i); d.rectangle((0, 0, d.textlength(t, font=F) + 12, 28), fill="white"); d.text((6, 3), t, fill="black", font=F); o.paste(i, (k % cols * (w * 2 + 8), k // cols * (h * 2 + 8)))
    o.save(HERE / f"{name}.png"); print(name, o.size); SHOTS.clear()
try:
    b.open("?reset&play&at=barbell11&did=bb1&tangerines=infinite", start=None); pt.wait(1.0)
    print(b.eval(f"{S}.checkpoints.find(c => c.id === 'cp_gym').x"), b.eval("window.__errors || []")); shot("at the start")
    b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'part-door-11-82'), true); 1"); pt.wait(0.5); shot("its glass door open"); b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'part-door-11-82'), false); 1")
    for m in (87.5, 94.0): stand(pt.exact_x(m)); shot(f"{m} m")
    stand(pt.exact_x(101.4)); b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'part-door-11-102'), true); 1"); pt.wait(0.5); shot("the aft door open"); b.eval(f"{S}.setBulkheadOpen({S}.bulkheads.find(k => k.id === 'part-door-11-102'), false); 1")
    sheet("gym-built-room")
    b.eval(f"{S}.reachCheckpoint('cp_gym')")
    for side, key, x in (("forward", "right", 5226), ("aft", "left", 5368)):
        stand(x); until(lambda: st()["mode"] == "low"); until(lambda: st()["mode"] == "up" and st()["pic"][1] >= 1); b.key(key, True)
        until(lambda: st()["gag"], 3); b.key(key, False); shot(f"from {side}: caught, h {st()['h']}")
        until(lambda: st()["h"] > 50); shot(f"{side}: up"); until(lambda: st()["mode"] == "kick"); pt.wait(0.35); shot(f"{side}: kicking")
        until(lambda: st()["mode"] == "drop" and st()["h"] < 40); shot(f"{side}: down again"); until(lambda: st()["gag"]["sat"]); pt.wait(0.2); shot(f"{side}: let go"); pt.wait(0.5); shot(f"{side}: sat"); print(st()["gag"], b.eval(f"{S}.lastMishap?.id"))
        until(lambda: not st()["gag"]); pt.wait(1.5); print("back at", b.state()["x"])
    close("gym-built-hit-close", 4); sheet("gym-built-hit")
    stand(5226); until(lambda: st()["mode"] == "up"); b.key("right", True); until(lambda: b.state()["x"] > 5229); b.tap("d", 0.05); shot("her cry"); until(lambda: b.state()["x"] > 5290); shot("her dash"); pt.wait(0.5); b.key("right", False); print("dash", b.eval(f"{S}.lastMishap?.id"), b.state()["x"])
    stand(5222); b.tap("right", 0.03); until(lambda: st()["mode"] == "low"); b.tap("f", 0.05); got = until(lambda: st()["fruit"], 4); shot(f"a tangerine {got}"); until(lambda: st()["mode"] == "eat"); pt.wait(0.45); shot("eating")
    b.key("right", True); until(lambda: b.state()["x"] > 5300); shot("under it"); pt.wait(0.5); b.key("right", False); until(lambda: st()["mode"] == "ate", 5); shot("done"); close("gym-built-fruit-close"); sheet("gym-built-fruit")
finally:
    b.close()
