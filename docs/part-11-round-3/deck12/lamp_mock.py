"""Lamp L4 (the terrace's door, 213.8 m): three places for it, in the running game, dark and lit; and where a flare's hit sends
her, today and with the lamp. lamp-mock.png (labelled), lamp-mock-close.png"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y, hold_until, wait, wait_js
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; m = lambda x: round(x / 48 - 10, 2); D = 10744
OUT = Path(__file__).resolve().parent
F = ImageFont.truetype("arialbd.ttf", 20)
# side: where she passes it and comes back; the lamp in profile on a face of the wall over the door, or face on, on the wall's edge
def add(side, profile):
    return f"""(() => {{ const s = {S}; const c = s.addCheckpoint('mock', {D + side * 20}, {pt.D12}, {{ door: null, lamp: '{'lamp-ceiling' if profile else 'lamp'}' }});
      const y = {pt.D12} - 92; c.rise = 92;
      if ({str(profile).lower()}) {{ c.lamp.setOrigin(0.5, 0.5).setAngle({-90 * side}).setPosition({D + side * 8}, y);
        c.glow.setPosition({D + side * 8}, y); const w = c.glow.width, h = c.glow.height; c.glow.setCrop({f"w / 2 - 2" if side > 0 else 0}, 0, w / 2 + 2, h); }}
      else {{ c.lamp.setPosition({D}, y); c.glow.setPosition({D}, y); }}
      return [c.lamp.x, c.lamp.y, c.glow.width]; }})()"""
WAYS = {"12AG": (1, True), "12AH": (-1, True), "12AI": (1, False)}
def start(b):
    b.open("?reset&play&at=terrace&did=bb1,bb5&regions=1,2,3,4,5,6,7&cards=all", start=None); wait(0.6)
    b.eval(f"{S}.reachCheckpoint('cp_garden')"); wait(0.6)
def flare(b):
    b.eval(f"{S}.lastMishap = null"); b.teleport(exact_x(194), pt.D12); wait(0.3)
    for _ in range(6):
        hold_until(b, "left", lambda st: b.eval(f"!!{S}.lastMishap || {S}.respawning") or st["x"] < exact_x(184), 9)
        if b.eval(f"!!{S}.lastMishap"): break
        b.teleport(exact_x(194), pt.D12); wait(1.3)
    hit = b.eval(f"{S}.lastMishap?.id ?? null"); at = m(b.state()["x"])
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 16); wait(0.4); st = b.state()
    return hit, at, "back at deck", [d for d in range(3, 13) if abs(floor_y(d) - st["y"]) < 6], m(st["x"])
b = pt.Browser(stepped=True)
try:
    start(b); print("today:", flare(b))
    shots = {}
    for name, (side, prof) in WAYS.items():
        start(b); print(name, b.eval(add(side, prof)))
        b.teleport(D + 74, pt.D12); wait(0.5); dark = walk.snap(b).convert("RGB")
        hold_until(b, "left", lambda st: st["x"] < D + 24, 5); wait(0.2)
        if side < 0:
            b.tap("e"); wait(0.3); hold_until(b, "left", lambda st: st["x"] < D - 18, 5)
        wait(1.2); lit = walk.snap(b).convert("RGB"); cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        print("  lit:", b.eval(f"{S}.save.lastCheckpoint"), "she at", m(b.state()["x"]), cam)
        shots[name] = (dark, lit, cam)
        if name == "12AG": print("  with it:", flare(b))
    w, h = 480, 270
    o = Image.new("RGB", (2 * w * 2 + 12, 3 * (h * 2 + 12)), "white"); d = ImageDraw.Draw(o)
    c = Image.new("RGB", (3 * 400 + 24, 440), "white"); e = ImageDraw.Draw(c)
    for i, (n, (dark, lit, cam)) in enumerate(shots.items()):
        for j, (im, t) in enumerate(((dark, "before she passes it"), (lit, "lit"))):
            o.paste(im.resize((w * 2, h * 2), 0), (j * (w * 2 + 12), i * (h * 2 + 12)))
            x, y = j * (w * 2 + 12) + 8, i * (h * 2 + 12) + 8; s = f"{n}  {t}"
            d.rectangle((x - 4, y - 2, x + d.textlength(s, F) + 4, y + 24), fill="white"); d.text((x, y), s, "black", F)
        cx, cy = round(D - cam[0]), round(pt.D12 - cam[1])
        c.paste(lit.crop((cx - 40, cy - 98, cx + 40, cy + 6)).resize((400, 520), 0).crop((0, 0, 400, 412)), (i * 412, 28)); e.text((i * 412 + 4, 3), n, "black", F)
    o.save(OUT / "lamp-mock.png"); c.save(OUT / "lamp-mock-close.png"); print(b.errors[:3])
finally: b.close()
