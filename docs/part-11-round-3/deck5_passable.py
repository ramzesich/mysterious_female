"""Ways of telling the people in her way from those who are not (the user, 2026-11-29: "No distinction between the
NPC's that are passable and the NPC's that are not"): mock-ups drawn in the running game at one spot of deck 5, where
both kinds stand. Run from the repo's root:   python docs/part-11-round-3/deck5_passable.py
Into docs/part-11-round-3/deck5-passable.png. Nothing of it is in the game."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, exact_x  # noqa: E402

HERE = Path(__file__).resolve().parent
S, W = "window.__ship", "window.__ship.world"
LINE = f"{W}.movers.find(m => m.def && m.def.id === 'haz_line_5')"
# In her way here: the second and the fourth of the browsers, walking. Not: the first and third at their posters (their
# backs to us), the boy with his remote.
SET = f"""(() => {{ const q = {LINE}, t = {S}.time.now;
    q.people.forEach((p, i) => {{ p.lookUntil = i % 2 ? 0 : t + 600000; p.waitUntil = i % 2 ? t + 600000 : 0; p.x = i % 2 ? p.stop + 30 : p.stop; p.dir = -1; }}); }})()"""
CLEAR = "(window.__marks || []).forEach(o => o.destroy()); window.__marks = [];"
IN_WAY = f"{LINE}.people.filter(p => p.blocking)"
PASSABLE = f"[...{LINE}.people.filter(p => !p.blocking), {W}.people.byId.amb_rc_boy]"
SHADOW = f"""{IN_WAY}.forEach(p => {{ const g = {S}.add.graphics().setDepth(p.sprite.depth - 0.001);
    g.fillStyle(0x2e222f, 0.38).fillEllipse(p.x, p.sprite.y + DY, 22, 5); {W}.add([g]); window.__marks.push(g); }});"""
LOWER = f"{IN_WAY}.forEach(p => {{ p.sprite.y += 3; }});"
RAISE = f"{IN_WAY}.forEach(p => {{ p.sprite.y -= 3; }});"
WASH = f"""{PASSABLE}.forEach(p => {{ const c = {S}.add.image(p.sprite.x, p.sprite.y, 'people', p.sprite.frame.name).setOrigin(0.5, 1).setFlipX(p.sprite.flipX)
    .setDepth(p.sprite.depth + 0.001).setTint(0xdfe5e6).setTintMode(Phaser.TintModes.FILL).setAlpha(0.3); {W}.add([c]); window.__marks.push(c); }});"""
VARIANTS = [
    ("as it is now", ""),
    ("a shadow under whoever is in her way", SHADOW.replace("DY", "0")),
    ("in her way: a shadow, and standing 3 px nearer us", LOWER + SHADOW.replace("DY", "0")),
    ("not in her way: washed like the props (30%)", WASH),
]
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=atrium-floor", start=None)
    b.wait(1.0)
    b.eval(f"{S}.scareContact = () => null")
    b.teleport(exact_x(119.6), D5)
    b.wait(0.8)
    shots = []
    for i, (label, js) in enumerate(VARIANTS):
        b.eval(SET)
        b.wait(0.1)
        b.eval(SET)                 # (held as set while the picture is taken)
        b.eval(CLEAR + js)
        img = walk.snap(b)
        cam = walk.js(b, f"{S}.cameras.main.worldView.y")
        y0 = int(round(D5 - cam)) - 110
        shots.append((label, img.crop((0, y0, 480, y0 + 130))))
        if "sprite.y += 3" in js:
            b.eval(RAISE)
    out = Image.new("RGB", (480 * 2 + 4, 2 * 146), (20, 20, 28))
    d = ImageDraw.Draw(out)
    for i, (label, im) in enumerate(shots):
        x, y = (i % 2) * 484, (i // 2) * 146
        out.paste(im, (x, y + 14))
        d.text((x + 3, y + 1), f"{'ABCD'[i]}. {label}", fill=(255, 255, 0))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(HERE / "deck5-passable.png")
    print(HERE / "deck5-passable.png", out.size, b.errors[-2:])
finally:
    b.close()
