"""The wedding party's walk as it is, frame by frame: every 0.1 s the full view (TMP/wed-<side>/NNN.png) and everyone's numbers (TMP/wed-<side>.json); then the chapel."""
import sys, os, json, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; T = Path(os.environ["TMP"])
IDS = ["amb_wed_d", "amb_wed_c", "amb_wed_b", "amb_wed_a", "amb_wed_groom", "amb_wed_bride", "npc_planner"]
DUMP = f"""JSON.stringify((() => {{ const s = {S}, w = s.world, v = s.cameras.main.worldView, P = w.people.byId;
 const o = {{ t: s.time.now, mode: s.mode, cam: [Math.round(v.x * 10) / 10, Math.round(v.y * 10) / 10], her: [s.player.x, s.player.y, s.player.frame.name, s.player.depth, s.player.flipX], p: {{}}, pics: [] }};
 for (const id of {json.dumps(IDS)}) {{ const p = P[id]; o.p[id] = [Math.round(p.x * 10) / 10, p.sprite.y, p.sprite.frame.name, p.dir, p.sprite.depth, Math.round(p.sprite.alpha * 100) / 100, p.sprite.visible, p.state]; }}
 for (const i of s.worldLayer.list) {{ const k = i.frame?.name; if (k === 'wedding-cake' || i.texture?.key === 'tray-cake') o.pics.push([k === 'wedding-cake' ? 'cake' : 'tray', Math.round(i.x * 10) / 10, Math.round(i.y * 10) / 10, i.depth, i.flipX, Math.round(i.alpha * 100) / 100, i.visible]); }}
 o.doors = s.bulkheads.filter(b => /12-(82|74)$/.test(b.id)).map(b => [b.id, b.open, Math.round((b.items?.[0]?.x ?? 0))]); o.ropes = s.progress.blockDrawings.filter(d => d.id === 'wedding').flatMap(d => d.items).map(i => [Math.round(i.x), Math.round((i.alpha ?? 1) * 100) / 100, i.visible, i.depth]);
 return o; }})())"""
b = pt.Browser(stepped=True)
def rec(side, d):
    out = T / f"wed-{side}"; shutil.rmtree(out, ignore_errors=True); out.mkdir(); rows = []
    b.open("?reset&play&at=champs&did=bb1,bb5,engineer,horn,lady,cake_asked&regions=1,2,3,4,5,6,7,8", start=None); pt.wait(1)
    pl = b.eval(f"{W}.people.byId.npc_planner.x"); b.teleport(pl + d * 60, 416); pt.wait(0.3); b.eval(f"{W}.carryBox.take('cake'); 1")
    b.hold("left" if d > 0 else "right", 0.16); pt.wait(1.0); n = 0
    def one():
        nonlocal n; walk.snap(b).convert("RGB").save(out / f"{n:03d}.png"); rows.append(json.loads(b.eval(DUMP))); n += 1
    for _ in range(3): one(); pt.wait(0.1)
    b.tap("e", 0.05); end = pt.now() + 22
    while pt.now() < end:
        one(); pt.wait(0.1 - 1 / 60)
        if n > 30 and rows[-1]["mode"] == "play": break
    for _ in range(6): one(); pt.wait(0.1)
    (T / f"wed-{side}.json").write_text(json.dumps(rows)); print(side, n, "frames", round((rows[-7]["t"] - rows[3]["t"]) / 1000, 2), "s", b.errors[:2], b.eval(f"{S}.save.flags.slice(-3)"))
try:
    rec("aft", 1)
    # on to the chapel behind them, with real keys
    out = T / "wed-chapel"; shutil.rmtree(out, ignore_errors=True); out.mkdir(); n = 0
    r = walk.snap(b); b.key("left", True); x0 = 0; end = pt.now() + 14; cx = b.eval(f"{W}.data.bow.wedding.chapelX")
    while pt.now() < end and b.state()["x"] > cx + 3:
        pt.wait(0.1); s = b.state(); n += 1
        if n % 4 == 0: walk.snap(b).convert("RGB").save(out / f"a{n:03d}.png")
        if abs(s["x"] - x0) < 1: b.tap("e")
        x0 = s["x"]
    b.key("left", False); pt.wait(0.3); walk.snap(b).convert("RGB").save(out / "b000.png"); b.tap("e")
    for k in range(60): pt.wait(0.15); walk.snap(b).convert("RGB").save(out / f"c{k:03d}.png")
    print("chapel", b.state(), b.eval(f"{S}.route"))
    rec("fwd", -1)
finally: b.close()
