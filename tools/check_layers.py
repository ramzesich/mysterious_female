"""What shows through the ship's closed side, found by rule in the running game (the user, 2026-11-30, of deck 4's pillow
fight seen from deck 5: "The pillow is visible through the hull. We need to have some rule how we properly check the
layering in all surrounding cases when we add/change something").

The ship's side over a deck she is not on is drawn at the depth `exterior`; whatever is drawn deeper than that (over her
layer: a thrown pillow, a spark, a popup) shows through it unless it fades with its deck's cut-away (`behindShell`) or is
drawn only while she is on its deck. So she is stood on every deck, every few metres, inside and out, and in every room,
and at each spot every visible picture or text over the side (`exterior`) that lies on a deck she is not on, while that
deck's side is closed, is listed; in a room, whatever is drawn over the room's dim outside the room. Things meant are in
ALLOWED, each with its reason. Run it at the end of every step that adds or moves anything (with check_overlaps.py); an
empty list is the aim.

NOTHING ALREADY APPROVED IS CHANGED BECAUSE THIS CHECK LISTED IT, NEVER AUTOMATICALLY (the user, 2026-11-30). A fault
in what is already approved (built, played, committed) is shown to the user first, with its picture (--shots) and what
a fix would change, and mended only on the user's word for that fix; ALLOWED and the check's own rules likewise. A fault
in the new thing being built in the current step is mended as part of building it, since that thing is shown to the
user and approved before it is committed.

    python tools/check_layers.py              the list: what, its deck and metres, where she stood
    python tools/check_layers.py --shots      and a picture of each spot (layers-N.png in %TEMP%/bumbusik-playtest/)
    python tools/check_layers.py 4 5          only those decks (and the rooms on them)

Not seen by it: what is drawn as Graphics (bolts, rain, a rope's line; they have no bounds), and what shows only at a
moment its clock does not reach while she stands there (each spot is looked at twice, 1.2 s apart).
"""

import json
import sys

import playtest as P
from ship_layout import EXTENT, CREW_DECK, PLAYABLE
from build_ship_map import floor_y

STEP = 6            # m between the spots she stands at
# Meant: (a texture key or frame name's start, the reason).
ALLOWED = [
    ("livery:", "the ship's livery is painted on its side: drawn over the side by design"),
    ("pool-ladder-low", "deck 11's pools' tanks hang below its floor, into deck 10's height: seen while deck 11 is open, never from deck 10 (the tank is deck 11's)"),
    ("pool-hatch", "the same tank's hatch"),
    ("pool-drain", "the same tank's drain"),
]

DUMP = r"""JSON.stringify((() => {
    const s = window.__ship, W = s.world, v = s.cameras.main.worldView, out = [];
    const EXT = 8.6, ROOMDIM = 9 + 0.35, OUT = ['promenade', 'outside'];
    const room = (W.data.rooms || []).find(r => r.id === s.route);
    const seen = o => { for (let q = o; q; q = q.parentContainer) if (!q.visible || q.alpha <= 0.05) return false; return true; };
    const mine = new Set([s.player, s.bubble, s.alert, s.balconyPic, ...(W.carryBox?.items || [])].filter(Boolean));
    // (Whose each picture is, and on which route: a thing's, a person's, a mover's (its own fields, a level or two down);
    // what hangs on the outside of the side, the game's own list of it, is the outside's.)
    const own = new Map();
    const tag = (o, route) => { if (o && typeof o === 'object' && o.scene && !own.has(o)) own.set(o, route); };
    const deep = (x, route, n = 0) => { if (!x || n > 2) return; if (x.scene && x.type) return tag(x, route);
        if (Array.isArray(x)) return x.forEach(y => deep(y, route, n + 1));
        if (typeof x === 'object' && x.constructor === Object) Object.values(x).forEach(y => deep(y, route, n + 1)); };
    for (const e of s.shellSlopes || []) tag(e.gfx, 'outside');
    for (const t of W.things) (t.items || []).forEach(i => tag(i, t.route));
    for (const p of W.people.list) { tag(p.sprite, p.route); (p.items || []).forEach(i => tag(i, p.route)); }
    for (const m of W.movers) { const route = m.route ?? m.def?.route ?? 'inside';
        for (const x of Object.values(m)) if (x !== W && x !== s && x !== m.def) deep(x, route); }
    // (A pickup's glint is its pickup's: the bell gull's collar, the walkway's lifejacket box.)
    for (const g of W.glints || []) if (own.has(g.img)) tag(g.spark, own.get(g.img));
    // (A popup is its speaker's: the figure whose picture holds the head it hangs from; a "!" set over a head by hand,
    // the walkway rival's, likewise, by the figure just under it. The user, 2026-11-30: the rival's "!" was listed while
    // he and she were both on the walkway.)
    const figures = [...own.keys()].filter(o => o.type === 'Sprite' && o.visible);
    const under = (x, y) => { for (const f of figures) { let b; try { b = f.getBounds(); } catch (e) { continue; }
        if (x >= b.left && x <= b.right && y >= b.top && y <= b.bottom) return own.get(f); } };
    for (const p of s.popups?.list || []) { let h = null; try { h = p.shown?.() && p.speaker?.(); } catch (e) {}
        const r = h && under(h.x, h.y); if (r) [p.img, ...(p.dots || [])].forEach(i => tag(i, r)); }
    // (The ship's side drawn, closed, at a point now: a tile of it that a deck's cut-away fades, at full.)
    const closedAt = (x, y) => { const t = s.exteriorLayer.getTileAt(Math.floor(x / 16), Math.floor(y / 16));
        return !!t && s.cutIds.has(t.index) && t.alpha > 0.5; };
    const name = o => o.type === 'Text' ? 'text:' + String(o.text).slice(0, 24)
        : o.texture ? (o.texture.key === '__DEFAULT' || o.texture.key === '__MISSING' ? o.type : o.texture.key + (o.frame && o.frame.name !== '__BASE' ? ':' + o.frame.name : '')) : o.type;
    const walk = list => {
        for (const o of list) {
            if (o.list && o.type !== 'Text') { if (o.visible !== false) walk(o.list); continue; }
            if (o.type === 'Graphics' || o.hlCopy || mine.has(o) || o.scrollFactorX === 0 || !o.getBounds) continue;
            if (!(o.depth > EXT) || !seen(o) || OUT.includes(own.get(o))) continue;
            // (A shape with nothing drawn: the bridge's alarm wash at rest, transparent until the alarm sounds.)
            if (o.isFilled !== undefined && !(o.isFilled && o.fillAlpha > 0.02) && !(o.isStroked && o.strokeAlpha > 0.02)) continue;
            let b;
            try { b = o.getBounds(); } catch (e) { continue; }
            if (o.type === 'Text' && !own.has(o)) { const r = under(b.centerX, b.bottom + 6); if (r) own.set(o, r); if (OUT.includes(r)) continue; }
            if (!b.width || !b.height || b.right < v.x || b.left > v.right || b.bottom < v.y || b.top > v.bottom) continue;
            if (room) {
                // (In a room: over its dim, outside the room's own picture.)
                const inside = b.centerX > room.x0 && b.centerX < room.x0 + room.width && b.bottom > room.floor - 150 && b.top < room.floor + 4;
                if (o.depth <= ROOMDIM || inside) continue;
                out.push([name(o), +o.depth.toFixed(3), Math.round(b.centerX), Math.round(b.bottom), 'room', own.get(o) ?? '?']);
                continue;
            }
            if (!closedAt(b.centerX, b.centerY)) continue;
            out.push([name(o), +o.depth.toFixed(3), Math.round(b.centerX), Math.round(b.bottom), s.deckOfY(b.bottom - 2) ?? 'hull', own.get(o) ?? '?']);
        }
    };
    walk(s.children.list);
    return out;
})())"""


def allowed(name):
    return any(name.startswith(a) for a, _ in ALLOWED)


def spots(decks):
    """Where she stands: every deck, every STEP m along it (deck 3 its crew corridor), inside; the promenade and the boat
    walkway outside; then every room, at its middle."""
    for d in decks:
        a, b = CREW_DECK["span"] if d == CREW_DECK["deck"] else EXTENT[d]
        m = a + 2
        while m < b - 1:
            yield d, m, "inside"
            m += STEP
    for d in (6, 7):
        if d in decks:
            m = 102
            while m < 230:
                yield d, m, "promenade"
                m += STEP


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    decks = [int(a) for a in args] or [CREW_DECK["deck"]] + PLAYABLE
    b = P.Browser(stepped="--real" not in sys.argv)
    rows, seen = [], set()
    try:
        def fresh():
            b.open("?reset&play&cards=all")
            b.wait(0.5)
            # (Untouchable, so that no hazard sends her off: the check is of what is drawn, not what happens.)
            b.eval("window.__ship.scareContact = () => null")
        scenes = []
        fresh()
        places = list(spots(decks))
        rooms = json.loads(b.eval("JSON.stringify((window.__ship.world.data.rooms || []).map(r => [r.id, r.deck, r.x0, r.floor, r.width]))"))
        for rid, rdeck, x0, floor, width in rooms:
            if rdeck in decks:
                places.append((rdeck, (x0 + width / 2 - 480) / 48, rid))
        for n, (d, m, route) in enumerate(places):
            if route in ("inside", "promenade"):
                x, y = P.exact_x(m), floor_y(d)
            else:
                r = next(r for r in rooms if r[0] == route)
                x, y = r[2] + r[4] / 2, r[3]
            b.eval(f"window.__ship.spawnAt({{x: {x}, y: {y}, route: '{route}'}})")
            b.wait(0.5)
            if b.eval("window.__ship.mode") != "play":
                # (A scene set off here: noted, and the page loaded again rather than carry her out of it mid-scene,
                # which play cannot do: the theatre's rival on his lamp showed through deck 6 from deck 7 that way.)
                scenes.append((d, m, route))
                fresh()
                continue
            for k in range(2):
                if k:
                    b.wait(1.2)
                st = b.eval("[window.__ship.mode, window.__ship.route]")
                if st[1] != route:
                    break
                for name, depth, cx, cy, deck, owner in json.loads(b.eval(DUMP)):
                    if allowed(name):
                        continue
                    key = (name, round(cx / 48), deck)
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append((" ".join(name.split()), depth, (cx - 480) / 48, cy, deck, d, m, route, x, y))
            if n % 40 == 39:
                print(f"  ({n + 1} of {len(places)} spots)", flush=True)
        rows.sort(key=lambda r: (str(r[4]), r[2]))
        for name, depth, mm, cy, deck, d, m, route, x, y in rows:
            where = f"over the room's dim" if deck == "room" else f"deck {deck:2}"
            print(f"{where:20} {mm:6.1f} m  {name}  (depth {depth})   seen from deck {d} {route} at {m:.1f} m")
        print(len(rows), "seen through")
        for d, m, route in scenes:
            print(f"  (a scene starts at deck {d} {route} {m:.1f} m: not looked at there)")
        if "--shots" in sys.argv and rows:
            from PIL import Image, ImageDraw
            import walk as W
            tiles = []
            for i, (name, depth, mm, cy, deck, d, m, route, x, y) in enumerate(rows):
                b.eval(f"window.__ship.spawnAt({{x: {x}, y: {y}, route: '{route}'}})")
                b.wait(0.6)
                tile = W.snap(b).convert("RGB")
                ImageDraw.Draw(tile).text((3, 3), f"{i}: {name} d{deck} {mm:.1f} m"[:70], fill=(255, 255, 0))
                tiles.append(tile)
            for n in range(0, len(tiles), 6):
                part = tiles[n:n + 6]
                sheet = Image.new("RGB", (2 * 480, ((len(part) + 1) // 2) * 270))
                for i, tile in enumerate(part):
                    sheet.paste(tile, ((i % 2) * 480, (i // 2) * 270))
                out = P.OUT / f"layers-{n // 6}.png"
                sheet.save(out)
                print(out)
    finally:
        b.close()


if __name__ == "__main__":
    main()
