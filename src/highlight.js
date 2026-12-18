// What she can use, shown where she can use it (the user, 2026-11-23, plan-the-rest §7c, from GIF mock-ups of
// every kind): while she stands where E would act on a thing, the thing's colours pulse between its own state and
// the other one, and settle back when she leaves. A thing drawn in full colour (a lift, a cart, a room's fitting)
// pulses down toward the wall's colour and back; a thing drawn muted like the props (the pool bar, the jackpot
// slots, the captain's door) pulses up to its full colours and back. People never change. (Until 2026-12-09 the
// pulse went as deep as the place's props are washed, and a pickup pulsed as any thing, with a spark at its corner.)
//
// **Since 2026-12-09** (the user, of three looks mocked up in the running game on seven things: "The books and
// collectibles: full color, then a glint. Remove the spark ... All the rest: evened-out pulse"):
// - **The pulse is as deep as the thing needs, not as its place is washed** (`even`, `EVEN`): measured, a pulse to the
//   place's wash moved a white crew door's colours by a third of what it moved a cabin door's, and a steel door's by
//   nothing. Now every thing's colours move by one amount (a mean CIE Lab distance of 11.5 for a small thing down to
//   9 for a door's size: a large surface reads louder), the depth worked out from its own pixels; a thing too pale to
//   show a wash toward the wall (it would take more than 45%) pulses toward a shade of the wall instead. A thing
//   washed at rest comes up from its wash as she arrives (`EASE`) and pulses between its full colours and that depth.
// - **A thing drawn into a room's picture is cut by its true shape** (the user, the same day: "a wider area pulsing,
//   than the object itself"; "carefully fix the others"): the box round it used to be cut by flooding the wall's flat
//   colour away, and the rooms have textured walls since (her mirror took a slab of wallpaper with it, a balcony door
//   pulsed as stray lines). Its shape comes from `assets/ship/rooms/use-shapes.json` (tools/build_use_shapes.py,
//   `shape`); the flood is only for what has no shape there (the shower, the chute). A balcony's glass door pulses as
//   a door: its see-through panes are filled in the copy (`boxPicture`).
// - **What she picks up (a book, a thing to find, the socks, the parasol, a key card lying out) does not pulse:** it
//   comes into its full colours and stays, and a narrow band of light crosses it every two seconds (`GLINT`,
//   `glintMake`, `glintDraw`). The pickups' spark (`world.glint`, a star at their corner now and then) is gone with it.
//
// The wash is the one the ship's props have (tools/build_ship_art.py's `muted`: each colour toward the corridor
// wall, by the place's level from tools/wash_levels.py, the map's `washLevels`), or a room's (30% toward its own
// wall, tools/draw_rooms.py's WASH). It is drawn as a copy of the thing's picture filled with the wall's colour
// over it at the wash's strength (the same sum, colour by colour), so nothing new is drawn and nothing is built;
// a muted map piece is shown by its full twin with that copy over it at rest, which is the muted twin exactly.
//
// **Doors are secrets too** (the user, 2026-11-23: "make all doors look like their background neighboring doors. Or,
// like other background things around them, if there are no doors"): at rest every door she can use is washed as the
// background doors beside it are (the guest cabins' 35%), or as the props round it, or inside a room as the room
// (30% toward its wall); a trunk's door with nothing round it 20% (the user). The pulse brings it up to full colour.
// Left as they are (the user): the lifts, the glass doors across the deck, deck 11's lone steel one, the balconies'
// doors, the lifeboat's roof hatch, the shower's door; the captain's door and the nook's bookcase are muted already. `restDoors`, once the world is built.
//
// Which thing is the one E would act on is asked as the ship scene asks it (`ShipScene.update`'s E chain: the
// world's things and carts, a key card, the shower, the mirror, a route's door, a door across the deck, a lift, a
// trunk's door), in that order, the first one only. The story's E with people is theirs and shows nothing.

import { MASSAGE, PLAYER, SHOWER } from './config.js';

const PERIOD = 1600;        // ms, full colour to the wash and back
const SETTLE = 270;         // ms, from the deepest pulse back to its own state once she has gone
const EASE = 250;           // ms, a thing's look coming on as she arrives (its wash at rest eased into the pulse)
// The pulse's depth, the same for the eye whatever the thing: its colours' mean CIE Lab distance between the pulse's two
// ends, `small` for a thing of `from` px or fewer down to `big` for one of `to` px or more; never deeper than `most`;
// past `pale` toward the wall, toward the wall's colour times `shade` instead.
const EVEN = { small: 11.5, big: 9, from: 300, to: 1500, most: 0.6, pale: 0.45, shade: 0.5 };
// The glint over what she picks up: a band leaning like "/" that crosses the thing left to right in `sweep` ms, once
// every `every`, the first `first` ms after she arrives: three px of light, a px fainter either side, a px of shade
// behind it (so that it shows on a white thing too).
// What a pane of glass stands for when a thing's colours are measured (a balcony door seen from inside: its panes are
// see-through in the room's picture, the sea and the sky behind them): a mid sea blue.
const GLASS = [150, 200, 238];
const GLINT = { every: 2000, sweep: 480, first: 260, light: [255, 250, 232], shadow: [58, 48, 62] };
const WALL = 0xe9dfcc;      // the corridor wall the props are washed toward (tools/build_ship_art.py's WALL)
const ROOM_WASH = 0.3;      // a room's wash toward its own wall (tools/draw_rooms.py, draw_cabin.py, draw_linen.py)
// A room's door back out washed less than that, by its route (the linen room's: "a bit more full color, also
// proportionally affecting its pulse range", the user, 2026-11-23; its pulse from there to full colour).
const ROOM_DOOR_WASH = { linen: 0.2 };
// A room's door washed toward another room's wall, by its route: the Medical Center's toward her crew cabin's, so that
// the two doors are one tone (the user, 2026-12-07).
const ROOM_DOOR_WALL = { medical: 'room-crewcabin' };
const SUFFIX = { '-bg': 0.35, '-w20': 0.20, '-lt': 0.12, '-w8': 0.08, '-w6': 0.06 };      // (`-w6`: the theatre's own pieces, 2026-11-24; `-w8`: Magnum's, 2026-12-05)
// (Her crew cabin's door pulsed down to 40% once, "only for this door here"; muted at rest since, it pulses up.)
// The books lying in the world rest a little washed toward the wall where they lie (the corridor's, or their room's), and
// pulse up to full colour (the user, 2026-11-28: "give all of them a little bit of wash"); `restBooks`.
const BOOK_REST = 0.15;
// A picture on a wall that rests a little washed toward the wall, and pulses up to full colour as the books do: the Sushi
// Bar's (the user, 2026-12-06: "Give it a small wash", 12% of four strengths drawn in the game); `restBooks`.
const PICTURE_REST = { pic_sushi: 0.12 };
const TRUNK_ALONE = 0.2;    // a trunk's door with no background door and no prop round it (the user, 2026-11-23)
const SKIP_DOORS = /^(roof|balcony|bookcase)$/;   // a room's doors left as they are: the lifeboat's hatch, the
                                                  // balconies' (the user: to be worked on), the nook's bookcase (muted)
const ROOM_WALLS = { 'cabin-8206': 0xece3cf, 'linen-room': 0xdfe8e2 };   // (draw_cabin.py's, draw_linen.py's WALL)
// Figures never pulse (the user: "People shall not change tones at all"), nor Bumbot.
//
// **The people at rest** (the user, 2026-11-29, of four mock-ups in the game: "No distinction between the NPC's that
// are passable and the NPC's that are not"; "Let's take D. The rule is: they have to get the same wash as the props in
// that same location as they are. Because it varies."): whoever is not in her way is washed as the props where they
// stand are (`restPeople`, `figureLevel`: the nearest washed prop on their floor, a guest cabin corridor's doors, the
// place's level; in a room the room's 30% toward its wall; nothing where the place keeps its props' own colours, La
// Cucina, Bliss, Cagney's). In full colour: whoever her body meets (a person's `touch`, a line's `blocking` frame by
// frame, a mover's own figures, `inWay`), while they are in her way (stood aside, serving a table or at a picture
// with their back to us they are washed, eased over PEOPLE_EASE); whoever she has business with (`npc_`, anyone with
// a wish over their head, but one marked `washBy`: the Sushi Bar's old master, the user, 2026-12-18); the rival (but on the sun deck, by his `washBy`: 12%, the user, 2026-12-18); anyone in a doorway (the room's dark's).
const PEOPLE_EASE = 220;    // ms, a figure's wash coming or going as they get in or out of her way
// (Someone eating a tangerine out of her way, a part of their place's wash, the tangerine in their hand as washed: the
// user, 2026-11-30: "make the wash slightly less, the sudden change in tone looks weird; the tangerine should take the
// same wash".)
const EATING_WASH = 0.6;
const BUSINESS = /^npc_/, RIVAL = /^riv_/;
const FIGURES = /^(people|bumbot|her|court|reading|drill|gags|towels)/;
// Things whose picture is a map piece (their own `items` hold none, or a small thing on it): the piece's name
// without its wash's suffix (or a texture's key), found where the thing stands.
// (The lunch at the Seven Seas' pass pulses by its own pictures, the tray and its cloche: it was the cabinet of plates
// it stood on, gone with near-catch 1's remake, 2026-11-24. The user: "the tray is a pickable object, it should pulsate".)
const PIECES = {
    src_icecream: 'ice-cream-machine', src_coffee: 'coffee-station', src_cocktail: 'pool-bar',
    sec_jackpot: ['jackpot-pair', 'jackpot-reels', 'jackpot-lever'], sec_hottub: ['hot-tub-water', 'hot-tub'], sec_slide: 'kids-slide', sec_piano: 'grand-piano',
    sec_captain: 'door-cabin', sec_chess: 'chess-pawn', sec_peek_sea: 'peek-sea',
    sec_oddbook: 'bookcase', chair: 'reading-chair', hatch_pool: ['pool-hatch-shut', 'pool-hatch-back'],
    ear_choir: 'door-cabin',   // (deck 8 forward's choir door, the user, 2026-12-09: the corridor's own cabin door)
    pic_plaque: 'plaque-reader',   // (deck 7's forward plaque wall, row 90: the line allowed by the user, 2026-12-05; the watercolour, 2026-12-06)
};
// Things drawn into a room's picture: the room's picture, a box [x, y, w, h] in it a px wider than the thing all
// round but at its foot (the wall round it is found from the box's edge: `boxPicture`), and whether the thing is
// kept in full colour in the room (its `Room.full`, `keep`) or washed with the rest.
const IN_ROOM = {
    // (`depth`: deeper than the room's 30%: the mirror "slightly stronger", the shower's pale door hardly showed;
    // the user, 2026-11-23.)
    mirror: { key: 'room-crewcabin', box: [2, 57, 25, 71], full: true, depth: 0.4 },   // tools/draw_rooms.py: her mirror
    shower: { key: 'cabin-8206', box: [5, 43, 37, 81], full: true, depth: 0.4 },       // tools/draw_cabin.py: SHOWER (kept)
    // The desk alone, its top and its body down to the floor (the user, 2026-11-23, circled: "only the table itself
    // should pulse. Without the trash bin, without the TV, without the desk's other parts"): by the shapes
    // tools/draw_cabin.py draws it with (`keep`, its own px), the bin standing in it cut out (`cut`), the phone and
    // the programme on its top left out (above its top's row).
    desk: { key: 'cabin-8206', box: [92, 88, 37, 36], full: false,
        keep: [[92, 88, 128, 92], [94, 93, 126, 123]], cut: [[105, 104, 119, 123]] },
    // Her bed (ShipScene's CABIN.bed): its shape is its own front, `cabin-8206-bed.png` (the shapes file's; the sofa behind
    // it pulsed with it once the room was redecorated, the user, 2026-11-25: "the sofa is pulsing, where only the bed has
    // to"). In the room's own colours (`full`) since 2026-12-09: worked back out of a wash the redrawn room does not
    // have, its runner went near black and its sheets blue.
    bed: { key: 'cabin-8206', box: [137, 57, 101, 71], full: true },
    chute: { key: 'linen-room', box: [112, 82, 35, 37], full: true },           // tools/draw_linen.py: the chute's hatch (kept)
    // The restrooms by the Chapel (tools/draw_rooms.py's `restroom`, the user, 2026-11-24): its mirror, as her crew
    // cabin's. (Its hand dryer pulsed too until 2026-12-05: no longer interactable, the user.)
    'mirror:restroom': { key: 'room-restroom', box: [4, 52, 19, 57], full: true, depth: 0.4 },   // (18 px lower, 2026-11-25)
    // The lighting catwalk's railing at its far end, the words scratched into it (tools/draw_rooms.py's `rail_end`, the
    // user, 2026-12-02): its last stretch of handrail and its end post, by their shapes.
    sec_engraving: { key: 'room-lighting', box: [446, 90, 34, 37], full: false,
        keep: [[446, 92, 472, 96], [472, 90, 478, 126]] },
    // The lighting booth's console (src/world/lampbar.js): its desk top with the keys and the faders.
    booth_console: { key: 'room-lighting', box: [86, 92, 118, 9], full: false, keep: [[87, 93, 202, 99]] },
    // The picture over her bed in her crew cabin (`pic_crewcabin`, the user, 2026-12-09), its frame and its nail
    // (tools/draw_rooms.py's `bumbot_picture`, placed at 172, 46), washed with the room; by their shapes, so that the
    // wallpaper's dots round it stay as they are.
    pic_crewcabin: { key: 'room-crewcabin', box: [171, 42, 54, 33], full: false,
        keep: [[172, 46, 223, 73], [197, 43, 198, 45]] },
};

const rgbOf = v => [(v >> 16) & 255, (v >> 8) & 255, v & 255];
const shadeOf = v => rgbOf(v).reduce((a, c) => (a << 8) | Math.round(c * EVEN.shade), 0);
const lin = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
const f3 = t => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
function lab(r, g, b) {
    const R = lin(r), G = lin(g), B = lin(b);
    const fx = f3((0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047), fy = f3(0.2126 * R + 0.7152 * G + 0.0722 * B);
    const fz = f3((0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883);
    return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
}

// A copy cut as its picture is (a door's leaf drawn in front of her as she steps out of it is the door's picture
// cut to the leaf: copied whole, the doorway's part of the copy lay over her).
function sameCut(o, c) {
    const k = o._crop;
    if (o.isCropped && k) {
        if (!c.isCropped || c._crop.x !== k.x || c._crop.y !== k.y || c._crop.width !== k.width || c._crop.height !== k.height) {
            c.setCrop(k.x, k.y, k.width, k.height);
        }
    } else if (c.isCropped) c.setCrop();
}

export class Highlight {
    constructor(scene, levels) {
        this.s = scene;
        this.levels = levels;
        this.on = new Map();        // key -> { parts, p, since, base, k }
        this.walls = {};
        this.rest = new Map();      // a door's picture -> its wash at rest { over, k }; `restDoors`
        this.restBox = new Map();   // a room door drawn in its room's picture, by its box -> { over, k }
        this.skipped = [];          // doors with nothing to take a tone from (for the tests and the log)
        this.restOff = false;       // (for pictures of before and after: the doors' wash at rest not drawn)
        this.last = null;           // what pulsed in the frame before
        this.used = null;           // what E has just acted on: no pulse until she is free and at something else
        this.spreads = {};          // a picture's colours against a wash, measured once: `spread`
        this.serial = 0;
        scene.events.on('postupdate', (time, delta) => this.update(time, delta));
    }

    // --- Which thing E would act on, now --------------------------------------------------------------------
    target() {
        const s = this.s, p = s.player, w = s.world;
        if (!w || s.mode !== 'play' || s.intro || s.viewing || !s.grounded || s.script) return null;
        // The world's: carts first, then its things (world.interact's order; the story's people are theirs).
        const massage = this.massageTable();
        if (massage) return massage;
        for (const t of w.pushables) {
            if (w.carry || s.holding) break;
            if (t.route !== s.route || Math.abs(p.y - t.y) > 4 || (t.flag && w.progress.has(t.flag) && !t.free)) continue;
            if (!w.met(t.needs)) continue;
            const side = p.x < t.x ? -1 : 1;
            if (t.sides && side !== t.sides) continue;
            const end = t.width / 2 + PLAYER.bodyWidth / 2;
            if (Math.abs(Math.abs(p.x - t.x) - end) < (t.top ? 18 : 10)) return { key: `push:${t.id}`, thing: t, items: t.items };
        }
        for (const t of w.things) {
            if (!t.interact || t.done || t.used || !w.usable(t) || (s.holding && !t.look)) continue;
            if (t.hands && w.carry) continue;       // (hers with nothing in her hands: Guest Services' microphone)
            if (Math.abs(p.x - t.x) > (t.reach ?? 18)) continue;
            if (t.from != null ? Math.abs(p.y - (t.y - t.from)) > 4 : (Math.abs(p.y - t.y) > 8 && Math.abs(p.y - (t.level ?? t.y)) > 8)) continue;
            if (t.high && Math.abs(p.y - t.level) > 8) continue;
            return { key: `thing:${t.id}`, thing: t };
        }
        if (!s.holding) {
            const c = s.progress.cards.find(c => c.items[0].visible && Math.abs(p.x - c.x) < 18 && Math.abs(p.y - c.y) < 6);
            if (c) return { key: `card:${c.card}`, items: c.items, x: c.x, y: c.y };
            // (ShipScene.tryShower: the stall's columns 6 to 40 of the cabin's picture, CABIN.shower, and SHOWER.reach.)
            const cab = s.cabin;
            if (cab && s.route === 'cabin' && p.x >= cab.room.x + 6 - SHOWER.reach && p.x <= cab.room.x + 40 + SHOWER.reach) {
                return { key: 'shower', room: 'shower' };
            }
        }
        const mirror = w.rooms[s.route]?.mirror;
        if (mirror !== undefined && !s.holding && !w.carry && Math.abs(p.x - mirror) <= 14) {
            const room = IN_ROOM[`mirror:${s.route}`] ? `mirror:${s.route}` : 'mirror';
            return { key: room, room };
        }
        const door = s.routeDoorAt(p.x, p.y);
        if (door) {
            const x = door.d ? (door.leaving ? door.d.x : door.d.outX) : (door.room ? door.room.door : door.x);
            return { key: `door:${x}:${Math.round(p.y)}`, door: { x, y: p.y } };
        }
        if (s.route === 'inside') {
            // (Also from the top of deck 7's carton stopped against it, as ShipScene `useBulkheadDoor` asks: src/world/dolly.js `atDoor`.)
            const b = s.bulkheads.find(b => !b.open && ((Math.abs(p.y - b.floor) <= 4 && Math.abs(p.x - b.x) <= 24)
                || s.world.movers.some(m => m.atDoor?.(b))));
            if (b) return { key: `bulkhead:${b.id}`, bulkhead: b };
            const lift = s.liftAt(p.x, p.y);
            if (lift) return { key: `lift:${lift.lift.x}:${lift.i}`, lift: { x: lift.lift.x, y: lift.lift.floors[lift.i].y } };
            const td = !s.holding && s.trunkDoorAt(p.x, p.y);
            if (td && !td.open) return { key: `trunk:${td.sprite.x}:${td.y}`, items: [td.sprite] };
        }
        return null;
    }

    // The spa's tables: E there is the story's massage (src/world/spa.js), a table being a map piece.
    massageTable() {
        const s = this.s, w = s.world, st = w.story;
        if (!st?.spaState || st.spaState.busy || s.route !== 'inside' || w.carry || s.holding) return null;
        const m = st.who?.('amb_masseur');
        if (!m?.on || Math.abs(s.player.y - m.y) > 8) return null;
        const t = st.spaTables().find(t => Math.abs(s.player.x - t.x) <= MASSAGE.reach);
        return t ? { key: `massage:${t.x}`, piece: { name: 'massage-table', x: t.x, y: m.y } } : null;
    }

    // --- Its pictures -------------------------------------------------------------------------------------
    parts(tg) {
        const s = this.s;
        const pics = [];
        const add = (obj, extra = {}) => { if (obj && obj.texture && !FIGURES.test(obj.texture.key)) pics.push({ obj, ...extra }); };
        if (tg.room || (tg.thing && IN_ROOM[tg.thing.id])) {
            const R = IN_ROOM[tg.room ?? tg.thing.id];
            const obj = this.find(o => o.texture?.key === R.key)[0];
            if (obj) add(obj, { full: R.full, room: R.key, cut: R.cut, depth: R.depth, ...(R.keep ? { box: R.box, keep: R.keep } : this.shape(R.key, R.box)) });
        } else if (tg.piece) {
            const o = this.piece(tg.piece.name, tg.piece.x, tg.piece.y, 40);
            if (o) add(o);
        } else if (tg.thing) {
            const t = tg.thing, name = PIECES[t.id] ?? (t.id.startsWith('chair_') ? 'reading-chair' : null)
                ?? (t.id.startsWith('haz_dnd') ? 'door-cabin-dnd' : null);
            if (name) {
                // (A thing with a picture for each of its states names them all: the first one showing.)
                for (const n of [].concat(name)) {
                    const o = this.piece(n, t.x, t.level ?? t.y, (t.reach ?? 18) + 16);
                    if (o) { add(o); break; }
                }
            } else {
                for (const i of t.items ?? []) if (i?.type === 'Image' || i?.type === 'Sprite') add(i);
            }
        } else if (tg.items) {
            for (const i of tg.items) if (i?.type === 'Image' || i?.type === 'Sprite') add(i);
        } else if (tg.door && s.route !== 'inside' && s.route !== 'promenade') {
            // Inside a room, its way out is drawn in the room's own picture (in full colour, `Room.full`): the door's
            // box there, the wall round it taken out (the corridor's door picture is behind the room's, unseen).
            const obj = this.find(o => o.visible && o.texture.key === this.roomKey())[0];
            if (obj) add(obj, { ...this.shape(obj.texture.key, this.doorBox(obj, tg.door.x, tg.door.y)), full: true, room: this.roomKey() });
        } else if (tg.door) {
            const { x, y } = tg.door;
            const near = this.find(o => (o.type === 'Image' || o.type === 'Sprite') && o.visible
                && (/^door/.test(o.texture.key) || /^door/.test(String(o.frame.name)))
                && Math.abs(o.getBounds().centerX - x) < 20 && Math.abs(o.getBounds().bottom - y) < 8)
                .sort((a, b) => Math.abs(a.getBounds().centerX - x) - Math.abs(b.getBounds().centerX - x));
            // (A door between the promenade and a deck is two pictures at one spot, the deck's own and the one drawn on
            // the ship's side: whichever she sees pulses. The user, 2026-12-09: out there nothing showed.)
            for (const o of near) if (o === near[0] || (Math.abs(o.x - near[0].x) < 1 && o.frame.name === near[0].frame.name)) add(o);
        } else if (tg.lift) {
            const { x, y } = tg.lift;
            for (const o of this.find(o => ['lift-leaf-l', 'lift-leaf-r', 'lift-frame'].includes(o.texture?.key) && o.visible
                && Math.abs(o.getBounds().centerX - x) < 24 && Math.abs(o.getBounds().bottom - y) < 8)) add(o);
        } else if (tg.bulkhead) {
            add(this.shutPicture(tg.bulkhead));
        }
        return pics;
    }

    // The true shape of a thing drawn into a room's picture, for the box the game would take for it: the shapes file's
    // (tools/build_use_shapes.py) whose box overlaps it most, as `{ box, keep }` (its rows as boxes of one row); with
    // none there, the box alone, cut by the wall's colour as it always was (`boxPicture`).
    shape(key, box) {
        this.shapes ??= this.s.cache.json.get('use-shapes') ?? {};
        const over = q => Math.max(0, Math.min(q.box[0] + q.box[2], box[0] + box[2]) - Math.max(q.box[0], box[0]))
            * Math.max(0, Math.min(q.box[1] + q.box[3], box[1] + box[3]) - Math.max(q.box[1], box[1]));
        const best = (this.shapes[key] ?? []).filter(q => over(q) > 0).sort((a, b) => over(b) - over(a))[0];
        return best ? { box: best.box, keep: best.rows.map(([y, x0, x1]) => [x0, y, x1, y]) } : { box };
    }

    // A room door's box in its room's picture: 17 px either side of its middle, 84 up from the floor.
    doorBox(obj, x, y) {
        const tl = obj.getTopLeft(), dx = Math.round(x - tl.x), fy = Math.round(y - tl.y);
        const x0 = Math.max(0, dx - 17), y0 = Math.max(0, fy - 84);
        return [x0, y0, Math.min(obj.width, dx + 18) - x0, fy - y0];
    }

    // --- Doors at rest, washed like what stands round them ------------------------------------------------------
    restDoors() {
        const s = this.s, w = s.world;
        const all = this.find(o => o.getBounds && (o.type === 'Image' || o.type === 'Sprite'));
        const B = o => o.getBounds();
        const muted = o => /-(bg|w20|lt)$/.test(String(o.frame.name));
        const isDoor = o => /door/.test(o.texture.key) || /door/.test(String(o.frame.name));
        // The level round a door: the background doors beside it, else the props round it.
        const level = (x, y) => {
            const nb = all.filter(o => isDoor(o) && muted(o) && Math.abs(B(o).bottom - y) < 10 && Math.abs(B(o).centerX - x) > 24
                && Math.abs(B(o).centerX - x) < 420).sort((a, b) => Math.abs(B(a).centerX - x) - Math.abs(B(b).centerX - x))[0];
            const pr = nb ?? all.filter(o => o.texture.key === 'shipart' && muted(o) && !/^(door|railing)/.test(o.frame.name)
                && Math.abs(B(o).bottom - y) < 12 && Math.abs(B(o).centerX - x) < 160).sort((a, b) => Math.abs(B(a).centerX - x) - Math.abs(B(b).centerX - x))[0];
            return pr ? SUFFIX[Object.keys(SUFFIX).find(k => pr.frame.name.endsWith(k))] : null;
        };
        // (A place's own level, tools/wash_levels.py's table: for a room's door with nothing washed near it.)
        const placed = (x, y) => {
            const L = this.levels;
            if (!L) return null;
            const deck = Math.round(s.deckAt(y - 2)), place = L.places.find(([d, a, b]) => d === deck && x >= a && x < b);
            // (A place whose props are in their own colours, Bliss: its doors rest as a lone trunk door does, so that they
            // still pulse up to full colour. The user, 2026-11-26.)
            if (place && place[3] === 0) return TRUNK_ALONE;
            return (place ? place[3] : (L.decks[deck] ?? L.default)) / 100;
        };
        const own = (x, y) => (this.levels?.places.some(([d, a, b, lv]) => lv === 0 && d === Math.round(s.deckAt(y - 2)) && x >= a && x < b) ? TRUNK_ALONE : null);
        const at = (x, y) => all.filter(o => isDoor(o) && !muted(o) && !FIGURES.test(o.texture.key)
            && Math.abs(B(o).centerX - x) < 20 && Math.abs(B(o).bottom - y) < 10);
        const wash = (pics, k, what) => {
            if (k == null) { this.skipped.push(what); return; }
            for (const o of pics) if (o && !this.rest.has(o)) {
                const over = this.copy(o, WALL);
                this.rest.set(o, { over, k });
            }
        };
        const roomPic = route => all.find(o => o.texture.key === (route === 'cabin' ? 'cabin-8206' : route === 'linen' ? 'linen-room'
            : route === 'chapel' ? 'chapel-room' : `room-${route}`));
        const inside = (route, x, y) => {
            const obj = roomPic(route);
            if (!obj) return;
            const pic = this.shape(obj.texture.key, this.doorBox(obj, x, y)), box = pic.box, key = `${obj.texture.key}:${box.join(',')}`;
            if (this.restBox.has(key)) return;
            const k = ROOM_DOOR_WASH[route] ?? ROOM_WASH;
            const over = this.boxPicture(obj, pic, 'full', k, this.wallOf(ROOM_DOOR_WALL[route] ?? obj.texture.key));
            this.restBox.set(key, { over, k, o: obj });
        };
        for (const r of s.rooms) {
            const doors = r.doors ?? [{ x: r.door, outX: r.door, outY: r.floor, outRoute: 'inside' }];
            for (const d of doors) {
                if (SKIP_DOORS.test(d.kind ?? '') || r.hidden) continue;
                // (With nothing washed near it, its place's level: the galley's door, since the pass's counter, a piece of
                // the game's own in its own colours, took the place of the cabinet by it. 2026-11-24.)
                if (d.outRoute === 'inside' || d.outRoute === 'promenade') wash(at(d.outX, d.outY), level(d.outX, d.outY) ?? placed(d.outX, d.outY), `room ${r.route} at ${d.outX}`);
                inside(r.route, d.x, r.floor);
            }
        }
        if (s.promenade) for (const x of s.promenade.doors) wash(at(x, s.promenade.floor), level(x, s.promenade.floor) ?? own(x, s.promenade.floor), `promenade door at ${x}`);
        // The doors across the deck: the glass ones (one-way ones too) stay as they are (the user: "Leave all the glass
        // doors as they are now"), and a steel one with nothing round it (deck 11's, by the lido): only the steel ones
        // by something take its tone.
        for (const b of s.bulkheads) {
            const glass = b.shut.type !== 'Graphics' || b.shut.commandBuffer?.includes(0xbfe6f5);
            const k = level(b.x, b.floor);
            if (glass || k == null) continue;
            wash([this.shutPicture(b), b.openDoor].filter(o => o?.texture), k, `door across deck at ${b.x},${b.floor}`);
        }
        for (const t of s.trunks) for (const d of t.doors) wash([d.sprite], level(t.x, d.y) ?? TRUNK_ALONE, `trunk at ${t.x},${d.y}`);
        for (const t of w.things) if (/^haz_dnd/.test(t.id)) wash(at(t.x, t.y), level(t.x, t.y), `${t.id}`);
        this.restDone = true;
    }

    // The books lying in the world, each as it is placed (one may come later: book 8 after the horn), and the pictures of
    // `PICTURE_REST`: washed at rest.
    restBooks() {
        const s = this.s;
        for (const t of s.world.things) {
            const o = t.pick;
            if (!/^book_/.test(t.id) || !o?.scene || this.rest.has(o)) continue;
            const key = t.route === 'cabin' ? 'cabin-8206' : t.route === 'linen' ? 'linen-room' : t.route === 'chapel' ? 'chapel-room'
                : `room-${t.route}`;
            this.rest.set(o, { over: this.copy(o, s.textures.exists(key) ? this.wallOf(key) : WALL), k: BOOK_REST });
        }
        // (And a thing that says how it rests itself, `rest: { k, wall }`: the Arcade's claw machine, washed toward its
        // room's night blue, 2026-12-09.)
        for (const t of s.world.things) {
            const r = PICTURE_REST[t.id] != null ? { k: PICTURE_REST[t.id], wall: WALL } : t.rest, o = r && t.items?.[0];
            if (o?.scene && !this.rest.has(o)) this.rest.set(o, { over: this.copy(o, r.wall), k: r.k });
        }
    }

    // --- The people at rest: whoever is not in her way, washed like the props where they stand -----------------------
    // Is this figure drawn in full colour, now?
    inHerWay(p) {
        // (A figure cut to a doorway is the room's, in full colour; but for one washed in it too, `washInDoor`: deck 9's
        // cadets, the user, 2026-12-13.)
        if (p.door && !p.washInDoor) return true;
        if (p.asleep) return false;         // (the pool deck's kid in his chair: no business with him any more)
        if (BUSINESS.test(p.id) || (RIVAL.test(p.id) && !p.washBy) || (p.bubble && !p.washBy)) return true;
        if (p.blocking !== undefined) return !!p.blocking;
        if (p.inWay !== undefined) return !!p.inWay;
        return !!p.touch && !p.aside && !p.busy;
    }

    // The washed props standing on a floor, each [its middle, its foot, its level, whether it stands outside the ship's
    // side], and the guest cabins' background doors (35%): listed once. (Outside: the balconies' furniture stands on the
    // same floor lines as the decks inside, a few px from deck 8's atrium: by its depth, the outside's.)
    floorProps() {
        if (!this.props) {
            this.props = []; this.cabinDoors = [];
            for (const o of this.find(o => o.texture.key === 'shipart' && /-(bg|w20|lt|w8|w6)$/.test(o.frame.name))) {
                const b = o.getBounds(), name = o.frame.name;
                if (/^door-cabin/.test(name)) this.cabinDoors.push([b.centerX, b.bottom]);
                else if (!/^(door|railing)/.test(name)) this.props.push([b.centerX, b.bottom, SUFFIX[Object.keys(SUFFIX).find(k => name.endsWith(k))], o.depth >= this.s.DEPTH.exterior]);
            }
        }
        return this.props;
    }

    // How far a figure is washed where they stand, and toward what: { x, k, wall }, kept until they have walked on.
    figureLevel(p) {
        const c = p.washAt;
        if (c && Math.abs(c.x - p.x) < 48) return c;
        // (A level of their own, `wash` on their line: deck 8's lady with the bags at 20%, the atrium's 35% too much on her,
        // the user, 2026-12-09.)
        if (p.washOwn !== undefined) return (p.washAt = { x: p.x, k: p.washOwn, wall: WALL });
        const s = this.s, L = this.levels;
        let k, wall = WALL;
        if (p.route !== 'inside' && p.route !== 'promenade') {
            const key = p.route === 'cabin' ? 'cabin-8206' : p.route === 'linen' ? 'linen-room' : p.route === 'chapel' ? 'chapel-room' : `room-${p.route}`;
            k = ROOM_WASH;
            if (s.textures.exists(key)) wall = this.wallOf(key);
        } else {
            const by = (a, b) => Math.abs(a[0] - p.x) - Math.abs(b[0] - p.x);
            const out = p.route === 'promenade';
            const prop = this.floorProps().filter(q => q[3] === out && Math.abs(q[1] - p.y) < 10 && Math.abs(q[0] - p.x) < 96).sort(by)[0];
            const deck = Math.round(s.deckAt(p.y - 2));
            const place = L?.places.find(([d, a, b]) => d === deck && p.x >= a && p.x < b);
            if (place && place[3] === 0) k = 0;                                 // (a place in its props' own colours)
            else if (prop) k = prop[2];
            else if (this.cabinDoors.some(q => Math.abs(q[1] - p.y) < 10 && Math.abs(q[0] - p.x) < 200)) k = SUFFIX['-bg'];
            else if (!L) k = 0.2;
            else if (p.route === 'promenade' && deck >= 8) k = L.balconies / 100;
            else k = (place ? place[3] : (L.decks[deck] ?? L.default)) / 100;
        }
        return (p.washAt = { x: p.x, k, wall });
    }

    // A mover's own picture washed as a figure out of her way is (deck 10's bedmaker with her sheet folded, 10F, the user,
    // 2026-12-12: "When the lady is passable, she should be washed out a little bit"): `k` from 0 to 1 of the place's
    // own level (`figureLevel` where it stands: the props' there), eased by the mover; the copy over it as a figure's.
    restPicture(o, k, x, y) {
        let r = this.rest.get(o);
        if (!r) {
            if (!k || !o?.scene) return;
            this.rest.set(o, r = { over: this.copy(o, WALL), k: 0, wall: WALL, figure: true });
        }
        const lv = this.figureLevel(o.hlLevel ??= { x, y, route: 'inside' });
        r.k = k * lv.k;
        if (r.over.depth !== o.depth + 0.0005) r.over.setDepth(o.depth + 0.0005);
    }

    // Each figure's pictures (themselves, what goes along with them, the waiter's own picture at a table) and their
    // wash, eased to where it should be.
    restPeople(delta) {
        const P = this.s.world?.people;
        if (!P) return;
        for (const p of P.list) {
            if (!p.on || !p.sprite?.scene) continue;
            // (`washBy`: a part of the place's wash someone takes while out of her way, set by their mover: deck 6's rail
            // couple turned out to us, 0.6, the user's choice, 2026-12-03.)
            const lv = this.figureLevel(p), want = this.peopleOff || this.inHerWay(p) ? 0 : lv.k * (p.eating ? EATING_WASH : p.washBy ?? 1);
            if (!want && !p.washed) continue;
            const step = lv.k * delta / PEOPLE_EASE;
            p.washK = p.washed ? (p.washK < want ? Math.min(want, p.washK + step) : Math.max(want, p.washK - step)) : want;
            p.washed = true;
            for (const o of [...p.items, p.serveSprite, p.eatImg]) {
                if (!o?.scene || !o.texture || o.type === 'Graphics') continue;
                let r = this.rest.get(o);
                if (!r) this.rest.set(o, r = { over: this.copy(o, lv.wall), k: 0, wall: lv.wall, figure: true });
                if (r.wall !== lv.wall) r.over.setTint(r.wall = lv.wall);
                r.k = p.washK;
                if (r.over.depth !== o.depth + 0.0005) r.over.setDepth(o.depth + 0.0005);
            }
        }
    }

    // The washes at rest follow their doors (a door opened, shut, slid, shown or hidden); one pulsing is the pulse's.
    // A picture taken away (a book picked up) takes its wash with it.
    restSync() {
        for (const [o, r] of this.rest) {
            const c = r.over;
            if (!o.scene) { if (c.scene) c.destroy(); this.rest.delete(o); continue; }
            if (!c.scene) continue;
            if (c.texture.key !== o.texture.key || c.frame.name !== o.frame.name) c.setTexture(o.texture.key, o.frame.name);
            c.setPosition(o.x, o.y).setOrigin(o.originX, o.originY).setFlip(o.flipX, o.flipY).setScale(o.scaleX, o.scaleY);
            sameCut(o, c);
            const g = o.hlOver;
            c.setVisible((g ? g.visible : o.visible) && !this.restOff);
            if (!r.pulsing) c.setAlpha(r.k * (g ? g.alpha : o.alpha));
        }
        for (const r of this.restBox.values()) {
            if (!r.over.scene) continue;
            r.over.setVisible(r.o.visible && !this.restOff);
            if (!r.pulsing) r.over.setAlpha(r.k * r.o.alpha);
        }
    }

    // Every picture of the scene that passes `test` (in layers too).
    find(test) {
        const out = [];
        const walk = list => { for (const o of list) { if (o.list && o.type !== 'Text') walk(o.list); else if (o.texture && o.frame && !o.hlCopy && test(o)) out.push(o); } };
        walk(this.s.children.list);
        return out;
    }

    // A map piece by its name (any wash), at a thing's place: the nearest whose foot is on its floor.
    piece(name, x, y, reach) {
        const base = n => String(n).replace(/-(bg|w20|lt)$/, '');
        return this.find(o => o.visible && (o.texture.key === name || (o.texture.key === 'shipart' && base(o.frame.name) === name)))
            .filter(o => { const b = o.getBounds(); return b.right > x - reach && b.left < x + reach && b.bottom > y - 12 && b.top < y + 4; })
            .sort((a, b) => Math.abs(a.getBounds().centerX - x) - Math.abs(b.getBounds().centerX - x))[0] ?? null;
    }

    // A side-on door across the deck is drawn in code: copied once into a picture of its own to be washed as one.
    shutPicture(b) {
        const g = b.shut;
        if (g.type !== 'Graphics') return g;
        const key = `hl-shut:${b.id}`;
        const x0 = b.x - 10, y0 = b.floor - 110;
        if (!this.s.textures.exists(key)) {
            const dt = this.s.textures.addDynamicTexture(key, 20, 110);
            dt.draw(g, -x0, -y0);
            dt.render();
        }
        b.shutPic ??= this.s.make.image({ x: x0, y: y0, key, add: false }).setOrigin(0).setVisible(false);
        b.shutPic.depth = g.depth;
        b.shutPic.hlOver = g;          // (drawn over the Graphics itself, which stays)
        return b.shutPic;
    }

    // --- How far it washes, and toward what -----------------------------------------------------------------
    wallOf(key) {
        if (ROOM_WALLS[key] !== undefined) return ROOM_WALLS[key];
        if (this.walls[key] !== undefined) return this.walls[key];
        // (A room of tools/draw_rooms.py: its wall is the commonest colour along its row 12, under the ceiling.)
        const tex = this.s.textures.get(key), w = tex.source[0].width, count = {};
        for (let x = 0; x < w; x++) {
            const c = this.s.textures.getPixel(x, 12, key);
            if (c && c.alpha) { const v = (c.red << 16) | (c.green << 8) | c.blue; count[v] = (count[v] ?? 0) + 1; }
        }
        const best = Object.entries(count).sort((a, b) => b[1] - a[1])[0];
        return (this.walls[key] = best ? Number(best[0]) : WALL);
    }

    // The level of the props round a thing (the user: "to the level of muteness of props that surround it"): the
    // nearest washed map piece on its floor within 96 px; with none, its place's (tools/wash_levels.py's table:
    // the balconies', a place's, the deck's).
    placeLevel(x, y) {
        const s = this.s, L = this.levels;
        if (s.route !== 'inside' && s.route !== 'promenade') return ROOM_WASH;
        const near = this.find(o => o.visible && o.texture.key === 'shipart' && /-(bg|w20|lt)$/.test(o.frame.name)
            && !/^(door|railing)/.test(o.frame.name))
            .map(o => [o, o.getBounds()]).filter(([, b]) => Math.abs(b.bottom - y) < 10 && Math.abs(b.centerX - x) < 96)
            .sort((a, b) => Math.abs(a[1].centerX - x) - Math.abs(b[1].centerX - x))[0];
        if (near) return SUFFIX[Object.keys(SUFFIX).find(k => near[0].frame.name.endsWith(k))];
        if (!L) return 0.2;
        const deck = Math.round(s.deckAt(y - 2));
        if (s.route === 'promenade' && deck >= 8) return L.balconies / 100;
        const place = L.places.find(([d, a, b]) => d === deck && x >= a && x < b);
        return (place ? place[3] : (L.decks[deck] ?? L.default)) / 100;
    }

    // A deck's own wash level (the map's `washLevels`), whatever its places say.
    deckLevel(y) {
        const L = this.levels;
        if (!L) return 0.2;
        return (L.decks[Math.round(this.s.deckAt(y - 2))] ?? L.default) / 100;
    }

    roomKey() {
        const s = this.s, r = s.route;
        if (r === 'cabin') return 'cabin-8206';
        if (r === 'linen') return 'linen-room';
        if (r === 'chapel') return 'chapel-room';
        return `room-${r}`;
    }

    // --- The pulse --------------------------------------------------------------------------------------------
    start(tg, time) {
        const s = this.s, parts = [];
        // What she picks up: no pulse, a glint (its wash at rest, a book's, eased off while she is there).
        const glint = !!tg.thing?.pick || tg.key.startsWith('card:');
        for (const pic of this.parts(tg)) {
            const o = pic.obj;
            const rest = pic.box ? this.restBox.get(`${o.texture.key}:${pic.box.join(',')}`) : this.rest.get(o);
            if (rest) {
                // Washed at rest (a door, a book): its own wash is what pulses.
                rest.pulsing = true;
                parts.push({ o, over: rest.over, mode: 'rest', k: rest.k, kRest: rest.k, rest, box: pic.box, pic, wash: rest.over.tintTopLeft });
                continue;
            }
            if (glint) { parts.push({ o, over: null, mode: 'still', k: 0, kRest: 0, box: null, pic }); continue; }
            const suffix = Object.keys(SUFFIX).find(x => String(o.frame.name).endsWith(x));
            const inRoom = s.route !== 'inside' && s.route !== 'promenade';
            let mode, k, wash, frame = null;
            if (pic.box && !pic.full) {
                // Washed into a room's picture: its full colours worked back out of the wash, shown over it.
                mode = 'unwash'; k = ROOM_WASH; wash = this.wallOf(pic.room);
            } else if (suffix && s.textures.get(o.texture.key).has(o.frame.name.slice(0, -suffix.length))) {
                // A muted map piece: its full twin, the wash over it at rest.
                mode = 'muted'; k = SUFFIX[suffix]; wash = WALL; frame = o.frame.name;
                o.setFrame(frame.slice(0, -suffix.length));
            } else {
                mode = 'full'; wash = pic.box || inRoom ? this.wallOf(pic.room ?? this.roomKey()) : WALL;
                k = pic.depth ?? (pic.box || inRoom ? ROOM_WASH : this.placeLevel(o.x, s.player.y));
                // (A place in its props' own colours, wash 0: its deck's own level. Only where a thing's pixels cannot
                // be read, since 2026-12-09: the depth is the thing's own, `even`.)
                if (!k) k = this.deckLevel(s.player.y);
            }
            const over = pic.box ? this.boxPicture(o, pic, mode, k, wash) : this.copy(o, wash);
            parts.push({ o, over, mode, k, kRest: mode === 'muted' ? k : 0, frame, box: pic.box, pic, wash });
        }
        const e = { parts, p: 0, in: 0, t: 0, since: time };
        if (glint) e.glint = this.glintMake(parts);
        else this.even(parts);
        return e;
    }

    // --- The pulse's depth: the thing's own -----------------------------------------------------------------------
    // A picture's pixels (a box of it, for a thing drawn into a room's picture), read through a canvas; a door drawn in
    // code (`shutPicture`) by its commands drawn again into one. Null where they cannot be read.
    pixels(o, box) {
        try {
            const f = o.frame;
            let img = f.source.image, x = f.cutX, y = f.cutY, w = f.cutWidth, h = f.cutHeight;
            if (o.hlOver?.type === 'Graphics') {
                const key = `hl-px:${o.texture.key}`;
                if (!this.s.textures.exists(key)) {
                    const g = this.s.make.graphics({ add: false });
                    g.translateCanvas(-o.x, -o.y);
                    for (const c of o.hlOver.commandBuffer) g.commandBuffer.push(c);
                    g.generateTexture(key, o.width, o.height);
                    g.destroy();
                }
                img = this.s.textures.get(key).getSourceImage(); x = y = 0;
            }
            if (box) { x += box[0]; y += box[1]; w = box[2]; h = box[3]; }
            const c = document.createElement('canvas');
            c.width = w; c.height = h;
            const ctx = c.getContext('2d', { willReadFrequently: true });
            ctx.drawImage(img, x, y, w, h, 0, 0, w, h);
            return { d: ctx.getImageData(0, 0, w, h).data, w, h };
        } catch (err) {
            return null;
        }
    }

    // How far a part's colours stand from its wash's colour (`dw`) and from that colour's shade (`ds`), as a mean CIE
    // Lab distance over its `n` px; for a thing washed into a room's picture, `dw` from its washed colours to its
    // own. Measured once for a picture.
    spread(part) {
        const { o, box, mode, wash } = part;
        const key = `${o.texture.key}|${o.frame.name}|${box ? box.join(',') : ''}|${mode}|${wash}`;
        if (this.spreads[key] !== undefined) return this.spreads[key];
        const base = this.pixels(o, box), cut = box ? this.pixels(part.over, null) : null;
        let out = null;
        if (base && (!box || cut)) {
            const W = lab(...rgbOf(wash)), S = lab(...rgbOf(shadeOf(wash))), d = base.d, m = (cut ?? base).d;
            const far = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
            let n = 0, dw = 0, ds = 0;
            for (let i = 0; i < d.length; i += 4) {
                if (m[i + 3] < 128) continue;
                n++;
                // (A glass door's see-through panes stand for the sea and sky seen through them, `GLASS`.)
                const p = d[i + 3] < 128 ? lab(...GLASS) : lab(d[i], d[i + 1], d[i + 2]);
                if (mode === 'unwash') dw += far(p, lab(m[i], m[i + 1], m[i + 2]));
                else { dw += far(p, W); ds += far(p, S); }
            }
            if (n) out = { n, dw: dw / n, ds: ds / n };
        }
        return (this.spreads[key] = out);
    }

    // Each part's depth (`kp`): the same move of colour for every thing, `EVEN`. Where a picture cannot be read, the
    // place's level as it was.
    even(parts) {
        const sp = parts.map(part => this.spread(part));
        if (!parts.length || sp.some(v => !v)) { for (const part of parts) part.kp = part.k; return; }
        const n = sp.reduce((a, v) => a + v.n, 0), dw = sp.reduce((a, v) => a + v.dw * v.n, 0) / n, ds = sp.reduce((a, v) => a + v.ds * v.n, 0) / n;
        const size = Math.max(0, Math.min(1, (Math.log(n) - Math.log(EVEN.from)) / (Math.log(EVEN.to) - Math.log(EVEN.from))));
        const T = EVEN.small - (EVEN.small - EVEN.big) * size;
        if (parts[0].mode === 'unwash') { for (const part of parts) part.kp = Math.min(1, T / Math.max(dw, 0.01)); return; }
        let kp = T / Math.max(dw, 0.01), shade = false;
        if (kp > EVEN.pale) { kp = Math.min(EVEN.most, T / Math.max(ds, 0.01)); shade = true; }
        for (const part of parts) {
            part.kp = kp;
            if (!shade) continue;
            // Too pale for a wash toward the wall to show: toward the wall's shade. A full-colour thing's own copy is
            // filled with it; a thing that rests washed keeps its wash for its rest (`restOver`) and gets a copy more.
            const col = shadeOf(part.wash);
            part.shade = true;
            if (part.mode === 'full') part.over.setTint(col).setTintMode(Phaser.TintModes.FILL);
            else {
                part.restOver = part.over;
                part.over = part.box ? this.boxPicture(part.o, part.pic, 'full', kp, col) : this.copy(part.o, col);
            }
        }
    }

    // --- The glint over what she picks up -------------------------------------------------------------------------
    // The thing's own pixels, all its pictures as one, and a picture of that size over it for the band (drawn again
    // each frame the band is on it: `glintDraw`). Null where its pixels cannot be read.
    glintMake(parts) {
        const s = this.s, cells = [];
        for (const part of parts) {
            const o = part.o, f = o.frame, px = this.pixels(o, null);
            if (!px || o.scaleX !== 1 || o.scaleY !== 1) return null;
            const tl = o.getTopLeft();
            cells.push({ x: Math.round(tl.x + (o.flipX ? f.realWidth - f.x - px.w : f.x)), y: Math.round(tl.y + f.y), w: px.w, h: px.h, d: px.d, flip: o.flipX });
        }
        if (!cells.length) return null;
        const x0 = Math.min(...cells.map(c => c.x)), y0 = Math.min(...cells.map(c => c.y));
        const w = Math.max(...cells.map(c => c.x + c.w)) - x0, h = Math.max(...cells.map(c => c.y + c.h)) - y0, mask = new Uint8Array(w * h);
        for (const c of cells) for (let y = 0; y < c.h; y++) for (let x = 0; x < c.w; x++) {
            if (c.d[(y * c.w + x) * 4 + 3] > 127) mask[(y + c.y - y0) * w + (c.flip ? c.w - 1 - x : x) + c.x - x0] = 1;
        }
        const o = parts[0].o, tl = o.getTopLeft(), key = `hl-glint:${++this.serial}`, tex = s.textures.createCanvas(key, w, h), ctx = tex.getContext();
        const im = s.add.image(x0, y0, key).setOrigin(0).setAlpha(0);
        im.hlCopy = true;
        this.place(o, im);
        im.setDepth(Math.max(...parts.map(part => part.o.depth)) + 0.0007);
        return { im, tex, ctx, key, img: ctx.createImageData(w, h), w, h, mask, dx: x0 - Math.round(tl.x), dy: y0 - Math.round(tl.y), on: false };
    }

    glintDraw(e) {
        const g = e.glint, o = e.parts[0].o;
        if (!g || !o.scene || !g.im.scene) return;
        const tl = o.getTopLeft(), into = (e.t - GLINT.first) % GLINT.every, on = e.t >= GLINT.first && into < GLINT.sweep;
        g.im.setPosition(Math.round(tl.x) + g.dx, Math.round(tl.y) + g.dy).setVisible(o.visible).setAlpha(e.in * o.alpha);
        if (!on && !g.on) return;
        const d = g.img.data, { w, h, mask } = g;
        d.fill(0);
        if (on) {
            // (The band's place along the thing's foot, from before its left end to past its right one.)
            const c = -h * 0.5 - 4 + (w + h * 0.5 + 8) * (into / GLINT.sweep);
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const m = y * w + x;
                if (!mask[m]) continue;
                const q = x - (h - 1 - y) * 0.5 - c, a = Math.abs(q);
                const [col, al] = a < 1.5 ? [GLINT.light, 0.82] : a < 2.5 ? [GLINT.light, 0.4] : q < 0 && a < 3.5 ? [GLINT.shadow, 0.22] : [null, 0];
                if (col) { d[m * 4] = col[0]; d[m * 4 + 1] = col[1]; d[m * 4 + 2] = col[2]; d[m * 4 + 3] = Math.round(al * 255); }
            }
        }
        g.ctx.putImageData(g.img, 0, 0);
        g.tex.refresh();
        g.on = on;
    }

    // A copy of a picture filled with `wash`, laid just over it (in its layer, if it has one).
    copy(o, wash) {
        const s = this.s;
        const c = s.add.image(o.x, o.y, o.texture.key, o.frame.name).setTint(wash).setTintMode(Phaser.TintModes.FILL).setAlpha(0);
        c.hlCopy = true;                    // (not a piece of the map: `find` and the tests skip it)
        this.place(o.hlOver ?? o, c);
        return c;
    }

    // A thing drawn into a room's picture, as a picture of its own: the box cut out, the wall round the thing taken
    // away (the colours along the box's top and sides, flooded in from there: the user saw the whole box pulse as a
    // pale frame), and for a thing washed with the room its colours worked back out (c = (m - k w) / (1 - k)).
    // A full thing's copy is filled with the wall's colour, as `copy`; an unwashed one is laid over it as it is.
    // (A thing given by its shapes, `keep` and `cut` in the picture's px, is cut by them instead of by the wall.)
    boxPicture(o, pic, mode, k, wash) {
        const box = pic.box;
        const s = this.s, key = `hl-box:${o.texture.key}:${box.join(',')}:${mode}`;
        if (!s.textures.exists(key)) {
            const [bx, by, bw, bh] = box, f = o.frame;
            const tex = s.textures.createCanvas(key, bw, bh), ctx = tex.getContext();
            ctx.drawImage(f.source.image, f.cutX + bx, f.cutY + by, bw, bh, 0, 0, bw, bh);
            const img = ctx.getImageData(0, 0, bw, bh), d = img.data;
            const at = (x, y) => (y * bw + x) * 4, rgb = i => (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];
            const ring = [];
            for (let x = 0; x < bw; x++) ring.push([x, 0]);
            for (let y = 0; y < bh - 1; y++) ring.push([0, y], [bw - 1, y]);       // (not the foot: it stands there)
            const wall = new Set(ring.map(([x, y]) => rgb(at(x, y))));
            const out = new Uint8Array(bw * bh), todo = pic.keep ? [] : [...ring];
            if (pic.keep) {
                const inside = (rects, x, y) => (rects ?? []).some(([x0, y0, x1, y1]) => x >= x0 && x <= x1 && y >= y0 && y <= y1);
                for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) {
                    const X = bx + x, Y = by + y;
                    if (!inside(pic.keep, X, Y) || inside(pic.cut, X, Y)) out[y * bw + x] = 1;
                }
            }
            while (todo.length) {
                const [x, y] = todo.pop();
                if (x < 0 || y < 0 || x >= bw || y >= bh || out[y * bw + x] || !wall.has(rgb(at(x, y)))) continue;
                out[y * bw + x] = 1;
                todo.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
            }
            const W = [(wash >> 16) & 255, (wash >> 8) & 255, wash & 255];
            for (let n = 0; n < bw * bh; n++) {
                const i = n * 4;
                if (out[n]) { d[i + 3] = 0; continue; }
                // (A shape's see-through px, a balcony door's glass: filled, so that the door pulses whole. Its colour is
                // the wash's, `setTint`; `spread` leaves them out of the thing's own colours.)
                if (pic.keep && !d[i + 3] && mode !== 'unwash') { d[i] = d[i + 1] = d[i + 2] = d[i + 3] = 255; continue; }
                if (mode === 'unwash' && d[i + 3]) {
                    for (let j = 0; j < 3; j++) d[i + j] = Math.max(0, Math.min(255, Math.round((d[i + j] - k * W[j]) / (1 - k))));
                }
            }
            ctx.putImageData(img, 0, 0);
            tex.refresh();
        }
        const tl = o.getTopLeft();
        const c = s.add.image(tl.x + box[0], tl.y + box[1], key).setOrigin(0).setAlpha(0);
        if (mode !== 'unwash') c.setTint(wash).setTintMode(Phaser.TintModes.FILL);
        c.hlCopy = true;
        this.place(o, c);
        return c;
    }

    place(o, c) {
        const L = o.displayList;
        c.setScrollFactor(o.scrollFactorX, o.scrollFactorY);
        if (L && L.list && L !== this.s.children) {
            L.add(c);
            Phaser.Utils.Array.MoveAbove(L.list, c, o);
        }
        c.setDepth(o.depth + 0.0005);
    }

    end(e) {
        for (const part of e.parts) {
            if (part.rest) part.rest.pulsing = false;                  // (its wash at rest stays, as `restSync` keeps it)
            if (part.frame && part.o.scene) part.o.setFrame(part.frame);
            for (const c of [part.over, part.restOver]) if (c && c !== part.rest?.over) c.destroy();
        }
        if (e.glint) { e.glint.im.destroy(); this.s.textures.remove(e.glint.key); }
    }

    update(time, delta) {
        if (!this.restDone && this.s.world && this.s.rooms?.length) this.restDoors();
        if (this.restDone) { this.restBooks(); this.restPeople(delta); }
        this.restSync();
        const tg = this.target();
        let key = tg?.key ?? null;
        // The pulse stops the moment E acts on the thing (the user, 2026-11-25: "the pulse has to stop as soon as we
        // activate an interaction with E"): gone at once, not settled, and not again while she stays at it; it comes back
        // once she is free and at something else, or leaves and comes back.
        const s = this.s;
        if (s.controls?.state?.activatePressed && this.last) {
            this.used = this.last;
            const e = this.on.get(this.last);
            if (e) { this.end(e); this.on.delete(this.last); }
        }
        const free = s.mode === 'play' && !s.script && !s.viewing && !s.intro;
        if (this.used && free && key !== this.used) this.used = null;
        if (key && key === this.used) key = null;
        this.last = key;
        if (key && !this.on.has(key)) this.on.set(key, this.start(tg, time));
        for (const [k, e] of this.on) {
            // Its look comes on as she arrives (`in`, 0 to 1) and goes as she leaves; back in reach while it goes, it
            // comes on again from where it is. The pulse's clock (`t`) runs only while she is there.
            if (k === key) {
                e.leaving = false;
                e.in = Math.min(1, e.in + delta / EASE);
                e.t += delta;
            } else {
                e.leaving = true;
                e.in = Math.max(0, e.in - delta / SETTLE);
                if (e.in === 0) { this.end(e); this.on.delete(k); continue; }
            }
            e.p = (1 - Math.cos(2 * Math.PI * e.t / PERIOD)) / 2;
            for (const part of e.parts) {
                const o = part.o;
                if (!o.scene) continue;                      // (taken away meanwhile: a pickup picked up)
                // A thing that rests washed starts from its wash (the pulse's far end) and comes up to its full
                // colours; a full-colour one starts as it is. What rests washed and does not pulse (a book) only
                // comes up. `held`: its wash at rest, easing off; `pulse`: the pulse's own.
                const far = part.mode === 'rest' || part.mode === 'muted' ? 1 - e.p : e.p;
                const pulse = e.glint || !part.over ? 0 : (part.kp ?? 0) * far * e.in, held = part.kRest * (1 - e.in);
                const vis = o.hlOver ? o.hlOver.visible : o.visible, al = o.hlOver ? 1 : o.alpha;
                for (const c of [part.over, part.restOver]) {
                    if (!c?.scene) continue;
                    if (!part.box) {
                        c.setTexture(o.texture.key, o.frame.name).setPosition(o.x, o.y).setOrigin(o.originX, o.originY)
                            .setFlip(o.flipX, o.flipY).setScale(o.scaleX, o.scaleY);
                        sameCut(o, c);
                    }
                    c.setVisible(vis).setAlpha((c === part.restOver ? held : part.restOver ? pulse : held + pulse) * al);
                }
            }
            if (e.glint) this.glintDraw(e);
        }
    }

    // For the tests: what pulses now.
    state() {
        // (`k`: the pulse's depth; `rest`: the wash it rests at; `shade`: toward the wall's shade; `band`: the glint's
        // band is on the thing now.)
        return [...this.on].map(([key, e]) => ({ key, p: e.p, in: e.in, leaving: !!e.leaving, glint: !!e.glint, band: !!e.glint?.on,
            parts: e.parts.map(x => ({ mode: x.mode, k: x.kp ?? 0, rest: x.kRest, shade: !!x.shade, frame: x.o.frame.name,
                alpha: x.over?.alpha ?? 0, restAlpha: x.restOver?.alpha ?? null })) }));
    }
}
