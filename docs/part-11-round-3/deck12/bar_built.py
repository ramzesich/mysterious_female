"""The built bar: the same six moments as bar-strip.png from the running game, a recording of it with her walking through (bar-play.gif), and from deck 11 and outside.
Run from tools/: python ../docs/part-11-round-3/deck12/bar_built.py"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; S = "window.__ship"; Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_fan_12')"
b = pt.Browser(stepped=True); L = []
clip = lambda i: f"(p => Object.entries(p.meta.anims).filter(([k, a]) => a.includes(+p.sprite.frame.name)).map(([k, a]) => k + a.indexOf(+p.sprite.frame.name)).join('/'))({S}.world.people.byId.{i})"
try:
    b.open("?play&at=fan12&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&tangerines=infinite", start=None); b.wait(1); b.teleport(pt.exact_x(91.6), pt.D12); b.wait(1.2)
    seen = {i: [] for i in ("amb_champs_c", "amb_champs_d", "amb_barman_champs")}; b.eval(f"{Q}.t = 0; {Q}.mugT = 0; 1")
    for k in range(130):
        for i in seen: seen[i].append(b.eval(clip(i)))
        if k in (4, 17, 26, 45, 50, 58): L.append((b.eval(f"{Q}.t"), walk.snap(b).convert("RGB"))); b.wait(0.0567)
        else: b.wait(0.0733)
    for i, s in seen.items(): print(i, " ".join(x for x, y in zip(s, [None] + s) if x != y))
    wash = b.eval(f"['amb_champs_c', 'amb_champs_d', 'amb_barman_champs'].map(i => (p => [p.sprite.x, p.sprite.y, p.washed ? p.washK : 0])({S}.world.people.byId[i]))"); print(wash)
    G = []; b.teleport(pt.exact_x(97.9), pt.D12); b.wait(1.2); b.eval(f"{Q}.t = 0.2; 1"); b.key("left", True)
    for k in range(44): G.append(walk.snap(b).convert("RGB")); b.wait(0.0567)
    b.key("left", False); print("walked to", b.state()["x"] / 48 - 10, b.eval(f"{S}.lastMishap?.id ?? null"), b.errors[:2])
finally: b.close()
o = Image.new("RGB", (2 * 970, 3 * 330)); d = ImageDraw.Draw(o)
for i, (t, m) in enumerate(L): o.paste(m.crop((0, 45, 480, 190)).resize((960, 290), 0), (i % 2 * 970, i // 2 * 330 + 35)); d.text((i % 2 * 970 + 8, i // 2 * 330 + 4), f"{t:.2f} s into the match", fill=(255, 230, 120), font=ImageFont.load_default(24))
o.save(HERE / "bar-built.png")
g = [f.crop((0, 45, 480, 190)).resize((960, 290), 0) for f in G]; g[0].save(HERE / "bar-play.gif", save_all=True, append_images=g[1:], duration=70, loop=0)
