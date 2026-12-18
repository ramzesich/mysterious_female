"""Le Bistro with its people as built, from the running game: bistro-built.png (the moments in the full view), bistro-built.gif (a round)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, hold_until, wait, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_violin_12')"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18)
b = pt.Browser(stepped=True); snap = lambda: walk.snap(b).convert("RGB"); st = lambda: b.eval(f"{Q}.state()"); A = []
try:
    b.open("?reset&play&at=bistro&cards=all&tangerines=infinite", start=None); wait(0.5); b.teleport(exact_x(202.9), pt.D12); wait(0.6); print(st()); b.eval(f"{Q}.go('lady'); 1")
    G = []
    for i in range(int(14.2 * 12)):
        im = snap(); v = b.eval(f"{S}.cameras.main.worldView.x"); a = round(10176 - v) - 6; G.append(im.crop((a, 84, a + 298, 186)).resize((894, 306), 0)); wait(1 / 12 - 1 / 60)
        if i in (14, 60, 100): s = st(); A.append((f"{s['stage']}{', the kiss' if s['kissing'] else ''}", im)); print(i, s)
    G[0].save(OUT / "bistro-built.gif", save_all=True, append_images=G[1:], duration=80, loop=0)
    # dashed through, walking
    wait_js(b, f"{Q}.state().stage === 'walk' && {Q}.state().way > 0 && {Q}.p.x > 10310", 20); b.teleport(b.eval(f"{Q}.p.x") - 70, pt.D12); b.hold("right", 0.12); b.key("right", True); b.tap("d")
    ok = wait_js(b, f"{Q}.state().act === 'note'", 2); b.key("right", False); wait(0.55); print("dash", ok, st(), b.eval(f"{S}.lastMishap?.id ?? null")); A.append(("dashed through: the wrong note", snap())); wait(2)
    # a tangerine at her, walking back
    wait_js(b, f"{Q}.state().stage === 'walk' && {Q}.state().way < 0", 20); b.teleport(b.eval(f"{Q}.p.x") - 120, pt.D12); b.hold("right", 0.06); b.tap("f")
    ok = wait_js(b, f"{Q}.state().act === 'bat'", 2); wait(0.3); A.append(("a tangerine batted back", snap())); wait(0.5); print("bat", ok, st(), b.eval(f"{S}.loose.all.map(t => [Math.round(t.img.x - {Q}.p.x), Math.round(t.img.body?.velocity.x ?? 0)])"))
    # run into
    b.eval(f"{S}.lastMishap = null"); wait_js(b, f"{Q}.state().stage === 'walk' && !{Q}.act", 20); b.teleport(b.eval(f"{Q}.p.x") - 60, pt.D12); wait(0.05); b.hold("right", 0.5); print("run into", b.eval(f"[{S}.lastMishap?.id, {S}.mode]"), st()); wait(0.5); A.append(("run into", snap()))
    print(b.errors[:3])
finally: b.close()
o = Image.new("RGB", (970 * 2, 566 * 3), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(A[:6]): d.text((i % 2 * 970 + 6, i // 2 * 566 + 2), t, "black", F); o.paste(im.resize((960, 540), 0), (i % 2 * 970, i // 2 * 566 + 24))
o.save(OUT / "bistro-built.png")
