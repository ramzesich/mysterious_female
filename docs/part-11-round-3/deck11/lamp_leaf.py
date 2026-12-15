"""What stands by the spa's door with its leaf swung open, in px and metres."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11)
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=gym&cards=all", start=None); b.wait(0.5)
    b.teleport(pt.exact_x(74.9), Y); b.wait(0.5)
    b.eval(f"{S}.save.lastCheckpoint")
    b.teleport(pt.exact_x(74) + 16, Y); b.tap("e"); b.wait(0.5); print("open:", b.eval(f"JSON.stringify({S}.bulkheads.filter(d => Math.abs(d.x - {pt.exact_x(74)}) < 60).map(d => [d.id, d.open]))"))
    r = b.eval(f"""JSON.stringify({S}.worldLayer.list.filter(o => o.getBounds && o.visible && o.frame).map(o => {{ const q = o.getBounds(); return [o.texture.key, o.frame.name, q.left, q.right, q.top, q.bottom, o.depth]; }})
        .filter(q => q[3] > {pt.exact_x(69)} && q[2] < {pt.exact_x(74.6)} && q[5] > {Y - 90} && q[4] < {Y} && q[3] - q[2] < 120))""")
    for q in json.loads(r): print(q[0], q[1], round(q[2], 1), round(q[3], 1), f"{q[2]/48-10:.2f}-{q[3]/48-10:.2f} m", round(Y - q[4]), round(Y - q[5]), q[6])
    from PIL import Image
    snap = lambda: walk.snap(b).convert("RGB").resize((960, 540), 0).crop((0, 60, 960, 370))
    b.tap("left", 0.4); b.wait(0.02); pics = [snap()]
    print(pt.walk_to(b, 11, 71.6, limit=10), b.eval(f"{S}.save.lastCheckpoint")); b.wait(1.5); pics.append(snap())
    o = Image.new("RGB", (960, 626)); [o.paste(q, (0, 316 * k)) for k, q in enumerate(pics)]; o.save(Path(__file__).resolve().parent / "lamp-moved.png")
finally:
    b.close()
