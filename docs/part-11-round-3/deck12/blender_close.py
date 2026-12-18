"""Los Lobos' bartender enlarged from the running game: blender-close.png; and the burst from outside and from deck 11: blender-outside.png."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y, wait, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22); D12 = pt.D12
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_blender_12')"; b = pt.Browser(stepped=True); A = []; O = []
def snap(t):
    v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); x, y = round(exact_x(208) - v[0]), round(288 - v[1]); A.append((t, walk.snap(b).convert("RGB").crop((x, y, x + 160, y + 136))))
try:
    b.open("?reset&play&at=terrace&cards=all", start=None); wait(0.5); b.teleport(exact_x(208) + 30, D12); wait(0.3); b.eval(f"{S}.save.tangerines = 5; {S}.refreshHud(); 1")
    b.hold("right", 0.03); wait(0.6); snap("tossing")
    wait_js(b, f"{Q}.state().stage === 'judder'", 12); b.eval(f"{S}.lastMishap = null"); snap("the blender judders"); wait_js(b, f"{Q}.state().stage === 'wet'", 2); wait(0.35); snap("the burst"); wait_js(b, f"!!{Q}.pic", 3); wait(0.2); snap("caught standing"); wait(0.35); snap("caught, a moment on"); wait(1.3); snap("dripping"); print(b.eval(f"{S}.lastMishap"))
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 12); b.teleport(exact_x(208) + 14, D12); b.hold("right", 0.03); wait_js(b, f"{Q}.state().mode === 'toss'", 8); wait(0.1); b.tap("f"); print("took", wait_js(b, f"{Q}.state().mode === 'serve'", 2)); wait(0.3); snap("a tangerine caught"); wait(1.1); snap("squeezed"); wait_js(b, f"{Q}.state().glass", 4); wait(0.3); snap("the glass he leaves")
    b.eval(f"{S}.world.cry = null"); wait_js(b, f"{Q}.state().mode === 'toss'", 6); b.key("right", True); wait(0.05); b.tap("d"); wait(0.32); snap("her dash past him"); b.key("right", False); wait(0.65); snap("the bottle hugged"); print(b.eval(f"{Q}.state()"), b.eval(f"{S}.lastMishap?.what"))
    # the burst seen from outside and from the deck under it
    b.teleport(exact_x(211.6), D12); wait_js(b, f"{Q}.state().stage === 'wet'", 14); wait(0.45); b.tap("o"); wait(1.2); O.append(("from outside, O pressed in the burst", walk.snap(b).convert("RGB"))); b.tap("o"); wait(1)
    b.teleport(exact_x(211.6), D12); wait_js(b, f"{Q}.state().stage === 'wet'", 14); wait(0.4); b.teleport(exact_x(210), floor_y(11)); wait(0.3); O.append(("from deck 11, left in the burst", walk.snap(b).convert("RGB"))); print(b.errors[:3])
finally: b.close()
o = Image.new("RGB", (4 * 490, 3 * 440), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(A): x, y = i % 4 * 490, i // 4 * 440; d.text((x + 4, y + 2), t, "black", F); o.paste(im.resize((480, 408), 0), (x, y + 28))
o.save(OUT / "blender-close.png"); o = Image.new("RGB", (970 * 2, 570), "white"); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(O): d.text((i * 970 + 4, 2), t, "black", F); o.paste(im.resize((960, 540), 0), (i * 970, 28))
o.save(OUT / "blender-outside.png")
