"""Lamp L4 (the terrace's door, 213.8 m): the place as it is, and where a flare's hit sends her today, off the climb.
lamp-now.png"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, floor_y, hold_until, wait, wait_js
from PIL import Image
S = "window.__ship"; m = lambda x: round(x / 48 - 10, 2)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=garden&did=bb1,bb5&regions=1,2,3,4,5,6,7&cards=all", start=None); wait(0.6)
    print("start", b.state(), b.eval(f"{S}.save.lastCheckpoint"))
    b.teleport(exact_x(217), pt.D12); wait(0.6); A = walk.snap(b).convert("RGB")
    b.teleport(exact_x(212.6), pt.D12); wait(0.6); B = walk.snap(b).convert("RGB")
    print("door", b.eval(f"(() => {{ const d = {S}.bulkheads.find(b => b.id === 'deck-door-12-214'); return {{ x: d.x, w: d.w, lock: d.lock, swing: d.swing, shut: [d.shut.x, d.shut.y, d.shut.width, d.shut.height], open: [d.openDoor.x, d.openDoor.width] }} }})()"))
    print("lamps on 12:", b.eval(f"{S}.checkpoints.filter(c => Math.abs(c.y - {pt.D12}) < 6).map(c => [c.id, c.x / 48 - 10])"))
    o = Image.new("RGB", (max(A.width, B.width), A.height + B.height + 8)); o.paste(A, (0, 0)); o.paste(B, (0, A.height + 8))
    o.resize((o.width * 2, o.height * 2), 0).save(Path(__file__).with_name("lamp-now.png")); print(A.size)
    # off the terrace forward, through the door, into the flares
    b.teleport(exact_x(217), pt.D12); b.eval(f"{S}.lastMishap = null"); wait(0.3)
    hold_until(b, "left", lambda st: st["x"] < exact_x(213.83) + 22, 6); pt.use_door(b, 12, 213.83, -1)
    for _ in range(8):
        hold_until(b, "left", lambda st: b.eval(f"!!{S}.lastMishap || {S}.respawning") or st["x"] < exact_x(183), 12)
        print(m(b.state()["x"]), b.eval(f"{S}.lastMishap?.id ?? null"))
        if b.eval(f"!!{S}.lastMishap"): break
        b.teleport(exact_x(193), pt.D12); wait(2.2)
    wait_js(b, f"!{S}.respawning && {S}.mode === 'play'", 14); wait(0.5); st = b.state()
    print("back at deck", [d for d in range(3, 13) if abs(floor_y(d) - st["y"]) < 6], m(st["x"])); print(b.errors[:3])
finally: b.close()
