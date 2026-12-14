"""The new old lady's clips played at her spot in the running game (the game's files unchanged): 1 she reads, glares, has her mojito, gives her book,
sleeps; 2 off the lounger from her sleep; 3 off it from her book. ck-film-<n>.gif (2x) and ck-film.png (its moments)."""
import base64
import io
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
RAW = ROOT / "assets/source/people/oldlady2-raw"
sys.path.insert(0, str(RAW))
from poses import glass, book  # noqa: E402
from clean import emptied  # noqa: E402
import build_popups  # noqa: E402
HERE, X0, FLOOR = OUT.parent, 6648, 416
b = begin()
b64 = lambda im: (lambda o: (im.save(o, "PNG"), base64.b64encode(o.getvalue()).decode())[1])(io.BytesIO())


def texture(key, im, n=1):
    b.eval(f"""new Promise(done => {{ const s = {S}; s.textures.once('addtexture-{key}', () => {{ const t = s.textures.get('{key}');
        for (let k = 0; k < {n}; k++) t.add('f' + k, 0, k * {im.width // n}, 0, {im.width // n}, {im.height}); done(true); }}); s.textures.addBase64('{key}', 'data:image/png;base64,{b64(im)}'); }})""", settle=True)


N = {}
js = lambda t: b.eval(t)
keys = []


def pic(clip, k):
    w = N[clip][1]
    dx, dy = (0, 0) if w < 130 else (0, 4)           # (the big cells: the lounger's 96 px at x 18, 4 rows under the floor)
    b.eval(f"window.__lady.setTexture('L{clip}').setFrame('f{k}').setPosition({X0 + dx}, {FLOOR + dy}).setVisible(true).setFlipX(false)")


class Film:
    def __init__(self): self.f = []
    def shot(self, ms=100, tag=None):
        im = walk.snap(b).convert("RGB"); self.f.append((im, ms))
        if tag: keys.append((tag, im, round(X0 - js(f"{S}.cameras.main.worldView.x"))))
        b.advance(max(1, round(ms / 1000 * 60) - 1) / 60, draw=False)
    def play(self, clip, ms=100, frames=None, tags={}, at=None):
        for k in frames if frames is not None else range(N[clip][0]):
            pic(clip, k)
            if at: at(k)
            self.shot(ms, tags.get(k))
    def save(self, n):
        big = [i.resize((960, 540), 0) for i, _ in self.f]
        big[0].save(HERE / f"ck-film-{n}.gif", save_all=True, append_images=big[1:], duration=[ms for _, ms in self.f], loop=0)
        print(n, len(big), round(sum(ms for _, ms in self.f) / 1000, 1), "s", flush=True)


try:
    w = region8(b)
    for p in sorted((RAW / "clean").glob("*.png")):
        if p.stem.endswith("-sheet"): continue
        im = Image.open(p); n = len(list((RAW / "clean" / p.stem).glob("*.png"))); N[p.stem] = (n, im.width // n); texture("L" + p.stem, im, n)
    texture("mojito", glass()); texture("mojito-empty", emptied(glass())); texture("bookc", book()); texture("booklie", book().rotate(90, expand=True).resize((13, 5), 0))
    texture("tang", Image.fromarray(build_popups.tangerine()))
    at(w, 12, 132.2, "left", "cocktail")
    b.eval(f"""(() => {{ const s = {S}, w = {W}; w.story.oldLady.update = () => {{}}; const L = w.people.byId.npc_oldlady; L.bubble.range = 0; L.sprite.setAlpha(0);
      const z = w.things.find(t => t.id === 'blk_oldlady').zone; z.body.enable = false; w.solids = w.solids.filter(t => t.id !== 'blk_oldlady'); w.refresh = () => {{}};
      const it = w.things.find(t => t.id === 'prop_sunbed').items; [0, 4].forEach(i => it[i].setAlpha(0)); it[1].x -= 14; it[3].x += 16;
      const par = w.things.find(t => t.id === 'prop_lady_parasol').items; par.forEach(i => {{ i.x += 16; }});
      const bed = s.add.image({X0}, {FLOOR}, 'shipart', 'sunlounger-long-w20').setOrigin(0.5, 1).setDepth(it[0].depth); w.add([bed]);
      const d = L.sprite.depth;
      window.__lady = s.add.image({X0}, {FLOOR}, 'Lread', 'f0').setOrigin(0.5, 1).setDepth(d);
      window.__lie = s.add.image({X0 + 7}, {FLOOR - 14}, 'booklie').setOrigin(0.5, 1).setDepth(d - 0.001).setVisible(false);
      window.__t1 = s.add.image({X0 - 6}, {FLOOR - 14}, 'tang').setOrigin(0.5, 1).setDepth(d - 0.001).setVisible(false);
      window.__t2 = s.add.image({X0 + 22}, {FLOOR - 14}, 'tang').setOrigin(0.5, 1).setDepth(d - 0.001).setVisible(false);
      window.__fly = s.add.image(0, 0, 'bookc').setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.1).setVisible(false);
      w.add([window.__lady, window.__lie, window.__t1, window.__t2, window.__fly]); w.carryBox.items[1].setTexture('mojito'); }})()""")
    cup = lambda on, tex=None: b.eval(f"(i => {{ {f'i.setTexture({tex!r});' if tex else ''} i.setAlpha(1); i.visible = true; window.__cup = {str(on).lower()}; }})({W}.carryBox.items[1])")
    # (The carry box sets its things' alpha each frame: hidden by a texture with nothing in it.)
    texture("none", Image.new("RGBA", (8, 12), (0, 0, 0, 0)))
    f = Film()
    b.key("left", True)
    for k in range(0, 12):
        pic("read", k)
        if b.state()["x"] <= 6704: b.key("left", False)
        f.shot(100, "She reads, turning a page" if k == 3 else None)
    b.key("left", False)
    f.play("look", 90, tags={6: "Bumbusik comes close: the glare"})
    for _ in range(6): f.shot(130)
    b.key("left", True)
    for k in (5, 4, 3, 2, 1, 0):
        pic("look", k)
        if b.state()["x"] <= 6680: b.key("left", False)
        f.shot(80)
    b.key("left", False)
    b.eval(f"{S}.player.x = 6678; {S}.player.body.reset(6678, {FLOOR})")
    f.play("take", 110, tags={5: "E: the book into her lap", 10: "She takes the mojito"}, at=lambda k: cup(False, "none") if k == 8 else None)
    f.play("sip", 110, tags={8: "A long sip, and another"})
    for _ in range(3): f.shot(110)
    f.play("sip2", 110)
    for _ in range(3): f.shot(110)
    f.play("back", 110, tags={3: "The empty glass back on the tray"})
    cup(True, "mojito-empty")
    # (A step back with the tray, clear of the book.)
    pic("give", 0)
    for k in range(5):
        b.eval(f"{S}.player.x = {6678 + 5 * (k + 1)}; {S}.player.body.reset({6678 + 5 * (k + 1)}, {FLOOR})"); f.shot(80)
    f.play("give", 110, tags={8: "Her book, for Bumbusik"})
    for _ in range(5): f.shot(110)
    b.eval(f"{W}.carryBox.drop()")
    pic("nod", 0)
    for k in range(5):
        u = k / 4
        b.eval(f"window.__fly.setVisible(true).setPosition({round(X0 + 16 + u * 34)}, {round(FLOOR - 33 - u * 4)})"); f.shot(90)
    b.eval("window.__fly.setVisible(false)")
    f.play("nod", 120, frames=range(1, 17), tags={8: "She yawns"})
    for _ in range(3): f.play("doze", 190, tags={4: "and sleeps"} if _ == 0 else {})
    f.save("1-mojito")

    def off(clip, name, loop, start, book_left):
        b.eval(f"{S}.player.setAlpha(0); window.__lie.setVisible(false); [window.__t1, window.__t2].forEach(i => i.setVisible(false))")
        f = Film()
        f.play(loop, 150, frames=range(0, 8))
        n = N[clip][0]
        def world(k):
            if k >= 3: b.eval("[window.__t1, window.__t2].forEach(i => i.setVisible(true))")
            if book_left and k >= 4: b.eval("window.__lie.setVisible(true)")
        f.play(clip, 80, frames=range(1, n), tags={2: f"The horn's scene: up from her {start}", n - 3: "onto her bare feet"}, at=world)
        x = X0 + 3.0
        for i in range(34):
            x -= 6
            b.eval(f"window.__lady.setTexture('Lhurry').setFrame('f{i % 8}').setPosition({round(x)}, {FLOOR + 17})")
            f.shot(55, "and away; what she leaves" if i == 16 else None)
        b.eval("window.__lady.setVisible(false)")
        for _ in range(12): f.shot(120)
        f.save(name)
    b.eval(f"{S}.cameras.main.stopFollow()")
    off("updoze", "2-off-from-sleep", "doze", "sleep", False)
    off("upread", "3-off-from-reading", "read", "book", True)
    print(b.eval("window.__errors || []"))
finally:
    b.close()
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
W_, H_, K, C = 190, 96, 3, 3
s = Image.new("RGB", (C * (W_ * K + 6) - 6, -(-len(keys) // C) * (H_ * K + 28)), (20, 20, 28)); d = ImageDraw.Draw(s)
cx = None
for i, (t, im, lx) in enumerate(keys):
    x, y = i % C * (W_ * K + 6), i // C * (H_ * K + 28)
    d.text((x + 4, y + 3), t, font=F, fill=(255, 235, 140)); im.save(OUT / f"film-{i:02d}.png")
    s.paste(im.crop((x0 := lx - (110 if 'away' in t else 78), 78, x0 + W_, 78 + H_)).resize((W_ * K, H_ * K), 0), (x, y + 24))
s.save(HERE / "ck-film.png"); print(s.size, len(keys))
