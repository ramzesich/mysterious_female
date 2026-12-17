"""The ceremony in the running game: she walks in by the door with real keys; caught (a jump as the bouquet comes over her) and missed. Frames to TMP/cer-<run>/."""
import sys, os, json, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt, walk
S = "window.__ship"; W = f"{S}.world"; Q = f"{W}.story.cer"; T = Path(os.environ["TMP"])
LINK = "?reset&play&at=technical&did=bb1,bb5,engineer,horn,lady,cake_asked,wedding&regions=1,2,3,4,5,6,7,8"
b = pt.Browser(stepped=True, closeups=True)
def run(name, catch):
    out = T / f"cer-{name}"; shutil.rmtree(out, ignore_errors=True); out.mkdir(); n = 0; rows = []
    b.open(LINK, start=None); pt.wait(1.0); cx = b.eval(f"{W}.data.bow.wedding.chapelX"); b.teleport(cx + 4, 416); pt.wait(0.4); b.tap("e"); pt.wait(0.3)
    free = None; jumped = 0; end = pt.now() + 15; got = None; x0 = None
    while pt.now() < end:
        st = b.eval(f"(q => [q.T, q.caught, {S}.mode, {S}.player.x - q.x0, q.y - {S}.player.y, q.T !== null && q.T > 3.9 ? {W}.story.cerBall(q.T - 3.9) : null, {S}.viewing, {W}.progress.has('bouquet'), {W}.progress.has('thrown')])({Q})")
        rows.append(st); walk.snap(b).convert("RGB").save(out / f"{n:03d}.png"); n += 1
        if st[2] == "play" and free is None and st[0] and st[0] > 1: free = st[0]
        if free and catch and not st[7]:
            # (Run to where it will come down, jump as it does.)
            if st[3] < catch - 4: b.key("right", True)
            else: b.key("right", False)
            if st[5] and abs(st[5][0] - st[3]) < 14 and st[5][1] < 105 and st[4] < 1 and pt.now() - jumped > 0.8: b.key("space", True); jumped = pt.now()
            elif jumped and pt.now() - jumped > 0.25: b.key("space", False)
        if st[7]: b.key('space', False); b.key('right', False)
        if st[6] and got is None: got = n; pt.wait(0.6); walk.snap(b).convert("RGB").save(out / "closeup.png"); b.tap("esc" if False else "space", 0.05)
        if st[8] and st[0] is None: break
        pt.wait(0.084)
    for k in ("right", "space"): b.key(k, False)
    for _ in range(4): pt.wait(0.25); walk.snap(b).convert("RGB").save(out / f"{n:03d}.png"); n += 1
    print(name, n, "frames; free at", free, "caught", rows[-1][7], "T", [r[0] for r in rows if r[1]][:1], "mode", b.state()["mode"], b.errors[:3], "seen", b.eval(f"{S}.save.seen")); (T / f"cer-{name}.json").write_text(json.dumps(rows))
try: run("caught", 134); run("missed", None); run("first", 160)
finally: b.close()
