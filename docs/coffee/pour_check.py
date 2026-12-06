"""The coffee station played with real keys (2026-12-06): from `?play&at=diner&regions=8`, E at either end of the station
(she steps to the nearer urn), E held to the grey, to the orange, and past it; the canvas exactly at each moment, enlarged,
into a sheet; then a cup not full taken to the engineer (`?carry=coffee-short`). Prints what she carries after each."""
import base64
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402

S, W = "window.__ship", "window.__ship.world"


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


def crop(b, im, cx_world, floor):
    cam = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    cx, cy = (cx_world - cam[0]) * 2, (floor - cam[1]) * 2
    return im.crop((int(cx - 110), int(cy - 190), int(cx + 110), int(cy + 8)))


carry = lambda b: b.eval(f"{W}.carry ? {W}.carry.kind : null")
shots = []
b = pt.Browser(stepped=True)
for label, end, hold in (("let go in the grey", "right", 1.2), ("let go in the orange", "left", 2.25), ("held past the orange", "right", 3.2)):
    b.open("?play&at=diner&regions=8")
    pt.wait(0.4)
    mid, floor = b.eval(f"(t => [t.x, t.y])({W}.things.find(t => t.id === 'src_coffee'))")
    # (Stood at one end of the station, overlapping it: E.)
    target = mid + (24 if end == "right" else -24)
    pt.hold_until(b, "left", lambda s: s["x"] <= target + 4, 8)
    if b.state()["x"] < target - 4:
        pt.hold_until(b, "right", lambda s: s["x"] >= target - 4, 3)
    x0 = b.state()["x"]
    b.key("e", True)
    pt.wait_js(b, f"{W}.story.pour && {W}.story.pour.ready", 3)
    st = b.state()
    print(label, ": E at", round(x0 - mid), "px from the middle; she stands", round(st["x"] - b.eval(f"{W}.story.pour.tap")), "px from the tap", b.eval(f"{W}.story.pour.tap") - mid)
    shots.append((f"{label}: crouched, E held", crop(b, snap(b), mid, floor)))
    t0 = pt.now()
    while pt.now() - t0 < hold and b.eval(f"!!({W}.story.pour && {W}.story.pour.ready)"):
        pt.wait(0.05)
    k = b.eval(f"{W}.story.pour ? {W}.story.pour.k : null")
    shots.append((f"{label}: k {k if k is None else round(k, 2)}", crop(b, snap(b), mid, floor)))
    b.key("e", False)
    pt.wait(0.8)
    shots.append((f"{label}: after, carrying {carry(b)}, mode {b.state()['mode']}", crop(b, snap(b), mid, floor)))
    print("  k", k, "-> carrying", carry(b), "mode", b.state()["mode"], "alert", pt.alert(b), "mishap", b.eval(f"{S}.lastMishap && {S}.lastMishap.id"))
    if end == "right" and hold > 3:
        pt.wait(3.5)
        print("  after the scare:", b.state(), carry(b))

# The engineer and a cup not full.
b.open("?play&at=funnel&carry=coffee-short")
pt.wait(0.5)
e = pt.person(b, "npc_engineer")
b.teleport(e["x"] + 40, e["y"] if "y" in e else pt.floor_y(12))
pt.wait(0.3)
print("engineer: carrying", carry(b), "flag engineer?", "engineer" in pt.flags(b))
b.tap("e")
pt.wait(0.6)
print("  after E: carrying", carry(b), "flag engineer?", "engineer" in pt.flags(b))
k = 2
sheet = Image.new("RGB", (3 * (220 * k + 10), 3 * (198 * k + 24)), "white")
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(shots):
    x, y = (i % 3) * (220 * k + 10), (i // 3) * (198 * k + 24)
    sheet.paste(im.resize((220 * k, 198 * k), Image.NEAREST), (x, y))
    d.text((x + 4, y + 198 * k + 6), label, fill="black")
sheet.save(HERE / "pour-check.png")
print("errors:", b.errors)
