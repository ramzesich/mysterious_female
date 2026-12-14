"""The Garden Cafe's buffet with its stalls and Washie's place, laid into the running game (nothing of the game changed): the whole room as a strip
and the game's own views, with the real buffet's tiled wall (11AN, the user's choice; caf-room.png and caf-views-*.png show it beside the windows
kept, 11AM). caf-room-2.png, caf-aft.png, caf-duet.png.    python docs/part-11-round-3/deck11/caf_mock.py"""
import base64
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
CUT = ROOT / "assets/source/ship/cafe-stalls/cut"
S = "window.__ship"
F = floor_y(11)
WALL = (238, 240, 238)
FONT = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
PITCH, FIRST = 90, 8653                                  # the stalls' middles, px: the forward one first
STALLS = [("juices", "JUICES"), ("desserts", "DESSERTS"), ("bakery", "BAKERY"), ("pasta", "PASTA"), ("salad", "SALAD BAR")]
SCREENS = (8563, 9165)                                   # the two screens' middles
TRAYS = 9092
TABLES = (int(X(162.0)), int(X(164.6)), int(X(167.0)) - 12, int(X(187.2)), int(X(189.8)))
TILES = (8586, 9208)


def washed(im, k=0.2):
    im = im.convert("RGBA")
    flat = Image.new("RGB", im.size, WALL)
    out = Image.blend(im.convert("RGB"), flat, k).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def tile_wall():
    """The serving wall: the soffit's lit strip, then the glazed tiles by their own repeat (24 px, 10 px)."""
    t = Image.open(CUT / "tiles.png").convert("RGB")
    w, h = TILES[1] - TILES[0], 128
    out = Image.new("RGB", (w, h))
    body = t.crop((2, 18, 2 + 84, 18 + 50))
    for y in range(8, h, 50):
        for x in range(0, w, 84):
            out.paste(body, (x, y))
    top = t.crop((0, 0, 72, 8))
    for x in range(0, w, 72):
        out.paste(top, (x, 0))
    d = ImageDraw.Draw(out)                              # (the windows' own pale frame at each end)
    for x in (0, w - 5):
        d.rectangle([x, 0, x + 4, h], fill=(228, 232, 236))
        d.line([x + (4 if x == 0 else 0), 0, x + (4 if x == 0 else 0), h], fill=(155, 171, 178))
    return out


def put(b, key, im, x, y, depth, origin=(0.5, 1)):
    o = io.BytesIO()
    im.save(o, "PNG")
    b.eval(f"new Promise(d => {{ const s = {S}; if (s.textures.exists('{key}')) return d(); s.textures.once('addtexture-{key}', d); "
           f"s.textures.addBase64('{key}', 'data:image/png;base64,{base64.b64encode(o.getvalue()).decode()}'); }})", settle=True)
    b.eval(f"(() => {{ const s = {S}, i = s.add.image({x}, {y}, '{key}').setOrigin({origin[0]}, {origin[1]}).setDepth({depth}); s.worldLayer.add(i); (window.__mock ??= {{}})['{key}'] = i; }})()")


def lay(b):
    # What goes: the three counters and the third table's place by a few px.
    print(b.eval(f"""(() => {{ const s = {S}, got = [];
        for (const o of s.worldLayer.list) {{
            const n = o.frame?.name ?? '';
            if (typeof n !== 'string' || Math.abs(o.y - {F}) > 70) continue;
            if (/^(buffet-|juice-station)/.test(n) && o.x > 8500 && o.x < 8840) {{ o.setVisible(false); got.push([n, o.x, o.depth]); }}
            if (o.x > 8200 && o.x < 8560 && /^(cafe-wood|cafe-blue)/.test(n)) {{ o.setVisible(false); got.push([n, o.x, o.depth]); }}
            if (o.x > 8200 && o.x < 8560 && /^(fish|coffee-cup)/.test(n)) {{ o.setDepth(3.16); if (/^fish/.test(n)) o.x -= 12; got.push([n, o.x, o.depth]); }}
        }}
        // The aft end's two round tables; what stands on them up onto the new tops.
        for (const o of s.worldLayer.list) {{
            const n = String(o.frame?.name ?? ''), k = o.texture?.key ?? '';
            if (o.x < {X(186.2)} || o.x > {X(190.8)} || !o.visible || o.y < {F} - 60 || o.y > {F} + 2) continue;
            if (/^patio-/.test(n)) {{ o.setVisible(false); got.push(['gone', n, o.x]); }}
            else if (/juice|bowl|fruit|tanger/.test(n + k)) {{ o.y -= 3; if (k === 'tangerine' && o.x < {X(187.2)}) o.y -= 1;      // (the left one a px up, the user)
                 o.setDepth(Math.max(o.depth, 3.16)); got.push(['up', n, k, o.x, o.y, o.depth]); }}
            else got.push(['?', n, k, o.x, o.y, o.depth]);
        }}
        return JSON.stringify(got); }})()"""))
    chair, table = washed(Image.open(CUT / "chair.png")), washed(Image.open(CUT / "table.png"))
    for i, x in enumerate(TABLES):
        if i != 2:
            put(b, f"m-chair{i}a", chair, x - 26, F, 3.1)
        put(b, f"m-chair{i}b", chair.transpose(Image.FLIP_LEFT_RIGHT), x + 26, F, 3.1)
        put(b, f"m-table{i}", table, x, F, 3.14)
    for i, (name, words) in enumerate(STALLS):
        im = Image.open(CUT / f"{name}.png")
        put(b, f"m-{name}", washed(im), FIRST + i * PITCH, F, 3.15)
    put(b, "m-trays", washed(Image.open(CUT / "trays.png")), TRAYS, F, 3.15)
    for i, x in enumerate(SCREENS):
        put(b, f"m-screen{i}", washed(Image.open(CUT / "screen.png")), x, F, 8.95)
    put(b, "m-tiles", washed(tile_wall(), 0.12), TILES[0], F, 3.08, (0, 1))
    lit = tile_wall().crop((5, 0, TILES[1] - TILES[0] - 5, 9))
    put(b, "m-lit", lit, TILES[0] + 5, F - 119, 4.2, (0, 1))
    b.eval("window.__mock['m-tiles'].setVisible(false); window.__mock['m-lit'].setVisible(false)")
    signs = [[FIRST + i * PITCH, w] for i, (_, w) in enumerate(STALLS)]
    b.eval(f"""import('/src/signs.js').then(m => {{ const s = {S};
        m.SIGN_LOOKS.buffet = {{ face: '#1f4a3c', ink: '#ffffff', rim: '#9babb2', light: '#3d7a62' }};
        for (const [x, w] of {json.dumps(signs)}) {{
            const i = m.sign(s, x, {F} - 112, w, 'buffet').setOrigin(0.5, 0.5).setDepth(4.3); s.worldLayer.add(i);
            const g = s.add.graphics().setDepth(4.29); g.fillStyle(0x625565);
            for (const d of [-i.width / 2 + 4, i.width / 2 - 5]) g.fillRect(Math.round(x + d), {F} - 128, 1, 12);
            s.worldLayer.add(g);
        }} }})""", settle=True)
    # The six, set where the flow has them: out from behind the aft screen, the trays, the stalls, in behind the forward screen.
    pose = [["a", 9128, "walk", 2], ["b", FIRST + 4 * PITCH + 6, "back", 0], ["c", FIRST + 3 * PITCH + 50, "walk", 4],
            ["d", FIRST + 2 * PITCH - 8, "back", 0], ["e", FIRST + 16, "back", 0], ["f", 8592, "walk", 1]]
    print(b.eval(f"""(() => {{ const s = {S}, w = s.world, q = w.movers.find(m => m.def?.id === 'haz_queue'), P = {json.dumps(pose)};
        q.update = () => {{ P.forEach(([k, x, how, f], i) => {{ const p = q.people[i]; p.x = x; p.dir = -1; w.people.place(p); p.sprite.setAlpha(1).anims.stop();
            p.sprite.setFrame(how === 'back' ? p.meta.back : p.meta.anims.walk[f]); p.blocking = how !== 'back'; }}); }};
        const p = q.people[0].sprite;
        // Those whose looks are not settled: flat grey figures, the size they will be.
        const grey = (who, x, flip, depth, dy = 0) => {{ const i = s.add.image(x, p.y + dy, 'people', s.world.people.meta[who]?.stand ?? who).setOrigin(p.originX, p.originY).setFlipX(flip).setDepth(depth);
            i.setTint(0x8292a6).setTintMode(Phaser.TintModes.FILL); s.worldLayer.add(i); return i; }};
        window.__washie = grey('officer', 9752, true, 8.3);
        grey('seas_green', {TABLES[0]} - 18, false, 3.12); grey('seas_burgundy', {TABLES[1]} + 18, true, 3.12);
        return JSON.stringify([p.depth, p.originX, p.originY, p.y, Object.keys(w.people.meta).length]); }})()"""))
    put(b, "m-stand", washed(atlas("sanitizer")), 9778, F, 8.2)


def atlas(name):
    fr = json.load(open(ROOT / "assets/ship/ship.json", encoding="utf8"))["frames"][name]["frame"]
    return Image.open(ROOT / "assets/ship/ship.png").convert("RGBA").crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))


def view(b, x, face):
    b.eval(f"(() => {{ const s = {S}; s.cameras.main.startFollow(s.player, true, 0.15, 0.15); s.player.setAlpha(1); s.spawnAt({{x: {x}, y: {F}, route: 'inside'}}); s.player.setFlipX({str(face < 0).lower()}); }})()")
    b.advance(2.6, draw=False)
    return walk.snap(b)


def strip(b, a, z):
    out = Image.new("RGB", (int(X(z) - X(a)), 152))
    m = a
    while m < z:
        L, R = int(X(m)), int(X(min(z, m + 8)))
        b.eval(f"{S}.spawnAt({{x: {X(m + 6)}, y: {F}, route: 'inside'}})")
        b.advance(1.0, draw=False)
        b.eval(f"{S}.player.setAlpha(0); (() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {F - 52}); }})()")
        b.advance(0.1, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        out.paste(img.crop((int(L - v[0]), int(F - 130 - v[1]), int(R - v[0]), int(F + 22 - v[1]))), (L - int(X(a)), 0))
        m += 8
    return out


def label(im, t, x=8, y=4):
    d = ImageDraw.Draw(im)
    w = d.textlength(t, font=FONT)
    d.rectangle([x - 4, y, x + w + 4, y + 26], fill=(20, 20, 30))
    d.text((x, y - 1), t, font=FONT, fill=(255, 220, 80))


def main():
    b = pt.Browser(stepped=True)
    rooms, views = {}, {}
    try:
        b.open("?reset&play&at=buffet&did=bb5", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => false")
        lay(b)
        for name, on in (("11AN", "true"),):
            b.eval(f"window.__mock['m-tiles'].setVisible({on}); window.__mock['m-lit'].setVisible({on})")
            views[name] = [view(b, X(m), 1) for m in (164.6, 171.6, 177.4)]
            rooms[name] = strip(b, 159.0, 195.0)
        b.eval(f"(() => {{ const s = {S}, w = window.__washie; const at = () => ({{ x: w.x - 1, y: w.y - 52, top: w.y - 60 }});"
               f"window.__pop = s.popups.make('speech', at, 2); }})()")
        im = view(b, 9560, 1)
        views["aft"] = [im]
        view(b, 9716, 1)
        b.eval(f"window.__pop.setText('Washie, washie, happy, happy!').setVisible(true); {S}.world.say('Washie, washie, happy, happy!', 4000)")
        b.advance(0.8, draw=False)
        walk.snap(b).resize((960, 540), 0).save(OUT / "caf-duet.png")
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    r = rooms["11AN"]
    half = r.width // 2
    sheet = Image.new("RGB", (half * 2, 2 * 308), (20, 20, 30))
    for k in (0, 1):
        c = r.crop((k * half, 0, (k + 1) * half, 152)).resize((half * 2, 304), 0)
        label(c, "11AN, " + ("the forward half" if k == 0 else "the aft half"))
        sheet.paste(c, (0, k * 308))
    sheet.save(OUT / "caf-room-2.png")
    s = Image.new("RGB", (960, 540 + 4 + 400), (20, 20, 30))
    s.paste(views["aft"][0].resize((960, 540), 0), (0, 0))
    q = r.crop((int(X(186.0) - X(159)), 50, int(X(186.0) - X(159)) + 240, 150))
    s.paste(q.resize((960, 400), 0), (0, 544))
    label(s, "11AN, the aft end")
    s.save(OUT / "caf-aft.png")


if __name__ == "__main__":
    main()
