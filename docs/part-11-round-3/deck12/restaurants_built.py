"""Le Bistro, Los Lobos and the terrace's lamp as built: restaurants-built.png (both whole; the lamp dark, then lit as she comes to the
door from the climb, by key), restaurants-built-round.png (from deck 11 under them, from outside, both doors open)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y, hold_until, wait, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18); m = lambda x: round(x / 48 - 10, 2)
def sheet(shots, name, cols=2):
    rows = -(-len(shots) // cols); o = Image.new("RGB", (970 * cols, 566 * rows), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(shots):
        x, y = i % cols * 970, i // cols * 566; d.text((x + 6, y + 2), t, "black", F); o.paste(im.resize((960, 540), 0), (x, y + 24))
    o.save(OUT / name)
b = pt.Browser(stepped=True); A, B = [], []; snap = lambda: walk.snap(b).convert("RGB")
try:
    b.open("?reset&play&at=terrace&did=bb1,bb5&regions=1,2,3,4,5,6,7", start=None); wait(0.8)
    print("start", m(b.state()["x"]), b.eval(f"{S}.save.lastCheckpoint"), b.eval(f"(() => {{ const c = {S}.checkpoints.find(c => c.id === 'cp_12_terrace'); return [c.x, c.y, c.lamp.x, c.lamp.y] }})()"))
    A.append(("the terrace, the lamp dark", snap()))
    hold_until(b, "left", lambda st: st["x"] < 10766, 5); wait(1); print("lamp", b.eval(f"{S}.save.lastCheckpoint"), m(b.state()["x"])); A.append(("the lamp lit as she comes to the door", snap()))
    b.tap("e"); wait(0.2); hold_until(b, "left", lambda st: st["x"] < 10728, 4); wait(0.3); A.append(("Los Lobos, the terrace's door open", snap()))
    hold_until(b, "left", lambda st: st["x"] < exact_x(212.2), 4); wait(1); A.append(("Los Lobos", snap()))
    b.teleport(exact_x(208) + 22, pt.D12); wait(0.2); b.tap("e"); wait(0.4); A.append(("between the two, the door open", snap()))
    b.teleport(exact_x(204), pt.D12); wait(1.2); A.append(("Le Bistro", snap()))
    # a flare sends her back to it
    b.eval(f"{S}.lastMishap = null"); b.teleport(exact_x(194), pt.D12); wait(0.3)
    for _ in range(6):
        hold_until(b, "left", lambda st: b.eval(f"!!{S}.lastMishap || {S}.respawning") or st["x"] < exact_x(184), 9)
        if b.eval(f"!!{S}.lastMishap"): break
        b.teleport(exact_x(194), pt.D12); wait(1.3)
    print("hit", b.eval(f"{S}.lastMishap?.id"), "at", m(b.state()["x"])); wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 16); wait(0.4); st = b.state(); print("back", m(st["x"]), st["y"] == pt.D12)
    wait(9); st = b.state(); print("ten seconds there:", m(st["x"]), b.eval(f"{S}.mode"))
    b.teleport(exact_x(206), floor_y(11)); wait(1.2); B.append(("from deck 11 under them", snap()))
    b.teleport(exact_x(209), pt.D12); wait(0.5); b.tap("o"); wait(1.5); B.append(("from outside (O)", snap())); b.tap("o"); wait(0.8)
    print(b.errors[:3])
finally: b.close()
sheet(A, "restaurants-built.png"); sheet(B, "restaurants-built-round.png")
