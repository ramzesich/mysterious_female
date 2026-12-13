"""His steps as he pulls, in the running game: a second of a push, his feet on the carpet (r31-steps.png, every other step of his; r31-steps.gif),
and where his planted shoe is on the floor, in the world's px: it must stay."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt, walk  # noqa: E402
OUT = Path(__file__).resolve().parent; S = "window.__ship"; W = f"{S}.world"; Q = f"{W}.story.round"; C = f"{W}.pushables.find(t => t.id === 'cart_steward')"
D = ROOT / "assets/source/people/steward/tugwalk"; feet = []
for k in range(8):
    im = Image.open(D / f"{k}.png").convert("RGBA"); cols = [x for x in range(80) if im.getpixel((x, 79))[3]]; run = []
    for x in cols:
        if run and x - run[-1][1] <= 1: run[-1][1] = x
        else: run.append([x, x])
    feet.append(max(run, key=lambda r: r[1] - r[0]))
b = pt.Browser(stepped=True, closeups=False)
try:
    b.open("?play&at=steward&did=bb1,lunch,bb2,bb3,pills,stage_clear,hint_throw,hint_crawl", start=None); b.wait(0.8)
    b.eval(f"{S}.player.body.reset({C}.x + 31, 848)"); b.wait(0.4); b.tap("e"); b.wait(0.3); b.key("left", True); b.wait(0.35)
    ims, last, rows = [], None, []
    f0 = b.eval(f"{Q}.st.meta.anims.tugwalk[0]"); x0 = int(b.eval(f"{C}.x")) - 110
    for i in range(80):
        b.advance(1 / 60, draw=False)
        k, x, vx = b.eval(f"[+{Q}.st.sprite.frame.name - {f0}, {Q}.st.x, {S}.cameras.main.worldView.x]")
        if k != last and 0 <= k < 8: rows.append((k, round(x - 40 + feet[k][0], 1))); last = k
        if i % 4 == 0:
            f = walk.snap(b); vx, vy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); ox = x0 - int(vx)
            c = Image.new("RGB", (190, 80)); c.paste(f, (-ox, -(int(848 - vy) - 72))); ims.append(c)
    print("his frames and his planted shoe's heel on the floor:", rows)
    big = [i.resize((760, 320), Image.NEAREST) for i in ims]
    big[0].save(OUT / "r31-steps.gif", save_all=True, append_images=big[1:], duration=85, loop=0)
    s = Image.new("RGB", (4 * 192, 3 * 82), (20, 20, 28))
    for i, c in enumerate(ims[:12]): s.paste(c, (i % 4 * 192, i // 4 * 82))
    s.resize((s.width * 2, s.height * 2), Image.NEAREST).save(OUT / "r31-steps.png")
finally: b.close()
