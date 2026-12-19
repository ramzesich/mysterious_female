// The plan's world (GAME_DESIGN.md §6.1, docs/population.md): what tools/population.py puts on the
// ship, read from maps/world.json: the rooms behind doors, the outside route (the promenade, the
// boat walkway, the balconies), the funnel's top, the duct, and every thing in place: checkpoints,
// tangerines, pickups, Bumbot's beats, switches, carts to push. The ship scene asks it what is at
// her feet (E, ladders, the posts she climbs) and tells it what has happened (flags).

import { PLAYER, CRATE, SWIM, CRY, MISHAPS, BED_JOY, VIEW, HINT, BOOKS, DESK_THINGS, BED_THINGS, SHAFT, POOL, LADDER, COUPLE, SECRETS, PICTURES, COCKTAILS, HANDOVER, TOWELS } from '../config.js';
import { parseLock } from '../progression.js';
import { writeSave } from '../save.js';
import { sfx } from '../sfx.js';
import { LoadBar } from '../loadbar.js';
import { rumble, rumbleNow } from '../rumble.js';
import { People } from './people.js';
import { Carry, LOADS } from './carry.js';
import { Story } from './story.js';
import { Library, BOOK_ACCENTS, BOOK_STOPS } from './library.js';
import { Robot, Gull, OwlGull, SwingLight, Mop, Popcorn, Balloons, GalleryPainting, Darter, TowelStack, Sprinkler, GarmentRail, Sparker, LampSparker, Blaster, Hurry, SwingDoor, DndDoor, Roller, Fetcher, Skimmer, Breakfast, Rounds, Lookout, Duster, Hose, Reader } from './movers.js';
import { Jackpot } from './jackpot.js';
import { ChipMachine } from './chips.js';
import { CrateBreak } from './crate.js';
import { CatPhoto } from './catphoto.js';
import { LampBar } from './lampbar.js';
import { WetPatch, FoodGulls, Queue, Trays } from './hazards.js';
import { VikingRound } from './viking.js';
import { Cocktails } from './cocktails.js';
import { Fitter } from './fitter.js';
import { Florist } from './florist.js';
import { VrGirl } from './vrgirl.js';
import { Polisher } from './polisher.js';
import { Bedsheet } from './bedsheet.js';
import { StuckSofa } from './sofa.js';
import { Carpenter } from './carpenter.js';
import { Buffet, Diner } from './buffet.js';
import { Washie } from './washie.js';
import { StairFan } from './stairfan.js';
import { SportsBar } from './sportsbar.js';
import { BarWaitress } from './barwaitress.js';
import { Reader11 } from './reader11.js';
import { HatPair } from './hatpair.js';
import { Sneezer } from './sneezer.js';
import { WrongColour } from './wrongcolour.js';
import { Filmer } from './filmer.js';
import { Birdwatcher } from './birdwatcher.js';
import { TaiChi } from './taichi.js';
import { Fan } from './fan.js';
import { Violinist } from './violinist.js';
import { Flamingo } from './flamingo.js';
import { Guest } from './guest.js';
import { DomeMan } from './domeman.js';
import { CapOfficer } from './capofficer.js';
import { HideGirl } from './hidegirl.js';
import { Shuttle } from './goggles.js';
import { CapeKid } from './capekid.js';
import { Scooter } from './scooter.js';
import { Golfer } from './golfer.js';
import { Measurer } from './officer.js';
import { Waltz } from './waltz.js';
import { TowelWar } from './towelwar.js';
import { PaperPlanes } from './planes.js';
import { ClawMachine } from './claw.js';
import { TechRound } from './tech.js';
import { Sleeper } from './sleeper.js';
import { DoorJet } from './doorjet.js';
import { Cork } from './cork.js';
import { Blender } from './blender.js';
import { CardSharp } from './cards.js';
import { Entourage } from './entourage.js';
import { Tarp } from './tarp.js';
import { Conga } from './conga.js';
import { Choir } from './choir.js';
import { Dolly } from './dolly.js';
import { Perfume } from './perfume.js';
import { Hammock } from './hammock.js';
import { ShaftWind } from './shaftwind.js';
import { Bliss } from './bliss.js';
import { Spinnaker } from './spinnaker.js';
import { roomPicture } from './roompicture.js';
import { stairHalls } from './halls.js';
import { Twist } from './twist.js';
import { ElasticBand } from './band.js';
import { Barbell } from './barbell.js';
import { PillowSiege } from './splash.js';
import { sign, SIGN_LOOKS } from '../signs.js';
import { binocularView } from './binoculars.js';
import { t } from '../lang.js';

export const OUTSIDE = 'promenade';     // the outside route (deck 6's promenade came first)
const ROOM = { height: 128, stop: 20 };
// Things handed over from a `give` clip's fist (`handOver`): her husband's arm held out across his table from its third
// frame, his fist 15 to 20 px ahead of his middle and 29 to 36 px up (assets/source/people/husband/give/2.png-4.png).
const GIVE_HANDS = { husband: { from: 2, at: [13, 39], out: 650 } };
const OK = { ok: true };
// A close-up shown at another scale than 2 (its frame in the close-ups' atlas): Bumbot's cat sticks (the snack, 3), the
// pro redraw at its own 124 x 251, at 1x (the user, 2026-12-02: D of four, "Looks good to me", seen in the game); her
// Casio clock (10, `bookmark` by name), the pro redraw at its own 262 x 253 (the user's 5).
const CLOSEUP_SCALE = { snack: 1, bookmark: 1 };
const approach = (value, target, step) => value < target ? Math.min(value + step, target) : Math.max(value - step, target);
// The knitting lady in her armchair: the chair was drawn round her own seated pose (its picture's
// left edge 16 px behind her middle, its foot on her floor), so she sits in it exactly.
const KNIT_SIT = { dx: 16, up: 0 };

// How a bare room looks until it is drawn (tools/draw_rooms.py): wall, skirting, floor.
const LOOKS = {
    laundry: [0xdfe8e2, 0x9babb2, 0x92a984], store: [0xc9c2b0, 0x7f708a, 0x8e98a3], crewcabin: [0xe6dcc8, 0xab947a, 0x4d65b4],
    pantry: [0xd9dee0, 0x9babb2, 0x8e98a3], galley: [0xeef2f2, 0x9babb2, 0xc7dcd0], nook: [0x6e4a3a, 0x45293f, 0xae2334],
    dressing: [0xe8c4c0, 0xab6f7a, 0x7f708a], lighting: [0x2e222f, 0x45293f, 0x3e3546], lifeboat: [0xf28c28, 0xcd683d, 0x9babb2],
    cabin: [0xefe6d2, 0xd8b29a, 0x4d65b4], balcabin: [0xefe6d2, 0xd8b29a, 0x4d65b4], adjoin: [0xefe6d2, 0xd8b29a, 0x4d65b4],
    coldroom: [0xcfeaf5, 0x8fd3ff, 0x9babb2],
};
// A checkpoint over a crew trunk's door (deck 9's arrival, plan-the-rest §7e): its lamp above the door's ▲/▼ lamps.
const TRUNK_LAMP_RISE = 92;
const START_CHECKPOINT = 'cp_crew';     // her crew cabin's door on deck 3 (the user, 2026-11-14; it was the gangway's)
const DOOR_ART = { crew: 'door-crew', cabin: 'door-cabin', open: 'door-cabin-ajar', hatch: 'door-watertight', restroom: 'door-restroom' };
// The lifeboat's roof hatch (tools/build_hatch.py): its two pieces' top lefts from the walkway's floor under the hatch's
// middle (the boat's column 112, where E takes her in; the back at its column 91 and row 26, the lip at 90 and 37, the
// floor at its row 120).
const HATCH_PIECE = { back: { x: 91 - 112, y: 26 - 120 }, front: { x: 90 - 112, y: 37 - 120 } };
// The middle of its dark opening (the boat's rows 28 to 36), from the same point: where its glow comes from.
const HATCH_GLOW = { x: 2, y: 32 - 120 };
// Its ladder inside (tools/draw_rooms.py's): where she is put on it coming in (her head in the hatch), and how far she climbs
// it going out, until she is through the hatch and out of the picture.
const ROOF_LADDER = { start: 62, out: 128 };

// A gull's beak in each of its frames (the things atlas, px from the frame's top left): its tip's column
// and its row, for a tangerine carried in it (`inBeak`).
const GULL_BEAKS = { 'gull-up': [29, 16.5], 'gull-down': [27, 5.5], 'gull-perched': [19, 2] };

export class World {
    constructor(scene) {
        this.scene = scene;
        this.data = scene.cache.json.get('world');
        this.roofY = this.data.funnel.foot[1];
        this.carry = null;          // what she has in her hands (a tray: §6.1.2), from step 1
        this.things = [];           // everything placed: { id, x, y, route, needs, items, interact, done }
        this.pushables = [];
        this.low = [];              // things she must crawl under: { route, x0, x1, y }
        this.lows = [];             // and what stands over each: its zone, its picture
        this.pending = [];          // tangerines that appear on a flag
        this.solids = [];           // things to hop: standing carts
        this.breakables = [];       // things the dash goes through: stacked luggage, crates
        this.people = new People(this);
        this.carryBox = new Carry(this);
        this.story = new Story(this);
        this.library = new Library(this);
        this.movers = [];           // the delivery robot, the gulls
        this.winds = [];            // gusts, each over its own stretch (src/world/outside.js)
        this.peek = null;           // a route whose things show from afar (the telescope's view)
        this.built = false;
    }

    get save() { return this.scene.save; }
    get progress() { return this.scene.progress; }

    // Doors on the cabin corridors that take a cabin door's place (rooms, checkpoints).
    doorSpots() {
        const rooms = this.data.rooms.flatMap(r => r.doors.filter(d => d.outRoute === 'inside').map(d => ({ x: d.outX, y: d.outY })));
        // (And the doors that do something by themselves: the one that flies open, "Do Not Disturb";
        // the dog's owner's, open behind her.)
        const own = ['checkpoint', 'swingdoor', 'dnd', 'opendoor', 'dog'];
        const cps = this.data.ents.filter(e => own.includes(e.kind) && e.route === 'inside').map(e => ({ x: e.x, y: e.y }));
        return [...rooms, ...cps];
    }

    // --- Building -----------------------------------------------------------------------------

    build() {
        // ?did=horn,wedding: story flags set from the start, to look at a later state without
        // playing to it (README; for testing).
        const did = new URLSearchParams(location.search).get('did');
        // (With what each flag gives in play, `flagGives`: `did=bb4` is crawling learned too.)
        const setDid = f => {
            if (!f || this.save.flags.includes(f)) return;
            this.save.flags.push(f);
            for (const g of this.data.flagGives?.[f] ?? []) {
                const [type, what] = g.split(':');
                if (type === 'verb') { if (!this.save.verbs.includes(what)) this.save.verbs.push(what); }
                else setDid(what);
            }
        };
        for (const f of (did ?? '').split(',')) setDid(f);
        // ?regions=8: those regions as if she had been in them (README; for testing what waits for one, the Great
        // Outdoors' coffee for region 8: the user, 2026-12-06).
        for (const n of (new URLSearchParams(location.search).get('regions') ?? '').split(',').map(Number)) {
            if (n && !this.save.regions.includes(n)) this.save.regions.push(n);
        }
        // ?tangerines=12: that many in her pocket from the start (README; `infinite` is the ship scene's).
        const purse = Number(new URLSearchParams(location.search).get('tangerines'));
        if (purse > 0 && Number.isInteger(purse) && !this.save.tangerines) this.save.tangerines = purse;
        // ?items=strip: those in her pocket from the start (README; for testing the stage manager's tablets).
        for (const i of (new URLSearchParams(location.search).get('items') ?? '').split(',')) {
            if (i && !this.save.items.includes(i)) this.save.items.push(i);
        }
        // ?books=3,8,11 (or `all`): she starts carrying those books, in that order (README; for testing reading).
        const books = new URLSearchParams(location.search).get('books');
        const list = books === 'all' ? Array.from({ length: BOOKS }, (_, i) => i + 1) : (books ?? '').split(',').map(Number);
        for (const n of list) if (n >= 1 && n <= BOOKS && !this.save.books[n]) this.library.got(n);
        // ?keeps=flag,pick,ball (`desk`: all eight of hers and his, `bed`: Bumbot's eight): those found from the start
        // (README; for testing the desk and the bed seen close).
        const keeps = (new URLSearchParams(location.search).get('keeps') ?? '').split(',')
            .flatMap(k => k === 'desk' ? DESK_THINGS : k === 'bed' ? BED_THINGS : [k]);
        for (const k of keeps) {
            const whose = BED_THINGS.includes(k) ? 'cat' : ['flag', 'plant', 'bookmark', 'pad'].includes(k) ? 'her' : 'him';
            const what = `keep:${whose}:${k}`;
            if ((DESK_THINGS.includes(k) || BED_THINGS.includes(k)) && !this.save.keeps.includes(what)) this.save.keeps.push(what);
        }
        // (`books_all` means every book is back: the shelf full, as in play, the HUD counting fourteen.)
        if (this.save.flags.includes('books_all')) {
            for (let n = 1; n <= BOOKS; n++) {
                this.library.got(n);
                this.save.books[n] = 'returned';
            }
        }
        this.makeTextures();
        this.buildRooms();
        this.buildOutside();
        this.buildFunnel();
        this.buildDuct();
        for (const e of this.data.ents) this.buildEnt(e);
        this.library.build(this.data.library);
        this.buildSpecials();
        this.story.setup();
        this.built = true;
        if (this.progress.has('drain')) this.drainPool(true);
        this.refresh();
    }

    depthFor(route) {
        const D = this.scene.DEPTH;
        return route === 'inside' ? D.props : D.exterior + 0.13;
    }

    add(items) {
        this.scene.worldLayer.add(items);
        return items;
    }

    // Small pictures drawn here until the real ones are made (the steps of docs/build-plan.md).
    makeTextures() {
        const s = this.scene;
        const make = (key, w, h, draw) => {
            if (s.textures.exists(key)) return;
            const g = s.make.graphics({ x: 0, y: 0 }, false);
            draw(g);
            g.generateTexture(key, w, h);
            g.destroy();
        };
        this.carryBox.textures();
        // Region 6: the pool attendant's hut (a checkpoint's door stands in it).
        make('pool-hut', 50, 96, g => {
            g.fillStyle(0x2e222f, 1).fillRect(3, 8, 44, 88);
            g.fillStyle(0xf4f4f4, 1).fillRect(4, 9, 42, 87);
            g.fillStyle(0xc7dcd0, 1).fillRect(4, 9, 3, 87).fillRect(43, 9, 3, 87);
            g.fillStyle(0x2e222f, 1).fillRect(0, 2, 50, 8);
            g.fillStyle(0x4d9be6, 1).fillRect(1, 3, 48, 6);
            for (let x = 1; x < 49; x += 12) g.fillStyle(0xffffff, 1).fillRect(x, 3, 6, 6);
            g.fillStyle(0xe83b3b, 1).fillRect(21, 12, 8, 2).fillRect(24, 9, 2, 8);
        });
        // A book lying in the world (and handed to her), 10 x 13 (the user's A, 2026-12-09): its big cover's colours top to
        // bottom (`BOOK_STOPS`), a book's light on it (the spine's edge darker, a lit crease by it, the cover darker toward
        // the pages, the top row lighter, the foot darker), the outline that colour darker (leaning a little to the game's
        // outline) instead of one dark for every book; the pages' strip the cover's whole height, its ends in shade; the
        // title's line.
        const ch = (c, k) => [16, 8, 0].map(sh => Math.max(0, Math.min(255, Math.round(((c >> sh) & 255) * k))));
        const mix = (a, b, t) => a.map((v, j) => Math.round(v + (b[j] - v) * t));
        const hex = a => (a[0] << 16) | (a[1] << 8) | a[2];
        const COLK = [0, 0.74, 1.06, 1, 1, 0.98, 0.96, 0.9];
        BOOK_STOPS.forEach(([s0, s1, s2], i) => make(`book-${i + 1}`, 10, 13, g => {
            const row = r => r <= 5 ? mix(ch(s0, 1), ch(s1, 1), r / 5) : mix(ch(s1, 1), ch(s2, 1), (r - 5) / 5);   // r: 0..10
            for (let y = 0; y < 13; y++) for (let x = 0; x < 10; x++) {
                const c = row(Math.min(10, Math.max(0, y - 1)));
                let v;
                if (x === 0 || x === 9 || y === 0 || y === 12) v = mix(c.map(u => Math.round(u * 0.42)), [0x2e, 0x22, 0x2f], 0.35);
                else if (x === 8) v = y === 1 || y === 11 ? [0xe2, 0xd8, 0xc4] : [0xf3, 0xec, 0xdd];
                else v = ch(hex(c), COLK[x] * (y === 1 ? 1.1 : y === 11 ? 0.86 : 1));
                g.fillStyle(hex(v), 1).fillRect(x, y, 1, 1);
            }
            g.fillStyle(BOOK_ACCENTS[i], 1).fillRect(3, 3, 4, 1);
        }));
        // (The grip socks and the stage manager's pills were drawn here until 2026-11-20: now their
        // close-ups' pictures, `grip-socks` and `pills-bottle` among the things.)
        // (The old lady's parasol, furled and open, is PixelLab's: `parasol-closed`, `parasol-open`
        // among the things.)
        make('switch-box', 14, 22, g => {
            g.fillStyle(0x2e222f, 1).fillRect(0, 0, 14, 22);
            g.fillStyle(0xf9c22b, 1).fillRect(1, 1, 12, 20);
            g.fillStyle(0xae2334, 1).fillRect(5, 4, 4, 10);
        });
        // (The gallery's cat photo was drawn here until the secrets' refinement 21, 2026-12-06: src/world/catphoto.js.)
        // The stage: the microphone's cable, coiled on the boards.
        make('cable', 24, 5, g => {
            g.fillStyle(0x2e222f, 1).fillRect(0, 3, 24, 2).fillRect(8, 1, 9, 2).fillRect(6, 2, 2, 2).fillRect(17, 2, 2, 2);
            g.fillStyle(0x625565, 1).fillRect(9, 2, 7, 1);
        });
        // (The theatre's scenery flats by the aft flight, drawn here until 2026-12-09, are generated now: `thing:flat-palm`,
        // `thing:flat-sun`, assets/source/things/tries/flats/.)
        make('crate-big', 30, 26, g => {
            g.fillStyle(0x2e222f, 1).fillRect(0, 0, 30, 26);
            g.fillStyle(0xab947a, 1).fillRect(1, 1, 28, 24);
            g.fillStyle(0x7a4528, 1).fillRect(1, 7, 28, 1).fillRect(1, 18, 28, 1).fillRect(9, 1, 1, 24).fillRect(20, 1, 1, 24);
            g.fillStyle(0xf28c28, 1).fillRect(12, 10, 6, 6);
            g.fillStyle(0x1ebc73, 1).fillRect(14, 9, 2, 1);
        });
        // Region 5: an open cabin with the sea in its window. (The party's balloons, drawn here until 2026-11-28, are the
        // generated ones now, all of them alike: tools/build_balloons.py. Bumbot's paw prints, drawn here until
        // 2026-11-24, are gone: the user, "None of those looks like his prints. Let's drop the prints entirely.")
        // (In the corridors' own cabin door frame since 2026-12-03, the user: "let's give it a normal door frame, as the other
        // doors have": the washed door's frame (`door-cabin-bg`, a 5 px ring: outline, gold surround, the dark line round the
        // leaf) kept pixel for pixel, the room drawn in its opening (x 5 to 28, y 5 to 73), 1 px left of where it stood in
        // the old dark box, its leaf swung in against the jamb in the cabin door's own washed tones.)
        if (!s.textures.exists('peek-sea')) {
            const fr = s.textures.getFrame('shipart', 'door-cabin-bg');
            const tex = s.textures.createCanvas('peek-sea', 34, 74), ctx = tex.getContext();
            ctx.drawImage(fr.source.image, fr.cutX, fr.cutY, fr.cutWidth, fr.cutHeight, 0, 0, 34, 74);
            const X0 = 5, X1 = 29, Y0 = 5, Y1 = 74;
            // (Inside a room, washed 30% toward the wall, as the knitting lady's: the user, 2026-11-18,
            // "Let's make its interior more washed out colors, like we usually do".)
            const wash = (c, k) => {
                const w = 0xece3cf, ch = sh => Math.round(((c >> sh) & 255) * (1 - k) + ((w >> sh) & 255) * k);
                return (ch(16) << 16) | (ch(8) << 8) | ch(0);
            };
            const rect = (c, x, y, w, h, k = 0.3) => {
                const ax = Math.max(X0, x - 1), bx = Math.min(X1, x - 1 + w), ay = Math.max(Y0, y), by = Math.min(Y1, y + h);
                if (bx <= ax || by <= ay) return;
                ctx.fillStyle = '#' + wash(c, k).toString(16).padStart(6, '0');
                ctx.fillRect(ax, ay, bx - ax, by - ay);
            };
            rect(0xece3cf, 0, 0, 40, 80, 0);
            rect(0x7f708a, 7, 9, 24, 2);
            rect(0xcd683d, 10, 12, 20, 28);
            rect(0x8fd3ff, 12, 14, 16, 24);
            rect(0x4d9be6, 12, 27, 16, 11);
            for (const [x, y, w, h] of [[12, 26, 16, 1], [15, 17, 6, 2], [14, 31, 4, 1], [21, 34, 5, 1]]) rect(0xffffff, x, y, w, h);
            rect(0x7f708a, 8, 11, 3, 31); rect(0x7f708a, 29, 11, 3, 31);
            rect(0x9e4539, 8, 66, 24, 6);
            rect(0xffffff, 8, 52, 24, 14);
            rect(0xc7dcd0, 8, 59, 24, 1);
            rect(0x0b5e65, 15, 52, 8, 14);
            rect(0x9babb2, 2, 72, 32, 2, 0);
            // The leaf, swung in against the jamb: the washed cabin door's edge and face.
            ctx.fillStyle = '#b87b6c'; ctx.fillRect(5, 5, 3, 68);
            ctx.fillStyle = '#d7926f'; ctx.fillRect(6, 6, 1, 66);
            tex.refresh();
        }
        make('hatch-lid', 28, 5, g => {
            g.fillStyle(0x2e222f, 1).fillRect(0, 0, 28, 5);
            g.fillStyle(0x9babb2, 1).fillRect(1, 1, 26, 3);
            g.fillStyle(0xf9c22b, 1).fillRect(12, 1, 4, 3);
        });
    }

    // --- Rooms behind doors (population §1 `room`) ---------------------------------------------

    buildRooms() {
        const s = this.scene, D = s.DEPTH;
        this.rooms = {};
        for (const def of this.data.rooms) {
            const key = s.textures.exists(`room-${def.id}`) ? `room-${def.id}` : this.bareRoom(def);
            const img = s.add.image(def.x0, def.floor - ROOM.height, key).setOrigin(0).setDepth(D.exterior + 0.12).setVisible(false);
            const dim = s.roomDim(img);
            this.add([dim, img]);
            // (Its window panes clear in its picture: the live sea and sky behind them while she is in it, as in cabin 8206;
            // the user, 2026-11-24. One view for every such room, its mask a rectangle a pane.)
            if (def.windows) {
                s.roomView ??= s.addWindowView(D.exterior + 0.115);
                for (const [x, y, w, h] of def.windows) s.roomView.mask.fillRect(def.x0 + x, def.floor - ROOM.height + y, w, h);
            }
            // (Its pixels in front of the things that lie in it, over its tangerines: tools/draw_rooms.py.)
            const front = def.front ? s.add.image(def.x0, def.floor - ROOM.height, `room-${def.id}-front`).setOrigin(0)
                .setDepth(D.exterior + 0.135).setVisible(false) : null;
            if (front) this.add([front]);
            // (A room entered from outside, the lifeboat, is seen through the ship's closed side: the deck behind it
            // is not cut open, the user, 2026-11-21: "The cut away must show the outside of the hull".)
            const room = { id: def.id, route: def.id, door: def.doors[0].outX, floor: def.floor, room: img, dim, front,
                           inDeck: !def.doors.some(d => d.outRoute === OUTSIDE),
                           doors: def.doors, def, needs: def.needs, hidden: false, outside: [], windows: !!def.windows };
            for (const d of def.doors) {
                d.lockSpec = parseLock(d.lock);
                const out = d.outRoute === OUTSIDE;
                const art = DOOR_ART[d.kind];
                // A way in through a boat's roof hatch (the lifeboat, the user, 2026-11-21): the hatch laid on its boat,
                // in front of her as the boat is (tools/build_hatch.py: her climb up into it, the scene's `roofClimb`).
                if (d.kind === 'roof') {
                    // Its ladder inside, up to the hatch: on its top as she comes in; up past its top, out.
                    // (`y1` its top as far as she climbs, out of the picture through the hatch; `start` where she is put on it
                    // coming in, her head in the hatch; `ceil` the room's top, where her picture is cut.)
                    (this.roofLadders ??= []).push({ room, x: d.x, y0: def.floor, y1: def.floor - ROOF_LADDER.out,
                        start: def.floor - ROOF_LADDER.start, ceil: def.floor - ROOM.height, routeBottom: def.id, routeTop: null,
                        out: () => s.roofOut(room, d) });
                    // (Its back, the far rim and the dark opening, behind her picture; its near lip over it.)
                    // (A faint warm glow out of the opening while she stands where E takes her in: the user, 2026-11-21. The
                    // inside's lamp light, in soft layers over the opening's dark, under its lip; faded in and out by the
                    // ship scene, `updateRoofGlow`.)
                    const glow = s.add.graphics().setDepth(D.player + 0.063).setAlpha(0);
                    const gx = d.outX + HATCH_GLOW.x, gy = d.outY + HATCH_GLOW.y;
                    glow.fillStyle(0xfbb954, 0.35).fillRect(gx - 17, gy - 3, 35, 8);
                    for (const [w, h, a] of [[30, 10, 0.16], [44, 20, 0.08], [58, 32, 0.05]]) glow.fillStyle(0xfbb954, a).fillEllipse(gx, gy - h / 4, w, h);
                    this.add([glow]);
                    room.outside.push(glow);
                    (this.roofGlows ??= []).push({ glow, d, shown: 0 });
                    for (const [part, depth] of [['back', D.player + 0.062], ['front', D.player + 0.068]]) {
                        const at = HATCH_PIECE[part];
                        const hatch = s.add.image(d.outX + at.x, d.outY + at.y, 'things', `lifeboat-hatch-${part}`).setOrigin(0).setDepth(depth);
                        this.add([hatch]);
                        room.outside.push(hatch);
                        s.shellSlopes.push({ deck: [6, 7], gfx: hatch });
                    }
                }
                if (art) {
                    // (Outside, the lifeboat's hatch is on the boat, which is in front of her: ShipScene's BOAT_DEPTH.)
                    const door = s.add.image(d.outX, d.outY, 'shipart', art).setOrigin(0.5, 1).setDepth(out ? D.player + 0.065 : D.props);
                    this.add([door]);
                    room.outside.push(door);
                    if (out) s.shellSlopes.push({ deck: [6, 7], gfx: door });
                }
                if (d.plate) {
                    // (Aft of its door, or forward of it where the deck ends just aft: `plateSide`.)
                    // (`plateUp`: a sign over the door, above a checkpoint's lamp: her crew cabin's.)
                    const side = d.plateSide ?? 1;
                    // (Brushed steel; navy on a dark wall, `plateStyle`: src/signs.js. `plateLift`: px higher, over what stands under it.)
                    const plate = sign(s, d.plateUp ? d.outX : d.outX + 20 * side, d.outY - (d.plateUp ? 93 : 50) - (d.plateLift ?? 0), d.plate, d.plateStyle ?? 'steel')
                        .setOrigin(d.plateUp ? 0.5 : side > 0 ? 0 : 1, 0.5).setDepth(D.props);
                    this.add([plate]);
                    room.outside.push(plate);
                }
                if (d.lockSpec?.kind === 'card') this.progress.reader(d.outX - 22, d.outY, d.lockSpec.card);
            }
            // (Her crew cabin's door, where the game starts, is lit from the start: population §2.5.)
            if (def.checkpoint === START_CHECKPOINT && !this.save.lastCheckpoint) {
                this.save.lastCheckpoint = def.checkpoint;
                this.save.activated = [def.checkpoint];
            }
            if (def.checkpoint) s.addCheckpoint(def.checkpoint, def.doors[0].outX, def.doors[0].outY, { door: null });
            s.rooms.push(room);
            // (Her crew cabin's forward end is her standing mirror: she stops in front of it.)
            if (def.mirror) room.mirror = def.x0 + def.mirror;
            s.addRouteWall(def.x0 + (def.mirror ?? ROOM.stop), -1, def.floor, def.id);
            s.addRouteWall(def.x0 + def.width - ROOM.stop, 1, def.floor, def.id);
            s.roomFloor(def.x0, def.x0 + def.width, def.floor);
            this.rooms[def.id] = room;
        }
        // The ones built before the plan, by their routes, for things placed in them.
        for (const r of s.rooms) if (!this.rooms[r.route]) this.rooms[r.route] = r;
    }

    // A bare room: its wall, ceiling, skirting and floor in its look's colours, a door at each way out.
    bareRoom(def) {
        const s = this.scene, key = `bare-${def.id}`;
        const [wall, trim, floor] = LOOKS[def.look] || LOOKS.cabin;
        const W = def.width, H = ROOM.height + 16;
        const tex = s.textures.createCanvas(key, W, H);
        const ctx = tex.getContext();
        const hex = c => `#${c.toString(16).padStart(6, '0')}`;
        const rect = (x, y, w, h, c) => { ctx.fillStyle = hex(c); ctx.fillRect(x, y, w, h); };
        rect(0, 0, W, H, wall);
        rect(0, 0, W, 8, 0xf4f6f3);
        rect(0, 8, W, 1, trim);
        for (let x = 0; x < W; x += 48) rect(x, 9, 1, ROOM.height - 13, trim);
        rect(0, ROOM.height - 4, W, 4, trim);
        rect(0, ROOM.height, W, 4, floor);
        rect(0, ROOM.height + 4, W, 12, 0x8e98a3);
        for (const d of def.doors) {
            const x = Math.round(d.x - def.x0);
            if (d.kind === 'balcony') {
                // A glass door onto the balcony, the sky in it.
                rect(x - 22, ROOM.height - 82, 44, 82, 0xf4f4f4);
                rect(x - 19, ROOM.height - 79, 38, 79, 0x8fd3ff);
                rect(x - 19, ROOM.height - 30, 38, 30, 0x4d9be6);
                rect(x - 1, ROOM.height - 79, 2, 79, 0xf4f4f4);
                continue;
            }
            const frame = s.textures.getFrame('shipart', DOOR_ART[d.kind] || 'door-crew');
            ctx.drawImage(frame.source.image, frame.cutX, frame.cutY, frame.width, frame.height,
                x - Math.round(frame.width / 2), ROOM.height - frame.height, frame.width, frame.height);
        }
        tex.refresh();
        return key;
    }

    // Whether a door of one of the plan's rooms lets her through (the scene's routeDoorAt found it).
    doorPasses({ d, leaving }) {
        const P = this.progress, lock = d.lockSpec;
        // (Every lock open, `?cards=all`: but a door whose opening is a scene, the locked-out guest's, stays one.)
        if (!lock || (P.openAll && lock.kind !== 'flag')) return OK;
        switch (lock.kind) {
            case 'card':
                return leaving || P.hasCard(lock.card) ? OK : { ok: false, card: lock.card };
            case 'oneway':
                // Shut from the corridor until she has come out through it (an aired balcony cabin).
                if (leaving) {
                    P.markOpened(d.id);
                    return OK;
                }
                return this.save.opened.includes(d.id) ? OK : { ok: false };
            case 'flag':
                if (P.has(lock.id)) return OK;
                // From inside, opening it is the scene (the balcony guest let back in).
                if (leaving) {
                    P.setFlag(lock.id);
                    return { ok: false, quiet: true };
                }
                return { ok: false };
        }
        return OK;
    }

    // --- The outside route (§6.1.3, region 7) ---------------------------------------------------
    // The promenade's deck, the boat walkway at deck 7's height, the balconies of decks 8-10: floors
    // she lands on from above (and drops through with ↓ and jump), partitions between balconies that
    // only a wall jump gets over, the glass fronts drawn over her.

    buildOutside() {
        const s = this.scene, D = s.DEPTH, out = this.data.outside;
        this.platZones = [];
        this.wallZones = [];
        for (const pl of out.platforms) {
            const zone = s.add.zone(pl.x0, pl.y, pl.x1 - pl.x0, pl.solid ? 16 : 6).setOrigin(0);
            s.physics.add.existing(zone, true);
            zone.plat = pl;
            this.platZones.push(zone);
        }
        for (const w of out.walls) {
            const zone = s.add.zone(w.x, (w.y0 + w.y1) / 2, w.w, w.y1 - w.y0);
            s.physics.add.existing(zone, true);
            this.wallZones.push(zone);
        }
        // Each deck's balcony fronts, over her: pale glass she shows through, the white rail on top.
        const fronts = {};
        for (const gl of out.glass) {
            const g = fronts[gl.deck] ??= s.add.graphics().setDepth(D.player + 0.3);
            // (Thin: the fronts are drawn to the ship's scale and come up to her eyes.)
            const R = out.rail;
            g.fillStyle(0xa3c4d4, 0.28).fillRect(gl.x0, gl.y - R + 2, gl.x1 - gl.x0, R - 10);
            g.fillStyle(0xc7e4ef, 0.5).fillRect(gl.x0, gl.y - R + 10, gl.x1 - gl.x0, 1);
            g.fillStyle(0xf4f4f4, 1).fillRect(gl.x0, gl.y - R, gl.x1 - gl.x0, 3);
            // (its posts, one every 30 px as the ship's side draws them)
            if (gl.x1 - gl.x0 > 30) for (let x = gl.x0 + 29; x < gl.x1; x += 30) g.fillStyle(0xdfeaee, 0.6).fillRect(x, gl.y - R + 3, 1, R - 11);
            g.fillStyle(0xf4f4f4, 1).fillRect(gl.x0, gl.y - 8, gl.x1 - gl.x0, 8 + PLAYER.sink);
        }
        for (const [deck, g] of Object.entries(fronts)) {
            this.add([g]);
            s.shellSlopes.push({ deck: Number(deck), gfx: g, balcony: true });
        }
        // Each balcony's recess over its rail: the back wall with the cabin's sliding glass door (generated:
        // tools/build_balconies.py), over the flat one the ship's side draws; every other one mirrored, as cabins are.
        const U = s.cache.json.get('balcony-layout').unit;
        this.balconyUnits = {};
        for (const u of out.units ?? []) {
            const img = s.add.image(u.x + U.x, u.y - out.partition, 'balcony-unit').setOrigin(0, 0).setDepth(D.exterior + 0.05)
                .setFlipX((u.x / out.unit + u.deck) % 2 === 1);
            this.add([img]);
            s.shellSlopes.push({ deck: u.deck, gfx: img });
            this.balconyUnits[`${u.x}:${u.y}`] = img;
        }
        // Two balconies made one for a washing line (the user, 2026-12-10: "It has to look like normal balcony windows"):
        // no partition between them (tools/build_ship_map.py), and the gap the panel stood in, between the two recesses'
        // pictures, is plain wall: the picture's cleanest wall column (`GAP_COL`, three stray px in its height) repeated
        // over the gap and over each picture's edge where it is shaded against the panel that is not there (its first
        // column, or its last two: every other recess is mirrored, so which edge meets the gap goes by the mirroring).
        const GAP_COL = 2;
        for (const l of this.data.balcony?.lines ?? []) {
            const ux = l.x - 3, unit = (x) => out.units.find(u => u.x === x && u.y === l.y);
            const fore = unit(ux - out.unit), aft = unit(ux);
            if (!fore || !aft) continue;
            const src = s.textures.get('balcony-unit').getSourceImage(), h = src.height;
            const flip = (u) => (u.x / out.unit + u.deck) % 2 === 1;
            const ef = flip(fore) ? 1 : 2, ea = flip(aft) ? 2 : 1, w = 6 + ef + ea;
            const key = `balcony-gap-${w}`;
            if (!s.textures.exists(key)) {
                const t = s.textures.createCanvas(key, w, h), ctx = t.getContext();
                ctx.imageSmoothingEnabled = false;
                for (let i = 0; i < w; i++) ctx.drawImage(src, GAP_COL, 0, 1, h, i, 0, 1, h);
                t.refresh();
            }
            const img = s.add.image(ux - ef, l.y - out.partition, key).setOrigin(0, 0).setDepth(D.exterior + 0.051);
            this.add([img]);
            s.shellSlopes.push({ deck: aft.deck, gfx: img });
        }
        // The ship's side drawn again over her where her picture reaches past her body (the user, 2026-11-21: it
        // showed through a partition and through the hull past a row's end): each partition's panel (its colours as
        // the map builder draws it; its foot, under the glass's sill, the side's own painted tiles). At the fronts'
        // depth, faded with their deck as they are.
        const panels = {};
        this.balconyWalls = {};     // a balcony floor's y: [x0, x1, kind] of each partition's panel and each row's end
        for (const c of out.covers ?? []) {
            (this.balconyWalls[c.y] ??= []).push([c.x0, c.x1, c.kind]);
            const depth = D.player + 0.3, parts = [];
            if (c.kind === 'panel') {
                const g = panels[c.deck] ??= s.add.graphics().setDepth(depth);
                // (Under a pool's tank it starts at the tank's foot: drawn to the recess's ceiling it ran up over the tank,
                // which hangs into the slab there.)
                const y0 = s.tankFoot(c.x0, c.x1, c.y0) ?? c.y0, h = c.y - 8 - y0;
                g.fillStyle(0xf4f4f4, 1).fillRect(c.x0, y0, c.x1 - c.x0, h);
                g.fillStyle(0xc7dcd0, 1).fillRect(c.x1 - 1, y0, 1, h);
                if (y0 === c.y0) g.fillRect(c.x0, y0, c.x1 - c.x0, 1);
                parts.push(s.plateCopy(c.x0, c.y - 8, c.x1 - c.x0, 8 + PLAYER.sink, depth));
            }
            // (A row's end is not drawn again: windows and lamps on the side there are not its tiles, and a copy hid
            // them. Her picture is cut at it instead, at any height, the wall running floor to ceiling: `balconyRoom`.)
            parts.forEach(gfx => s.shellSlopes.push({ deck: c.deck, gfx, balcony: true }));
        }
        for (const [deck, g] of Object.entries(panels)) {
            this.add([g]);
            s.shellSlopes.push({ deck: Number(deck), gfx: g, balcony: true });
        }
        // Ladders between routes: the lifeboat station's, from the promenade's gate up its column, folded up until its
        // card is used at its reader (the user's D6, 2026-12-02); and past the drill, one let down from above (`latch`:
        // part 11's P1).
        this.ladders = this.data.ladders.map(L => {
            // (Its two pictures, tools/build_promenade.py: the part that slides, behind the fixed one.)
            const g = s.add.container(0, 0).setDepth(D.exterior + 0.09);
            g.low = s.add.image(L.x - 16, 0, 'prom-ladder-low').setOrigin(0, 1);
            g.add([g.low, s.add.image(L.x - 16, L.y0 - 190, 'prom-ladder').setOrigin(0)]);
            this.add([g]);
            s.shellSlopes.push({ deck: [6, 7], gfx: g });
            const down = !L.latch || this.progress.flagSet(L.latch) ? 1 : 0;
            this.drawLadder(g, L, down);
            const lock = parseLock(L.lock);
            // (Its picture kept off the object's own fields: the playtests read a ladder whole.)
            const ladder = Object.defineProperty({ ...L, lockSpec: lock, down }, 'gfx', { value: g });
            if (lock?.kind === 'card') {
                // (Its middle on the middle of the column it is fixed to: the user, D6.)
                const rx = L.x + LADDER.reader;
                const reader = s.add.image(rx, L.y0 - 40, 'reader').setDepth(D.exterior + 0.09);
                const light = s.add.rectangle(rx, L.y0 - 42, 4, 2, this.cardColour(lock.card)).setDepth(D.exterior + 0.09);
                this.add([reader, light]);
                s.shellSlopes.push({ deck: [6, 7], gfx: reader }, { deck: [6, 7], gfx: light });
                if (L.latch) {
                    // E at the reader lets it down too, the first time (D6: "either up or E"). One of the world's things,
                    // so that it pulses where E would act (src/highlight.js reads them); its pictures shown as the ship's
                    // side shows them, never by its route (`keepShown`).
                    const t = { id: `reader_${L.id}`, x: rx, y: L.y0, route: L.routeBottom, items: [reader], keepShown: true,
                        done: down >= 1, interact: () => this.useReader(ladder) };
                    this.things.push(t);
                    Object.defineProperty(ladder, 'reader', { value: t });
                }
            }
            return ladder;
        });
        // The rope across the promenade at its enclosed aft end (part 11's P1), in front of the railing as the ladders
        // are; its wall is one of the outside's (`walls`), and pushing into it she shrugs and its card lights up.
        this.ropes = (out.ropes ?? []).map(R => {
            const img = s.add.image(R.x, R.y, 'shipart', 'rope-barrier').setOrigin(0.5, 1).setDepth(D.exterior + 0.09);
            const card = sign(s, R.x, R.y - 15, R.text, 'rope').setOrigin(0.5).setDepth(D.exterior + 0.091);
            this.add([img, card]);
            s.shellSlopes.push({ deck: [6, 7], gfx: img }, { deck: [6, 7], gfx: card });
            const zone = this.wallZones.find(z => Math.abs(z.x - R.x) < 1 && Math.abs(z.y + z.height / 2 - R.y) < 2);
            return { ...R, img, card, zone };
        });
        // The bridge's hatch and its like: ladders on the map shut until something has happened.
        this.gates = this.data.ladderGates.map(g => {
            const tiles = [];
            s.ladderLayer.forEachTile(t => {
                if (t.index > 0 && Math.abs(t.pixelX + 8 - g.x) < 2 && t.pixelY >= g.y0 - 2 && t.pixelY < g.y1) tiles.push(t);
            });
            if (!g.hide) {
                // In plain sight, a chain across its foot with a sign on it (the technical ladder).
                const chain = s.add.graphics().setDepth(D.props + 0.02);
                for (let x = -12; x <= 12; x += 3) {
                    chain.fillStyle(Math.abs(x) % 2 ? 0x9babb2 : 0xffffff, 1).fillRect(g.x + x - 1, g.y1 - 36 + Math.round(4 - (x * x) / 36), 2, 2);
                }
                chain.fillStyle(0xc7dcd0, 1).fillRect(g.x - 14, g.y1 - 44, 2, 12).fillRect(g.x + 12, g.y1 - 44, 2, 12);
                // (Bright on the shaft's dark steel, and its sign in the ship's own lettering: the user, 2026-12-18.)
                const card = sign(s, g.x, g.y1 - 23, g.sign ?? '', 'chain').setOrigin(0.5).setDepth(D.props + 0.03);
                this.add([chain, card]);
                return { ...g, tiles, extra: [chain, card] };
            }
            // (`art`: the hatch's lid and ladder are a scene's own pictures: the bridge's, src/world/bridge.js.)
            if (g.art) return { ...g, tiles };
            const lid = s.add.image(g.x, g.y0 + 16, 'hatch-lid').setOrigin(0.5, 0).setDepth(D.props);
            this.add([lid]);
            return { ...g, tiles, lid };
        });
    }

    cardColour(card) {
        return { deck: 0x4d9be6, ent: 0xe83b3b, hk: 0x1ebc73, off: 0xf9c22b }[card] ?? 0xffffff;
    }

    // The open width of the balcony she is on: her picture is cut to it, since what reaches past a partition would
    // show on the next balcony, and past a row's end over the ship's side (the user, 2026-11-21). A partition counts
    // while all of her is under its panel's top (her head 60 px over her feet; over it she may lean across); a row's
    // end, its wall running to the ceiling, at any height under it. Null off the balconies.
    balconyRoom(x, y) {
        for (const [fy, list] of Object.entries(this.balconyWalls ?? {})) {
            const f = Number(fy);
            if (y > f + 2 || y < f - 116) continue;
            const low = y >= f - (this.data.outside.partition - 60);
            let left = -Infinity, right = Infinity;
            for (const [a, b, kind] of list) {
                if (kind === 'panel' && !low) continue;
                if (b <= x + 1) left = Math.max(left, b);
                if (a >= x - 1) right = Math.min(right, a);
            }
            if (left > -Infinity || right < Infinity) return [Math.max(left, x - 200), Math.min(right, x + 200)];
        }
        return null;
    }

    // The balcony whose floor is at her feet, if any.
    balconyFloor(x, y) {
        return this.platZones.find(z => z.plat.drop && x >= z.plat.x0 && x <= z.plat.x1 && Math.abs(y - z.plat.y) < 2)?.plat ?? null;
    }

    // Someone on a balcony has seen her at their rail (src/world/balcony.js): their start, here.
    balconySeen(def) {
        this.movers.find(m => m.def === def)?.seen?.();
    }

    // A ladder between routes, `down` from 0 (its lower part folded up behind the upper, its foot `LADDER.fold` px up)
    // to 1 (to the floor). The two parts' rails lie on each other and so do their rungs (every 8 px from the foot), so
    // folded it reads as one short ladder with a bar at its foot.
    drawLadder(g, L, down) {
        g.low.y = Math.round(L.y0 - LADDER.fold * (1 - down));
    }

    // A ladder let down: its lower part slides to the floor (`LADDER.slideMs`), from the moment she starts down it.
    updateLadders(time) {
        for (const L of this.ladders) {
            if (L.sliding == null) continue;
            L.down = Math.min(1, (time - L.sliding) / LADDER.slideMs);
            this.drawLadder(L.gfx, L, L.down);
            if (L.down >= 1) L.sliding = null;
        }
    }

    // ↑/↓ at a ladder between routes.
    tryLadder(input, onFloor) {
        const s = this.scene, p = s.player;
        if (this.carry || !onFloor) return false;
        for (const L of this.ladders.concat(this.roofLadders ?? [])) {
            if (Math.abs(p.x - L.x) > 10) continue;
            const atFoot = input.up && s.route === L.routeBottom && Math.abs(p.y - L.y0) < 4;
            const atTop = input.down && s.route === L.routeTop && Math.abs(p.y - L.y1) < 4;
            if (!atFoot && !atTop) continue;
            // Its gate: a card from below, free from above.
            if (atFoot && L.lockSpec?.kind === 'card' && !this.progress.hasCard(L.lockSpec.card)) {
                s.showLocked(L.lockSpec.card);
                return true;
            }
            if (L.latch && L.down < 1) {
                // (On its way down she waits at its foot; with ↑ still held she goes up it as it lands.)
                if (L.sliding != null) {
                    if (atFoot) return true;
                } else if (atFoot && L.lockSpec?.kind === 'card') {
                    // Its card at its reader lets it down, for good (D6).
                    this.letDown(L, true);
                    return true;
                } else if (atFoot) {
                    // Folded up out of her reach: from below a shrug (no words: she sees why).
                    s.shrug();
                    return true;
                } else {
                    // From above she lets it down, for good.
                    this.letDown(L);
                }
            }
            this.onLadder = L;
            return s.enterLadder(L.x, L.y1, L.y0, L.out, L.ceil);
        }
        return false;
    }

    // A folded ladder let down for good (its flag): from above by her hand, from below by its card at its reader (D6).
    letDown(L, card = false) {
        if (card) sfx.beep();
        this.progress.setFlag(L.latch);
        L.sliding = this.scene.time.now;
        sfx.at(L.x, L.y0).ladderDrop();
        if (L.reader) L.reader.done = true;
    }

    // E at a folded ladder's card reader: without the card its padlock, as ↑ at its foot; with it, the ladder down.
    useReader(L) {
        if (L.down >= 1 || L.sliding != null) return false;
        if (!this.progress.hasCard(L.lockSpec.card)) {
            this.scene.showLocked(L.lockSpec.card);
            return true;
        }
        this.letDown(L, true);
        return true;
    }

    // The ladder inside a room entered through a roof hatch (the lifeboat).
    roofLadderOf(room) {
        return (this.roofLadders ?? []).find(L => L.room === room);
    }

    // A ladder on the map she can't take now: a tray in her hands, or its hatch still shut.
    ladderShut(x, y) {
        if (this.carry) return true;
        const gate = this.gates.find(g => Math.abs(x - g.x) < 9 && y >= g.y0 - 6 && y <= g.y1 + 6 && !this.progress.flagSet(g.needs));
        // (Asked each frame while the key is held: answered once a press, or its sounds ran together and the engineer's cloud hopped
        // away upward, the user, 2026-12-18.)
        const now = this.scene.time.now, held = now - (this.shutAt ?? -1e9) < 100;
        if (gate) this.shutAt = now;
        if (gate?.sign && !held) {
            // (Its sign on the chain says it already: she shrugs and it lights up; a hidden hatch's has none to show.)
            this.scene.blockedBy(gate.extra?.[1]?.visible ? gate.extra[1] : null, `🚧 ${gate.sign.replace('\n', ': ')}`);
            this.story.onBlocked(gate.needs);
        }
        return !!gate;
    }

    lowAt(x, y) {
        const route = this.scene.route;
        return this.low.some(z => z.route === route && x > z.x0 && x < z.x1 && Math.abs(y - z.y) < 6);
    }

    // --- The funnel's top (§6.1.10) -------------------------------------------------------------

    buildFunnel() {
        const s = this.scene, D = s.DEPTH, f = this.data.funnel;
        const x0 = f.x0 - 18, w = f.x1 - x0;
        const back = s.add.graphics().setDepth(D.exterior + 0.07);
        // (The far railing in front of her too, just under the near one (the user, 2026-11-27: "make both of the
        // horizontal white lines obscure her, not only the lower one"): at this size the two read as one railing.)
        const far = s.add.graphics().setDepth(D.player + 0.29);
        const front = s.add.graphics().setDepth(D.player + 0.3);
        // A steel grating along the lattice's top, white rails on the far side and the near.
        back.fillStyle(0x7f708a, 1).fillRect(x0, f.y, w, 5);
        back.fillStyle(0x9babb2, 1).fillRect(x0, f.y, w, 2);
        for (let x = x0 + 2; x < f.x1; x += 4) back.fillStyle(0x3e3546, 1).fillRect(x, f.y + 2, 1, 2);
        for (const g of [far, front]) {
            const top = g === far ? f.y - 34 : f.y - 30, h = f.y - top + (g === front ? PLAYER.sink : 0);
            g.fillStyle(0xe8eaec, 1).fillRect(f.x0 + 14, top, f.x1 - f.x0 - 14, 2).fillRect(f.x0 + 14, top + 14, f.x1 - f.x0 - 14, 1);
            for (let x = f.x0 + 14; x < f.x1 - 2; x += 44) g.fillRect(x, top, 2, h);
            // (A post at the very end, the railing's corner: the rails ended in the air 20 px past the last post, and she
            // stood over the open end (the user, 2026-11-27).)
            g.fillRect(f.x1 - 2, top, 2, h);
        }
        this.add([back, far, front]);
        const walk = { x0, x1: f.x1, y: f.y };
        walk.zone = s.add.zone(x0, f.y, w, 6).setOrigin(0);
        walk.zone.walk = walk;
        s.physics.add.existing(walk.zone, true);
        s.walkGroup.add(walk.zone);
        s.walks.push(walk);
        // She stops short of its aft end's post.
        const stop = s.add.zone(f.x1 - 4, f.y - 40, 8, 80);
        s.physics.add.existing(stop, true);
        (s.railingStops ||= []).push(stop);
    }

    // --- The shaft (population §6.5; docs/shaft-remake-log.md) ------------------------------------
    // A ventilation shaft from the linen room's forward wall to a grille over deck 8's forward corridor, at its true
    // place and length on the ship (the user's remake, 2026-11-23: it had been a strip drawn shorter than its way, laid
    // over the atrium, entered by a fade that turned her round). One picture with the linen room: she crawls from the
    // laundry cart's rim into its mouth, facing forward as she pushed the cart, and the view goes with her. Behind the
    // wall it slopes down into the slab between decks 9 and 8 and runs forward there; the ship round it is dark, as
    // round a room, but under each grille in its floor, where deck 8 shows: what is really below (the midship lift
    // hall, the atrium, the forward lift hall, the door with the party's balloons). The last grille gives way under
    // her, and she drops into deck 8's forward corridor where the shaft ends.
    // (The art: tools/build_shaft.py, `assets/ship/shaft/`; its places: the builder's `shaft_geometry()`, `data.duct`.)

    buildDuct() {
        const s = this.scene, D = s.DEPTH, d = this.data.duct, L = s.cache.json.get('shaft');
        const base = D.exterior + 0.12;        // a room's picture; a room's things are at + 0.01 and up
        // The dark round it: the ship dimmed as round a room, but for a cone of light under each grille, down to deck
        // 8's floor. One canvas over the shaft's whole way, four panels beyond it; a shade over each cone, lifted while
        // she is over its grille.
        const far = 4000, pad = 320, cone = SHAFT.cone;
        const X0 = d.x0 - pad, Y0 = d.upper - d.height - pad, W = d.x1 + pad - X0, H = d.dropY + 40 - Y0;
        const coneKey = 'shaft-cone', top = d.lower + 2, ch = d.dropY + 10 - top;
        if (!s.textures.exists(coneKey)) {
            // (A cone's own picture: the dark's colour, strongest at its middle, soft at its sides and its foot.)
            const tex = s.textures.createCanvas(coneKey, cone.foot, ch), ctx = tex.getContext();
            const img = ctx.createImageData(cone.foot, ch);
            for (let y = 0; y < ch; y++) {
                const half = (cone.top + (cone.foot - cone.top) * y / ch) / 2;
                for (let x = 0; x < cone.foot; x++) {
                    const side = Phaser.Math.Clamp((half - Math.abs(x + 0.5 - cone.foot / 2)) / cone.soft, 0, 1);
                    const foot = Phaser.Math.Clamp((ch - y) / cone.soft, 0, 1);
                    const k = side * side * (3 - 2 * side) * foot, i = (y * cone.foot + x) * 4;
                    img.data[i] = 0x0d; img.data[i + 1] = 0x0b; img.data[i + 2] = 0x14; img.data[i + 3] = Math.round(255 * k);
                }
            }
            ctx.putImageData(img, 0, 0);
            tex.refresh();
        }
        // A grille's view is opened by taking its cone out of the dark, by as much as it is lit. Neighbouring grilles'
        // cones cross, and only one is open at a time: so the grilles whose cones touch share one small picture of the
        // dark (a "window"), drawn again whenever one of them opens or shuts (the dark, less each cone by its light),
        // and the great dark has a clear box where each window is. (Shut by a black cone of its own laid over its
        // opening, a grille's cone cut across its open neighbour's.)
        const cones = [...d.grilles, { x: d.exitX, what: 'exit' }].map(g => ({ ...g, lit: 0 })).sort((a, b) => a.x - b.x);
        const windows = [];
        for (const c of cones) {
            const w = windows[windows.length - 1];
            if (w && c.x - w.cones[w.cones.length - 1].x < cone.foot) w.cones.push(c);
            else windows.push({ cones: [c] });
        }
        for (const [i, w] of windows.entries()) {
            w.x = w.cones[0].x - cone.foot / 2;
            w.w = w.cones[w.cones.length - 1].x + cone.foot / 2 - w.x;
            w.key = `shaft-window-${i}`;
            if (!s.textures.exists(w.key)) s.textures.createCanvas(w.key, w.w, ch);
        }
        if (!s.textures.exists('shaft-dark')) {
            const tex = s.textures.createCanvas('shaft-dark', W, H), ctx = tex.getContext();
            ctx.fillStyle = `rgba(13, 11, 20, ${SHAFT.dim})`;
            ctx.fillRect(0, 0, W, H);
            // (Each window's box cleared a pixel short all round, the great dark under the window's own dark edge: cleared
            // to the window's edge, where one picture's texels ended at the other's edge, a camera between pixels showed
            // a column of the deck through the seam, "thin vertical lines of light", the user, 2026-11-24.)
            for (const w of windows) ctx.clearRect(w.x - X0 + 1, top - Y0 + 1, w.w - 2, ch - 2);
            tex.refresh();
        }
        const dark = s.add.container(0, 0).setDepth(base - 0.008).setAlpha(0).setVisible(false);
        const panel = (x, y, w, h) => s.add.rectangle(x, y, w, h, 0x0d0b14, SHAFT.dim).setOrigin(0);
        dark.add([s.add.image(X0, Y0, 'shaft-dark').setOrigin(0),
            panel(X0 - far, Y0 - far, W + 2 * far, far), panel(X0 - far, Y0 + H, W + 2 * far, far),
            panel(X0 - far, Y0, far, H), panel(X0 + W, Y0, far, H)]);
        const eraser = s.textures.get(coneKey).getSourceImage();
        for (const w of windows) {
            dark.add(s.add.image(w.x, top, w.key).setOrigin(0));
            w.draw = () => {
                const tex = s.textures.get(w.key), ctx = tex.getContext();
                ctx.globalCompositeOperation = 'source-over';
                ctx.globalAlpha = 1;
                ctx.clearRect(0, 0, w.w, ch);
                ctx.fillStyle = `rgba(13, 11, 20, ${SHAFT.dim})`;
                ctx.fillRect(0, 0, w.w, ch);
                ctx.globalCompositeOperation = 'destination-out';
                for (const c of w.cones) {
                    if (c.lit <= 0) continue;
                    ctx.globalAlpha = c.lit;
                    ctx.drawImage(eraser, c.x - cone.foot / 2 - w.x, 0);
                }
                ctx.globalCompositeOperation = 'source-over';
                ctx.globalAlpha = 1;
                tex.refresh();
            };
            w.draw();
        }
        this.cones = cones;
        this.shaftWindows = windows;
        // The shaft itself, cut open: its inside behind her, the near halves of its joints in front of her.
        const strip = s.add.image(L.strip[0], L.strip[1], 'shaft-strip').setOrigin(0).setDepth(base + 0.002).setAlpha(0).setVisible(false);
        const front = s.add.image(L.strip[0], L.strip[1], 'shaft-front').setOrigin(0).setDepth(D.player + 0.05).setAlpha(0).setVisible(false);
        // Its mouth in the linen room, closed along its near side while she is not in it; the cover on its end until
        // Bumbot knocks it off (near-catch 4, src/world/story.js), then lying flat on the floor in front of it, where its
        // fall (`L.fall`, the frames turning it a quarter as it drops) ends.
        const mouth = s.add.image(L.mouth[0], L.mouth[1], 'shaft-mouth').setOrigin(0).setDepth(base + 0.004);
        // (Its far side, the inside seen through its open end and the end's far rim: always behind her, so that at the
        // mouth on hands and knees she is in it, its near side over her and its far one behind.)
        const mouthFar = s.add.image(L.mouth[0], L.mouth[1], 'shaft-mouth-far').setOrigin(0).setDepth(base + 0.004);
        const cover = s.add.image(L.cover[0], L.cover[1], 'shaft-cover').setOrigin(0).setDepth(base + 0.006);
        const down = s.add.image(L.coverDown[0], L.coverDown[1], 'shaft-cover-down').setOrigin(0).setDepth(base + 0.006);
        // The way out: a grille in the shaft's floor like the others (shown with the shaft, until it has given way), and
        // once it has, the slot it leaves in deck 8's ceiling and the grille hanging open from the slot's right edge.
        const exit = s.add.image(L.exit[0], L.exit[1], 'shaft-exit-grille').setOrigin(0).setDepth(base + 0.003).setAlpha(0).setVisible(false);
        const hole = s.add.image(L.exit[0], L.exit[1], 'shaft-exit-hole').setOrigin(0).setDepth(D.props);
        const SW = L.swing, hingeX = L.exit[0] + exit.width - 1, hingeY = L.exit[1] + SW.pivot[1];
        const hang = s.add.image(hingeX, hingeY, 'shaft-exit-hang').setOrigin(0).setDepth(D.props + 0.001);
        this.add([dark, strip, front, mouthFar, mouth, cover, down, exit, hole, hang]);
        this.things.push({ id: 'shaft_exit_hole', x: L.exit[0], y: L.exit[1], route: 'inside', items: [hole], after: 'flag:duct' });
        this.things.push({ id: 'shaft_exit_hang', x: hingeX, y: hingeY, route: 'inside', items: [hang], after: 'flag:duct' });
        this.things.push({ id: 'shaft_mouth', x: L.mouth[0], y: d.upper, route: 'linen', items: [mouth, mouthFar] });
        this.things.push({ id: 'vent_cover', x: L.cover[0], y: d.upper, route: 'linen', items: [cover], until: 'flag:bb4' });
        this.things.push({ id: 'vent_cover_down', x: L.coverDown[0], y: L.coverDown[1], route: 'linen', items: [down], after: 'flag:bb4' });
        this.shaft = { dark, strip, front, mouth, cover, down, fall: L.fall, exit, hole, hang, hinge: [hingeX, hingeY], shown: 0, look: 0, mouthDepth: mouth.depth };
        // Its fan, its gusts and its spiders.
        this.shaftWind = new ShaftWind(this, base + 0.0025);
        this.movers.push(this.shaftWind);
        // Her slide down the slope: one clip of her made on the shaft's own picture (tools/build_shaft.py `--slide`,
        // assets/source/her/shaft-slide/), played where it was made: from her crawl at the slope's lip to her crawl at
        // its foot.
        if (L.slide && s.textures.exists('shaft-slide')) {
            if (!s.anims.exists('shaft-slide')) {
                s.anims.create({ key: 'shaft-slide', frames: s.anims.generateFrameNames('shaft-slide', { start: 0, end: L.slide.n - 1 }), frameRate: L.slide.fps });
            }
            this.shaft.slide = s.add.sprite(L.slide.x, L.slide.y, 'shaft-slide', '0').setOrigin(0).setDepth(D.player).setVisible(false);
            this.add([this.shaft.slide]);
        }
        // (For the ship scene the shaft is a room in the deck's own place: the deck stays cut open. Its pictures are
        // shown and faded here, not by the scene.)
        const none = { setVisible() {} };
        s.rooms.push({ route: 'duct', door: -9999, floor: d.lower, room: none, dim: none, inDeck: true, doors: [] });
        // Her floor: the mouth's and the parked cart's rim, level; the run's, down the slope. Its two ends.
        const zone = (x0, x1, y) => { const z = s.add.zone(x0, y, x1 - x0, 16).setOrigin(0); s.physics.add.existing(z, true); return z; };
        this.ductFloors = [zone(d.slopeTop, d.x1, d.upper), zone(d.x0, d.slopeFoot, d.lower)];
        this.ductFloor = this.ductFloors[1];         // (a loose tangerine's floor: `LooseTangerines`)
        s.addRouteWall(d.x0 + 22, -1, d.lower, 'duct');
        s.addRouteWall(d.x1 - 4, 1, d.upper, 'duct');
        s.addRouteWall(d.slopeFoot + 2, 1, d.lower, 'duct');       // (the slope's foot: no way back up it)
    }

    // The linen room's laundry cart, once it stands at the shaft's mouth; and whether she is on it.
    onLinenCart() {
        const s = this.scene, p = s.player, cart = this.pushables.find(t => t.id === 'cart_linen');
        if (!cart || (s.route !== 'linen' && s.route !== 'duct') || cart.x !== cart.goal) return null;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        return onFloor && Math.abs(p.x - cart.x) < 18 && Math.abs(p.y - (cart.y - cart.rim)) < 4 ? cart : null;
    }

    // Whether she is dropping out of the shaft and not all of her is through deck 8's ceiling yet: the decks' dim is then under
    // her, and the balconies over it are not drawn (they lit up over the dark, and over her head: the user, 2026-12-07).
    shaftFalling() {
        return !!this.shaft?.dropping && this.scene.player.y < this.data.duct.lower + PLAYER.height + 2;
    }

    // Whether she is as far back down the shaft's run as she goes (`SHAFT.back`).
    shaftEnd() {
        const s = this.scene, p = s.player, d = this.data.duct;
        return s.route === 'duct' && p.y >= d.lower - 2 && p.x >= d.slopeFoot - SHAFT.back;
    }

    updateDuct(input, time, dt) {
        const s = this.scene, p = s.player, d = this.data.duct, P = this.progress, sh = this.shaft;
        // In: on hands and knees on the laundry cart's rim at the mouth, on forward into it. The room's wall is the shaft's now;
        // nothing is cut, she just crawls on. (First of all here, so that the shaft's dark is up in the very frame the room's dim
        // goes: a frame with neither showed the ship at its full brightness, "a white screen flash", the user, 2026-12-07.)
        if (s.mode === 'play' && s.route === 'linen' && s.crawling && P.has('bb4') && input.left && p.x <= d.mouthX + SHAFT.reach && this.onLinenCart()) {
            s.route = 'duct';
            p.setFlipX(true);
        }
        const inDuct = s.route === 'duct';
        if (inDuct !== this.wasInDuct) {
            this.wasInDuct = inDuct;
            // (Deck 9's side walk across the atrium has its glass railing drawn in front of her: not over the shaft.)
            for (const f of s.deckFronts ?? []) f.gfx.setVisible(!inDuct);
            // (The linen room's own things stay in view from the shaft: the cart she came off, the cover on the floor.)
            this.peek = inDuct ? 'linen' : this.peek === 'linen' ? null : this.peek;
            this.refresh();
            // (From the linen room, and back into it, the dark round the room is the dark round the shaft: no moment
            // without either. Only out of its far end does it lift slowly.)
            sh.viaRoom = inDuct || s.route === 'linen';
            if (sh.viaRoom) sh.dark.setAlpha(inDuct ? SHAFT.roomDim : 0);
        }
        // The shaft's pictures come and go with her (no cut: she crawls in, and drops out of its end), the deck below
        // opens under it, and the view looks a little down, at what the grilles show.
        const was = sh.shown;
        sh.shown = approach(sh.shown, inDuct ? 1 : 0, dt * 1000 / SHAFT.fadeMs);
        if (sh.shown !== was || inDuct) {
            const on = sh.shown > 0 && !sh.away;
            // (From the room: on from its own dim to black. Out of the far end: lifting with the shaft's pictures.)
            sh.dark.setAlpha(sh.viaRoom ? (inDuct ? SHAFT.roomDim + (1 - SHAFT.roomDim) * sh.shown : 0) : sh.shown);
            sh.dark.setVisible(on && sh.dark.alpha > 0);
            sh.strip.setVisible(on).setAlpha(sh.shown);
            sh.front.setVisible(on).setAlpha(sh.shown);
            if (!sh.exitFalling) sh.exit.setVisible(on && !P.has('duct')).setAlpha(sh.shown);
            const open = this.lookOpen ??= {};
            if (inDuct) open[d.dropDeck] = sh.shown;
            else delete open[d.dropDeck];
            const cam = s.cameras.main;
            if (cam._follow === p) cam.setFollowOffset(0, PLAYER.height / 2 - SHAFT.look * (inDuct ? sh.shown : 0));
        }
        // The mouth's near side is nearer than her: on hands and knees at it, and in it, she is behind it, so that she
        // goes into the shaft and is not drawn across it (the user, 2026-11-23: "the shaft should obscure us, to give us a
        // feeling that we are getting inside of it"). It is not cut away: past the room's wall she shows again, on the
        // slope. Standing by it she is in front of it, as of anything on the wall.
        const inMouth = inDuct || (s.route === 'linen' && s.crawling);
        if (inMouth !== sh.inMouth) {
            sh.inMouth = inMouth;
            sh.mouth.setDepth(inMouth ? s.DEPTH.player + 0.06 : sh.mouthDepth);
        }
        for (const c of this.cones) {
            // (Only the grille she is crawling over opens: what is below it shows in its cone. Every other one is its
            // lit slats in the shaft's floor and nothing under them: the user, 2026-11-23.)
            const want = inDuct && Math.abs(p.x - c.x) < SHAFT.over ? 1 : 0;
            const lit = approach(c.lit, want, dt * 3);
            if (lit !== c.lit) c.changed = true;
            c.lit = lit;
        }
        for (const w of this.shaftWindows) {
            if (!w.cones.some(c => c.changed)) continue;
            w.cones.forEach(c => { c.changed = false; });
            w.draw();
        }
        // (Nothing of Bumbot in the shaft: no eyes ahead of her, none of his sounds. The user, 2026-11-23: "Bumbot is long
        // gone when we're crawling in the shaft.")
        // (The party's beat comes up through its grille: src/world/story.js `party`.)
        if (inDuct) this.story.party?.(time, true);
        if (s.mode !== 'play') return;
        if (!inDuct) return;
        const cart = this.onLinenCart();
        if (p.y <= d.upper + 2 && p.x > d.mouthX + SHAFT.reach + 8 && cart) {
            // Out again, back onto the cart, the way she came.
            s.route = 'linen';
        } else if (p.y <= d.upper + 2 && p.x <= d.slopeTop + SHAFT.lip) {
            this.shaftSlide();
        } else if (p.y >= d.lower - 2 && Math.abs(p.x - d.exitX) < SHAFT.trap) {
            this.shaftDrop();
        }
    }

    // Where her picture is cut at the shaft's mouth (the ship scene's crop, as at a balcony's partition): while she is in
    // the linen room or going into the shaft and the view has not yet gone over to it, nothing of her past the room's
    // forward wall (her head had stuck out beyond the mouth into the dark there).
    herCut() {
        const s = this.scene, sh = this.shaft, d = this.data.duct;
        // (And on the bridge's hatch ladder, at the hatch's mouth: a third number, the row over which nothing of her is
        // drawn: src/world/bridge.js.)
        if (!sh || (s.route !== 'linen' && s.route !== 'duct') || sh.shown >= 1) return this.story?.hatchCut?.() ?? null;
        return [d.wallX, Infinity];
    }

    // A deck the cut-away keeps while she is on a ladder between two (the bridge's, up its hatch: src/world/bridge.js).
    deckHeld() {
        return this.story?.hatchDeck?.() ?? null;
    }

    // The ship's outside view (O) and the views from afar show every deck closed: the shaft's pictures and its dark are
    // put away for them (the ship scene's cut-away says so each frame, as it does for the rooms; this world's own
    // update does not run there).
    shaftAway(away) {
        const sh = this.shaft;
        if (!sh || sh.away === away) return;
        sh.away = away;
        const on = sh.shown > 0 && !away;
        sh.dark.setVisible(on && sh.dark.alpha > 0);
        sh.strip.setVisible(on);
        sh.front.setVisible(on);
        if (!sh.exitFalling) sh.exit.setVisible(on && !this.progress.has('duct'));
        this.shaftWind.show(on ? sh.shown : 0);
    }

    // Behind the linen room's wall the shaft slopes down into the slab between the decks: over its lip she slides
    // down it on her front, and is on her hands and knees again at its foot.
    shaftSlide() {
        const s = this.scene, p = s.player, d = this.data.duct;
        s.mode = 'scripted';
        s.script = null;
        p.body.setVelocity(0, 0);
        p.body.enable = false;
        p.setFlipX(true);
        // (Her own picture gives way to the clip's, which has her from the lip to the foot; she herself goes down the
        // slope's line unseen, for the view to go with her.)
        const sl = this.shaft.slide, L = s.cache.json.get('shaft').slide;
        const ms = sl ? L.n / L.fps * 1000 : SHAFT.slideMs;
        if (sl) {
            p.setVisible(false);
            sl.setVisible(true).play('shaft-slide');
        } else p.anims.pause();
        sfx.at(p.x, p.y, 'duct').slide();
        const to = { x: d.slopeFoot - SHAFT.land, y: d.lower };
        const from = { x: p.x, y: p.y }, k = { v: 0 };
        s.tweens.add({ targets: k, v: 1, duration: ms, ease: 'Sine.easeInOut',
            onUpdate: () => {
                // (Along the lip, then the slope's own line, then out along the run.)
                const x = Phaser.Math.Linear(from.x, to.x, k.v);
                const t = Phaser.Math.Clamp((d.slopeTop - x) / (d.slopeTop - d.slopeFoot), 0, 1);
                p.setPosition(x, Phaser.Math.Linear(d.upper, d.lower, t));
            },
            onComplete: () => {
                sl?.setVisible(false);
                p.setVisible(true);
                p.body.enable = true;
                p.body.reset(to.x, to.y);
                s.takeoffY = to.y;
                // (On hands and knees again, in the pose the clip ends on.)
                if (s.anims.exists('her-crawl')) {
                    p.anims.timeScale = 1;
                    p.anims.play('her-crawl', true);
                    p.anims.pause(p.anims.currentAnim.frames[L?.endsOn ?? 0]);
                }
                sfx.at(to.x, to.y, 'duct').land('duct');
                s.mode = 'play';
            } });
    }

    // The last grille, over deck 8's forward corridor, like every other in the shaft's floor: the moment she is over it,
    // it gives way, swings down on its right edge, and she drops through the slot to the corridor's floor (the user,
    // 2026-11-24: "When we're above it, the lid breaks and falls down, and we fall down with it. No delays before that
    // animation sequence starts. The transition should be seamless"; then "instead of falling down, make it hang by its
    // right edge, as previously", unlit; it had held her a moment, creaking, and she had been put below the ceiling in
    // her fall's pose). She goes on hands and knees in the frame she was in, as she was, and turns upright in the air as
    // she comes through the ceiling (her picture's middle kept).
    shaftDrop() {
        const s = this.scene, p = s.player, d = this.data.duct, P = this.progress, sh = this.shaft;
        s.mode = 'scripted';
        s.script = null;
        this.cuts = (this.cuts ?? 0) + 1;
        p.body.setVelocity(0, 0);
        p.body.enable = false;
        p.anims.pause();
        const x = p.x, y0 = p.y, g = PLAYER.gravity;
        if (!P.has('duct')) {
            P.setFlag('duct');
            sh.hang.setAlpha(0);
            this.grilleSwings(x);
        }
        // Down through the opening: on deck 8 from here on, its side open as she falls. (The deck she drops into is
        // open from the first moment and held so until she lands: by her height alone the cut-away would keep deck 9.)
        s.route = 'inside';
        s.viewDeck = s.viewOverride = d.dropDeck;
        // (From the shaft's dark straight to the decks' dim, on at once under it: without, the decks round her shone until
        // she landed. The user, 2026-12-07.)
        s.dimHeld = true;
        s.deckDim.shown = 1;
        sh.dropping = true;
        const ceiling = d.lower + 2, crawlH = SHAFT.dropCrawlH, shift = SHAFT.dropShift;
        let upright = false;
        const t = { v: 0 };
        const fall = d.dropY - y0 - shift;
        const ms = Math.sqrt(2 * fall / g) * 1000;
        this.tween({ targets: t, v: 1, duration: ms, ease: 'Linear',
            onUpdate: () => {
                const dy = fall * t.v * t.v;
                if (!upright && y0 + dy >= ceiling + crawlH) {
                    upright = true;
                    s.setCrawl(false);
                    s.crawling = false;
                    s.pose('fall');
                    p.setFlipX(true);
                }
                p.setPosition(x, y0 + dy + (upright ? shift : 0));
            } }).then(() => {
            s.viewOverride = null;
            s.dimHeld = sh.dropping = false;
            if (!upright) { s.setCrawl(false); s.crawling = false; }
            p.body.enable = true;
            p.body.reset(x, d.dropY);
            s.takeoffY = d.dropY;
            s.grounded = false;
            sfx.at(x, d.dropY).land('carpet');
            this.cuts--;
            if (s.mode === 'scripted' && !this.cuts) s.mode = 'play';
            this.refresh();
        });
    }

    // The way out's grille gives way under her (`shaftDrop`): unlit at once, it swings down on its hinge at the slot's
    // right edge as a thing hinged falls (slow at first), a clang as it reaches the bottom, one sway back, and then it is
    // the world's grille hanging there.
    grilleSwings(x) {
        const s = this.scene, sh = this.shaft, W = s.cache.json.get('shaft').swing;
        sh.exitFalling = true;
        sh.exit.setVisible(false);
        const last = W.frames - 1;
        const sp = s.add.sprite(sh.hinge[0] - W.pivot[0], sh.hinge[1] - W.pivot[1], 'shaft-exit-swing', 0)
            .setOrigin(0).setDepth(s.DEPTH.player - 0.01);
        this.add([sp]);
        sfx.at(x, sh.hinge[1]).creak();
        rumble('bolt');
        const t = { v: 0 };
        this.tween({ targets: t, v: 1, duration: 260, ease: 'Linear', onUpdate: () => sp.setFrame(Math.min(last, Math.floor(t.v * t.v * W.frames))) })
            .then(() => {
                sfx.at(x, sh.hinge[1]).clang();
                const b = { v: 0 };
                return this.tween({ targets: b, v: 1, duration: 240, ease: 'Linear',
                    onUpdate: () => sp.setFrame(b.v < 0.25 || b.v > 0.75 ? last : last - 1) });
            })
            .then(() => {
                sp.destroy();
                sh.exitFalling = false;
                sh.hang.setAlpha(1);
            });
    }

    // --- Things in place ------------------------------------------------------------------------

    buildEnt(e) {
        const s = this.scene, D = s.DEPTH;
        const depth = this.depthFor(e.route);
        switch (e.kind) {
            case 'checkpoint': {
                // (`bare`: on a balcony, at an ajar balcony door: only the lamp, over the door. `trunk`: over a crew
                // trunk's own door, above its arrows (deck 9's arrival). `door`: a place's own door, not the crew's.)
                // (On a balcony the lamp hangs from the recess's ceiling, its top on the back wall's first row under the
                // ceiling's white edge, 110 px over the floor, by the wall, over the door's frame; it sat on the hull's edge:
                // the user, 2026-12-10.)
                const cp = e.bare ? s.addCheckpoint(e.id, e.x, e.y, { route: e.route, door: null, rise: 108, lamp: 'lamp-ceiling' })
                    : e.trunk ? s.addCheckpoint(e.id, e.x, e.y, { route: e.route, door: null, rise: TRUNK_LAMP_RISE })
                    : e.over ? s.addCheckpoint(e.id, e.x, e.y, { route: e.route, door: null })
                    : e.wall ? s.addCheckpoint(e.id, e.x, e.y, { route: e.route, door: null, rise: TRUNK_LAMP_RISE, lamp: 'lamp-ceiling', wall: e.wall })
                    : s.addCheckpoint(e.id, e.x, e.y, { route: e.route, door: e.door || 'door-crew', lower: e.lower });
                const deck = e.bare ? s.deckOfY(e.y) : [6, 7];
                if (e.route === OUTSIDE) cp.items.forEach(i => s.shellSlopes.push({ deck, gfx: i }));
                break;
            }
            case 'tangerine':
                if (e.needs && !this.met(e.needs)) this.pending.push(e);
                else this.placeTangerine(e);
                break;
            case 'item': {
                if (this.itemTaken(e)) break;
                const [type, name] = e.what.split(':');
                const key = type === 'book' ? `book-${name}` : `icon-${name}`;
                const items = [];
                let y = e.y;
                if (e.on != null) {
                    y -= e.on;              // on a piece already there
                } else if (e.route === 'inside') {
                    const table = s.add.image(e.x, e.y, 'sidetable').setOrigin(0.5, 1).setDepth(D.decor + 0.2);
                    items.push(table);
                    y -= table.height;
                }
                // (`hang`: the picture reaches that many px under what it lies on, the feather toy's cord and feathers over
                // its shelf's end; where it lies, `level`, is still the shelf's top.)
                const img = (e.frame ? this.image(e.x, y + (e.hang ?? 0), e.frame) : s.add.image(e.x, y + (e.hang ?? 0), key)).setOrigin(0.5, 1).setDepth(depth + 0.01).setFlipX(!!e.flip);
                // The near part of the furniture it is in, drawn again in front of it (`cover`: the seat's
                // near arm over the end of her massage pad). It stays when the thing is taken: the same pixels.
                if (e.cover) {
                    const c = s.add.image(e.cover.x, e.y, 'shipart', e.cover.frame).setOrigin(0.5, 1).setDepth(depth + 0.02);
                    c.setCrop(0, c.height - e.cover.rows, c.width, e.cover.rows);
                    this.add([c]);
                }
                items.push(img);
                this.add(items);
                // (`level`: where it lies, for her standing up there with it: a book on a bed. A thing
                // to find up high, on the climb's shelf, is hers only from up there: `high`.)
                const thing = { ...e, level: y, items, pick: img, high: type === 'keep' && e.on > 40 && e.from == null, interact: () => this.take(thing) };
                this.things.push(thing);
                break;
            }
            case 'cat': {
                const cat = s.addCat(e.id, e.x, e.y, e.activity, e.escape, { route: e.route, lift: e.lift ?? 0, exitX: e.exitX });
                cat.flag = e.id;
                cat.needs = e.needs;
                if (this.progress.has(e.id)) {
                    cat.gone = cat.away = true;
                    cat.sprite.setVisible(false);
                }
                break;
            }
            case 'switch': {
                const img = s.add.image(e.x, e.y, 'switch-box').setOrigin(0.5, 1).setDepth(depth);
                const label = s.add.text(e.x, e.y - 26, e.label, {
                    fontFamily: 'Verdana, sans-serif', fontSize: '5px', fontStyle: 'bold', color: '#2e222f', backgroundColor: '#f9c22b',
                    padding: { x: 1, y: 1 }, resolution: 4,
                }).setOrigin(0.5).setDepth(depth);
                this.add([img, label]);
                const thing = { ...e, items: [img, label], interact: () => {
                    if (this.progress.has(e.flag)) return false;
                    this.progress.setFlag(e.flag);
                    s.sparkle?.(e.x, e.y - 20);
                    sfx.lever();
                    return true;
                } };
                this.things.push(thing);
                break;
            }
            case 'person':
                this.people.add(e);
                break;
            case 'prop': {
                // A piece of the ship's atlas that the plan adds, in full colour: on the floor, `dy` up
                // on something, in front of her or behind.
                // (`room`: in a room behind a door, before the room's own picture: the bouquet's vase on cabin 8206's desk.)
                // (`over`: a piece standing on another prop, drawn in front of it: the forward terrace's bowl on its table.)
                // (`flight`: on a hall flight's step, behind her as the people there: deck 7's forward vases; `flight: 'rail'`: on its handrail, deck 11's bows.)
                const d = e.front ? D.player + 0.04 : e.back ? D.decor + 0.11 : e.flight === 'rail' ? D.balustrade + 0.01 : e.flight ? D.playerBehind - 0.02 : e.room ? depth : depth - (e.over ? 0.019 : 0.02);
                const img = this.image(e.x, e.y - (e.dy ?? 0), e.frame).setOrigin(0.5, 1).setDepth(d).setFlipX(!!e.flip).setAngle(e.angle ?? 0);
                if (e.front && !e.dy) s.withFoot(img);
                this.add([img]);
                this.things.push({ ...e, items: [img], img });
                break;
            }
            case 'pianist': {
                // Magnum's pianist at his grand piano (tools/build_pianist.py; the user, 2026-12-05): one picture of the
                // two, his playing loop on the scene's clock, behind her as the place's props; his music is the
                // soundscape's (`PIANO`).
                const M = s.cache.json.get('pianist-meta');
                const img = s.add.sprite(e.x - M.left, e.y + M.foot, 'pianist', 0).setOrigin(0, 1).setDepth(D.decor + 0.11);
                this.add([img]);
                this.things.push({ ...e, items: [img], img });
                s.events.on('update', time => img.active && img.setFrame(Math.floor(time * M.fps / 1000) % M.n));
                break;
            }
            case 'sitters': {
                // Magnum's three in the club chairs, facing us (row 32, tools/build_magnums.py): each one picture with their
                // chair, behind the table beside it, sipping now and then on a clock of their own (`seats`: x, the sheet's
                // row, the first sip's second, then every so many).
                const sp = e.seats.map(([x, row]) => s.add.sprite(x, e.y, 'magnums-sitters', row * 8).setOrigin(0.5, 1).setDepth(D.decor + 0.099));
                this.add(sp);
                this.things.push({ ...e, items: sp });
                s.events.on('update', time => e.seats.forEach(([, row, first, every], i) => {
                    if (!sp[i].active) return;
                    const t = time / 1000 - first, k = t < 0 ? 0 : Math.floor((t % every) * COCKTAILS.sipFps);
                    sp[i].setFrame(row * 8 + (k < 8 ? k : 0));
                }));
                break;
            }
            case 'solid': {
                // Something standing in the way that she hops (a room-service cart).
                const img = this.image(e.x, e.y, e.frame).setOrigin(0.5, 1).setDepth(depth - 0.01).setFlipX(!!e.flip);
                const zone = s.add.zone(e.x, e.y, img.width - 6, img.height - 3).setOrigin(0.5, 1);
                s.physics.add.existing(zone, true);
                this.add([img]);
                const thing = { ...e, items: [img], zone };
                this.solids.push(thing);
                this.things.push(thing);
                break;
            }
            case 'shelf': {
                // A shelf on the wall under the ceiling, on two brackets: the climb's top
                // (docs/plan-three-uses.md §4.2). She stands on it.
                const img = this.image(e.x, e.y - e.up, 'thing:wall-shelf').setOrigin(0.5, 0).setDepth(D.decor + 0.2);
                const zone = s.add.zone(e.x, e.y - e.up + 4, img.width, 4).setOrigin(0.5, 1);
                s.physics.add.existing(zone, true);
                this.add([img]);
                const thing = { ...e, items: [img], zone };
                this.solids.push(thing);
                this.things.push(thing);
                break;
            }
            case 'deskflags': {
                // Little desk flags of the cruise's ports on Shore excursions' desk, hers among them.
                const items = e.flags.map((f, i) => this.image(e.x - 18 + i * 9, e.y - e.on, `thing:flag-${f}`).setOrigin(0.5, 1).setDepth(depth + 0.01));
                this.add(items);
                this.things.push({ ...e, items });
                break;
            }
            case 'knitter': {
                // The lady knitting on her own armchair in the corridor, by her cabin's door, her basket
                // beside her with the wool in it (docs/plan-three-uses.md §4.2; the wool: ITEMS
                // `keep_wool`; the user, 2026-11-16: she had sat in her open doorway). Her door is the cabin
                // door's own picture, a little open, since 2026-11-29: wide open on a drawn room it looked enterable.
                const chair = this.image(e.x, e.y, 'thing:knit-chair').setOrigin(0, 1).setDepth(D.decor + 0.11);
                const basket = this.image(e.basket, e.y, 'thing:knit-basket').setOrigin(0.5, 1).setDepth(D.decor + 0.2);
                this.add([chair, basket]);
                this.people.add({ id: `${e.id}_who`, who: e.who, x: e.x + KNIT_SIT.dx, y: e.y - KNIT_SIT.up, route: 'inside', face: 1,
                                  idle: 'knit', layer: 'back' });
                this.things.push({ ...e, items: [chair, basket] });
                break;
            }
            case 'breakfast':
                this.movers.push(new Breakfast(this, e));
                break;
            case 'roller':
                this.movers.push(new Roller(this, e));
                break;
            case 'dog':
                this.movers.push(new Fetcher(this, e));
                break;
            case 'skimmer':
                this.movers.push(new Skimmer(this, e));
                break;
            case 'breakable': {
                // Stacked luggage, crates: the dash goes through them; otherwise they are in the way
                // (low ones can be hopped).
                if (this.save.broken.includes(e.id)) break;
                const items = [];
                let w = 0, h = 0;
                // (A piece's `rows`: those of its picture alone, a crate of two drawn on their dolly; `stays`: what is left standing there, the dolly, in nobody's way.)
                const part = (img, rows) => {
                    if (!rows) return img;
                    const f = img.frame, name = `${f.name}:${rows.join('-')}`;
                    if (!img.texture.has(name)) img.texture.add(name, f.sourceIndex, f.cutX, f.cutY + rows[0], f.cutWidth, rows[1] - rows[0]);
                    return img.setFrame(name);
                };
                if (e.stays) this.add([part(this.image(e.x, e.y, e.stays[0]), e.stays[1]).setOrigin(0.5, 1).setDepth(depth + 0.028)]);
                for (const [frame, dx, dy, rows] of e.pieces) {
                    // ("@name": drawn by the game, not a piece of the atlas.) In front of what it hides.
                    const img = part(this.image(e.x + dx, e.y - dy, frame), rows)
                        .setOrigin(0.5, 1).setDepth(depth + 0.03);
                    items.push(img);
                    w = Math.max(w, Math.abs(dx) * 2 + img.width);
                    h = Math.max(h, dy + img.height);
                }
                // (`hang`: it hangs on a string, this many px up to its foot: only it is in the way,
                // at head height; on hands and knees she passes under it.)
                // (`up`: it stands on another, that high.)
                const zone = e.hang ? s.add.zone(e.x, e.y - e.hang, w - 4, h - e.hang - 2).setOrigin(0.5, 1)
                    : e.up ? s.add.zone(e.x, e.y - e.up, w - 6, h - e.up - 3).setOrigin(0.5, 1)
                    : s.add.zone(e.x, e.y, w - 6, h - (e.inset ?? 3)).setOrigin(0.5, 1);   // (`inset`: its top that much under the picture's)
                s.physics.add.existing(zone, true);
                if (e.string) items.push(s.add.rectangle(e.x, e.y - ROOM.height, 1, ROOM.height - h + 2, 0xab947a).setOrigin(0.5, 0).setDepth(depth + 0.029));
                this.add(items);
                const thing = { ...e, items, zone };
                if (e.hang) {
                    thing.lowZone = { route: e.route, x0: e.x - w / 2 - 16, x1: e.x + w / 2 + 16, y: e.y };
                    this.low.push(thing.lowZone);
                }
                this.breakables.push(thing);
                this.things.push(thing);
                break;
            }
            case 'source': {
                // A tray to take (population §1 `source`): it always has more.
                const items = [];
                if (e.show) {
                    this.carryBox.textures();
                    // (One of the game's own pictures, or a piece of the ship's atlas.)
                    for (const [key, dy] of e.show) {
                        // (A tag, "sign:<look>:<text>", hangs from `dy` px up, in front: a delivery's cabin number.)
                        if (key.startsWith('sign:')) {
                            const [, look, text] = key.split(':');
                            items.push(sign(s, e.x, e.y - dy, text, look).setOrigin(0.5, 0).setDepth(depth + 0.04));
                            continue;
                        }
                        const img = s.textures.exists(key) ? s.add.image(e.x, e.y - dy, key) : this.image(e.x, e.y - dy, key);
                        items.push(img.setOrigin(0.5, 1).setDepth(depth + 0.03));
                    }
                    this.add(items);
                }
                // (A delivery's tray and its load are gone from the table while they are in her hands, back as a fresh one
                // if she spills it or it goes cold: the user, 2026-11-23. Its table and its tag stay.)
                // (`lift`: all of it is the one tray: the lunch on the Seven Seas' pass, the user, 2026-11-24.)
                const lifted = e.until?.startsWith('flag:dlv_')
                    ? items.filter(i => i.texture.key.startsWith('tray') || [LOADS[e.gives]?.thing, ...(LOADS[e.gives]?.stack ?? [])].includes(i.frame?.name))
                    : e.lift ? items.slice() : null;
                // (`pour`: a station she fills the load at, its middle, E anywhere along it (`reach`): the coffee's,
                // src/world/coffee.js.)
                const source = { ...e, items, lifted, x: e.pour ?? e.x, reach: e.reach ?? 22, interact: () => {
                    if (e.pour) return this.story.coffeeStation(source);
                    // (`back`: E at its place with it puts it back there: the mix's can on the cold room's shelf; the user, 2026-12-19.)
                    if (e.back && this.carry?.kind === e.gives) {
                        const [was] = this.carryBox.items, home = items[0], fly = this.image(was.x, was.y, `thing:${was.frame.name}`).setOrigin(0.5, 1).setDepth(was.depth).setFlipX(was.flipX);
                        this.add([fly]);
                        s.player.setFlipX(home.x < s.player.x);
                        this.carryBox.give();
                        home.setVisible(false);
                        s.tweens.add({ targets: fly, x: home.x, y: home.y, duration: 220, ease: 'Sine.easeInOut', onComplete: () => {
                            fly.destroy();
                            if (this.carry?.kind !== e.gives) home.setVisible(true);
                            sfx.at(home.x, home.y).thump();
                        } });
                        return true;
                    }
                    // (`when`: there to see, but hers to take only then.)
                    if (this.carry || (e.when && !this.cond(e.when))) return false;
                    this.carryBox.take(e.gives);
                    return true;
                } };
                this.things.push(source);
                break;
            }
            case 'platform': {
                // A roof she can stand on, landing from above (the hot tub's canopy); a bed in a room, there
                // only while she is in it (the maid's cabin's: `route`).
                // (`floor`: a room's floor where the deck has none, the lighting booth's over the stage: loose tangerines
                // land on it too, src/world/tangerine.js.)
                const walk = { x0: e.x0, x1: e.x1, y: e.y, route: e.route === 'inside' ? null : e.route, floor: !!e.floor };
                walk.zone = s.add.zone(e.x0, e.y, e.x1 - e.x0, 6).setOrigin(0);
                walk.zone.walk = walk;
                s.physics.add.existing(walk.zone, true);
                s.walkGroup.add(walk.zone);
                s.walks.push(walk);
                // What of the room is in front of her while she stands on it (`front`: the swan on the
                // maid's bed); on the floor she is in front of it, as of the rest of the room.
                if (e.front) {
                    walk.front = s.add.image(e.roomX, e.roomY - ROOM.height, `room-${e.front}`).setOrigin(0).setDepth(D.player + 0.01).setVisible(false);
                    this.add([walk.front]);
                    (this.bedFronts ??= []).push(walk);
                }
                break;
            }
            case 'wet':
                this.movers.push(new WetPatch(this, e));
                break;
            case 'foodgull': {
                const gulls = new FoodGulls(this, e);
                this.movers.push(gulls);
                (this.foodGulls ??= {})[e.id] = gulls;
                break;
            }
            case 'queue':
                // (`viking`: the Photo Studio's Viking, his own walker: src/world/viking.js.)
                // (`cocktails`: Magnum's waiter, his tray and its glasses: src/world/cocktails.js.)
                // (`fitter`: deck 7's atrium walk's carpet fitter and his bulge: src/world/fitter.js.)
                // (`florist`: deck 7's forward lobby's, her urns and her bouquet: src/world/florist.js.)
                // (`vrgirl`: the Arcade's, boxing in a VR headset: src/world/vrgirl.js.)
                // (`polisher`, `filmer`: deck 8's steward polishing the handrail and the gent filming the atrium:
                // src/world/polisher.js, src/world/filmer.js; `flamingo`, its flamingo dad: src/world/flamingo.js; `capekid`, deck 9's
                // kid in a towel cape: src/world/capekid.js; `scooter`, deck 9's holiday granny on her scooter: src/world/scooter.js; `bird`, deck 12's birdwatcher: src/world/birdwatcher.js; `taichi`, deck 12's
                // tai chi class: src/world/taichi.js; `fan`, Champs' fan with the foam finger: src/world/fan.js; `violin`, Le Bistro's violinist: src/world/violinist.js.)
                this.movers.push(e.buffet ? new Buffet(this, e) : e.viking ? new VikingRound(this, e) : e.cocktails ? new Cocktails(this, e) : e.florist ? new Florist(this, e) : e.barwaitress ? new BarWaitress(this, e) : e.reader11 ? new Reader11(this, e) : e.fitter ? new Fitter(this, e) : e.vrgirl ? new VrGirl(this, e) : e.polisher ? new Polisher(this, e) : e.filmer ? new Filmer(this, e) : e.bird ? new Birdwatcher(this, e) : e.taichi ? new TaiChi(this, e) : e.fan ? new Fan(this, e) : e.violin ? new Violinist(this, e) : e.flamingo ? new Flamingo(this, e) : e.guest ? new Guest(this, e) : e.domeman ? new DomeMan(this, e) : e.capofficer ? new CapOfficer(this, e) : e.capekid ? new CapeKid(this, e) : e.scooter ? new Scooter(this, e) : e.golfer ? new Golfer(this, e) : e.measurer ? new Measurer(this, e) : e.waltz ? new Waltz(this, e) : e.twist ? new Twist(this, e) : e.band ? new ElasticBand(this, e) : e.planes ? new PaperPlanes(this, e) : new Queue(this, e));
                break;
            case 'trays':
                this.movers.push(new Trays(this, e));
                break;
            case 'bliss':       // (Bliss's room, its stage's lights and the lady on its sofa: src/world/bliss.js.)
                this.movers.push(this.bliss = new Bliss(this, e));
                break;
            case 'halls':       // (The stair and lift halls' backs and pictures: src/world/halls.js.)
                stairHalls(this, e);
                break;
            case 'roompicture': // (A room whose whole back is one still picture: src/world/roompicture.js.)
                roomPicture(this, e);
                break;
            case 'spinnaker':   // (The Spinnaker Lounge's room and its bandstand's lights: src/world/spinnaker.js.)
                this.movers.push(this.spinnaker = new Spinnaker(this, e));
                break;
            case 'rounds':
                this.movers.push(new Rounds(this, e));
                break;
            case 'robot': {
                const robot = new Robot(this, e);
                this.movers.push(robot);
                this.robots = [...(this.robots ?? []), robot];
                break;
            }
            case 'gull':
                this.movers.push(new Gull(this, e));
                break;
            case 'owlgull':
                this.movers.push(new OwlGull(this, e));
                break;
            case 'light':
                this.movers.push(new SwingLight(this, e));
                break;
            case 'lookout':
                this.movers.push(new Lookout(this, e));
                break;
            case 'porthole':
                this.things.push({ ...e, items: [this.porthole(e.x, e.y - e.up)], reach: 16, interact: () => this.lookOutOf(e) });
                break;
            case 'delivery': {
                // A delivery's cabin (plan-the-rest §5 3.2): E there with its load in her hands, a knock, the door opens a
                // crack and a hand takes it in, a heart; then what it pays (`book`). Its number on a plate on the door.
                // (On the wall beside the door, past its frame on the side away from its handle, as a ship's cabin
                // numbers are: on the door it covered the door's own small plate.)
                // (Cabin 8206's brass number, at its place by the door: every room number looks the same, the user,
                // 2026-12-11; it was a steel plate, `plateUp` px up.)
                const plate = s.cabinNumber(e.x, e.y, e.number).setDepth(D.decor + 0.25);
                this.add([plate]);
                // (Its reach wider while someone waits at it to take the load from her hands: deck 10's guest of 10230, E from
                // where she hands it over, a pace from him; the user, 2026-12-12: "it only works when I'm too close to him".)
                const world = this;
                const thing = { ...e, items: [plate], get reach() { return world.movers.reduce((r, m) => m.reachFor?.(e) ?? r, 18); }, interact: () => {
                    // (The pillows only whole: a slid-off one is picked up first.)
                    if (this.carry?.kind !== e.load || this.delivering || this.carryBox.fallen) return false;
                    this.delivering = true;
                    // (A delivery someone takes from her hands, waiting at the door for it: deck 10's guest of 10230 and his tea,
                    // src/world/guest.js; the user, 2026-12-12.)
                    const taker = this.movers.find(m => m.takes?.(e));
                    if (taker) {
                        taker.take(e);
                        return true;
                    }
                    // (She stands still holding it out, her hands up, until the hand at the door has it: the user,
                    // 2026-11-23, they had dropped as the load left her carrying.)
                    const p = s.player;
                    s.mode = 'scripted';
                    s.script = null;
                    p.body.setVelocity(0, 0);
                    // (A step from the door on its gap's side first, facing it; a hand takes the load by its end and pulls it in
                    // past the door frame: the user's NH, 2026-12-11, the vase's first, then every delivery's.)
                    this.story.stepTo(e.x + HANDOVER.stand, true).then(() => {
                        s.pose('stand');
                        this.carryBox.update();
                        const held = this.carryBox.items.map(i => this.image(i.x, i.y, i.texture.key === 'things' ? `thing:${i.frame.name}`
                            : `@${i.texture.key}`).setOrigin(0.5, 1).setDepth(i.depth).setFlipX(i.flipX));
                        this.add(held);
                        this.carryBox.give();
                        sfx.at(e.x, e.y).knock();
                        s.time.delayedCall(450, () => this.handPulls(e.x, e.y, held, () => {
                            // (The pillows' thank-you is instead of the heart: the user, 2026-11-23.)
                            if (!e.thanks) this.story.heart?.(e.x, e.y - 80);
                            this.progress.setFlag(e.flag);
                            this.delivering = false;
                            if (e.book) s.time.delayedCall(700, () => this.giveBook(e.book));
                            this.refresh();
                        }, () => {
                            // (Taken: her hands down, hers again; the pillows' thanks from the gap, and a tangerine tossed out of
                            // it to her, caught where she stands, as deck 10's towel animals' guest: the user, 2026-12-13.)
                            const hers = () => { if (s.mode === 'scripted') { s.mode = 'play'; s.pose('stand'); } };
                            if (e.thanks) this.thanks(e.x - 11, e.y);
                            if (!e.tangerine) return hers();
                            s.pose('stand');
                            this.story.towelThanks(e.x, e.y, e.tangerine).then(hers);
                        }));
                    });
                    return true;
                } };
                this.things.push(thing);
                break;
            }
            case 'spill':
                // (The casino's chip machine: the lady on its stool pulls it, and its wins pour chips: src/world/chips.js.)
                this.movers.push(new ChipMachine(this, e));
                break;
            case 'mop':
                this.movers.push(new Mop(this, e));
                break;
            case 'wrongcolour':
                this.movers.push(new WrongColour(this, e));
                break;
            case 'barbell':
                this.movers.push(new Barbell(this, e));
                break;
            case 'sneezer':
                this.movers.push(new Sneezer(this, e));
                break;
            case 'hatpair':
                this.movers.push(new HatPair(this, e));
                break;
            case 'popcorn':
                this.movers.push(new Popcorn(this, e));
                break;
            // (Deck 6's fill: 60 the Library's cleaner and her dust, 75 the deckhand's hose, 76 the reader's paper; 13 the
            // binoculars on the promenade's sill, by E.)
            case 'duster':
                this.movers.push(new Duster(this, e));
                break;
            case 'hose':
                this.movers.push(new Hose(this, e));
                break;
            case 'reader':
                this.movers.push(new Reader(this, e));
                break;
            case 'binoculars': {
                // (In front of her: she stands behind them, facing us, as she looks through them; the user's D5, 2026-12-02:
                // "Place her behind the binoculars in terms of depth". Under the promenade's railing, +0.04.)
                const img = this.scene.add.image(e.x, e.y - e.up, 'things', 'binoculars-sill').setOrigin(0.5, 1).setDepth(this.scene.DEPTH.player + 0.02);
                this.add([img]);
                this.things.push({ ...e, items: [img], reach: 16, interact: () => this.lookThrough(e) });
                break;
            }
            case 'balloons':
                this.movers.push(new Balloons(this, e));
                break;
            case 'painting':
                this.movers.push(new GalleryPainting(this, e));
                break;
            case 'darter':
                this.movers.push(new Darter(this, e));
                break;
            case 'stack':
                this.movers.push(new TowelStack(this, e));
                break;
            case 'sprinkler':
                this.movers.push(new Sprinkler(this, e));
                break;
            case 'wade':
                this.movers.push(new GarmentRail(this, e));
                break;
            case 'siege':
                this.movers.push(new PillowSiege(this, e));
                break;
            case 'sparker':
                this.movers.push(new Sparker(this, e));
                break;
            case 'lampsparker':
                this.movers.push(new LampSparker(this, e));
                break;
            case 'blaster':
                this.movers.push(new Blaster(this, e));
                break;
            case 'hurry':
                this.movers.push(new Hurry(this, e));
                break;
            // Deck 10's linen cart, the towel animals (src/world/towelart.js), washed at rest as the corridor's props are.
            case 'towelcart': {
                const img = this.image(e.x, e.y, 'thing:linen-cart').setOrigin(0.5, 1).setDepth(D.props);
                this.add([img]);
                const thing = { ...e, items: [img], reach: TOWELS.reach, rest: { k: TOWELS.wash, wall: 0xe9dfcc }, interact: () => this.story.towelCart(thing) };
                // (One animal until her next respawn: the user, 2026-12-13.)
                thing.respawned = () => { thing.used = false; };
                this.things.push(thing);
                break;
            }
            case 'hider':
                this.movers.push(new HideGirl(this, e));
                break;
            case 'shuttle':
                this.movers.push(new Shuttle(this, e));
                break;
            case 'tech':
                this.movers.push(new TechRound(this, e));
                break;
            case 'sleeper':
                this.movers.push(new Sleeper(this, e));
                break;
            case 'towelwar':
                this.movers.push(new TowelWar(this, e));
                break;
            case 'doorjet':
                this.movers.push(new DoorJet(this, e));
                break;
            case 'blender':
                this.movers.push(new Blender(this, e));
                break;
            case 'cork':
                this.movers.push(new Cork(this, e));
                break;
            case 'cards':
                this.movers.push(new CardSharp(this, e));
                break;
            case 'entourage':
                this.movers.push(new Entourage(this, e));
                break;
            case 'tarp':
                this.movers.push(new Tarp(this, e));
                break;
            case 'conga':
                this.movers.push(new Conga(this, e));
                break;
            case 'choir': {
                // (Deck 8 forward's choir door, the user, 2026-12-09: src/world/choir.js.)
                const c = new Choir(this, e);
                this.movers.push(c);
                this.choirs = [...(this.choirs ?? []), c];
                this.things.push(c.thing);
                break;
            }
            case 'dolly':
                this.movers.push(new Dolly(this, e));
                break;
            case 'perfume':
                this.movers.push(new Perfume(this, e));
                break;
            case 'hammock':
                new Hammock(this, e);
                break;
            case 'swingdoor':
                this.movers.push(new SwingDoor(this, e));
                break;
            case 'dnd':
                this.movers.push(new DndDoor(this, e));
                break;
            case 'sportsbar':
                this.movers.push(new SportsBar(this, e));
                break;
            case 'stairfan':
                this.movers.push(new StairFan(this, e));
                break;
            case 'sofa':
                this.movers.push(new StuckSofa(this, e));
                break;
            case 'diner':
                this.movers.push(new Diner(this, e));
                break;
            case 'washie':
                this.movers.push(new Washie(this, e));
                break;
            case 'carpenter':
                this.movers.push(new Carpenter(this, e));
                break;
            case 'bedsheet':
                // (Deck 10's bedmaker shaking out a sheet in her doorway: src/world/bedsheet.js.)
                this.movers.push(new Bedsheet(this, e));
                break;
            case 'opendoor': {
                // A cabin door standing open, in a cabin door's place (region 5): a party's, with its
                // balloons out in the corridor; a made-up cabin's, the sea in its window.
                const items = [];
                if (e.what === 'open') {
                    // (Open and nothing more, as the cabin being made up's door was, its bedmaker in the doorway: deck 10, 10F.
                    // Washed as the corridor's doors are: she cannot go in.)
                    items.push(s.add.image(e.x, e.y, 'shipart', 'door-cabin-ajar-bg').setOrigin(0.5, 1).setDepth(D.decor + 0.1));
                } else if (e.what === 'sea') {
                    items.push(s.add.image(e.x, e.y, 'peek-sea').setOrigin(0.5, 1).setDepth(D.decor + 0.1));
                } else if (e.what === 'ajar') {
                    // A cabin door a little open and nothing more, washed as the corridor's doors are: the knitting
                    // lady's, behind her chair (case 'knitter'; the user, 2026-11-29).
                    items.push(s.add.image(e.x, e.y, 'shipart', 'door-cabin-ajar-bg').setOrigin(0.5, 1).setDepth(D.decor + 0.1));
                } else {
                    items.push(s.add.image(e.x, e.y, 'shipart', 'door-cabin-ajar').setOrigin(0.5, 1).setDepth(D.decor + 0.1));
                    // (The generated balloons, as the drift on the floor is, `Balloons` in src/world/movers.js: the user, 2026-11-28,
                    // "all of the balloons should match".)
                    // Its bunch tied to the door handle's lever, the lever over its strings, its mount behind them (the user,
                    // 2026-11-28); it sways about the knot, on the lever: (11, 38) in the door's picture, 34 x 74 stood by its
                    // foot's middle (tools/build_balloons.py's `HANDLE`; 2 px left of its middle, the user's placing).
                    const tied = s.add.image(e.x - 6, e.y - 35, 'balloon-bunch').setOrigin(0.5, 1).setDepth(D.decor + 0.15);
                    s.tweens.add({ targets: tied, angle: { from: -2, to: 2 }, duration: 1300, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
                    const handle = s.add.image(e.x - 17 + 10, e.y - 74 + 37, 'balloon-handle').setOrigin(0, 0).setDepth(D.decor + 0.16);
                    items.push(tied, handle);
                    // Two loose ones up against the ceiling, their strings hanging.
                    for (const [dx, c] of [[-22, 'yellow'], [52, 'green']]) {
                        items.push(s.add.image(e.x + dx, e.y - 128, `balloon-float-${c}`).setOrigin(0.5, 0).setDepth(D.decor + 0.14));
                    }
                }
                this.add(items);
                this.things.push({ ...e, items });
                // (The party over for the night from the catch: its door shut, a cabin door as its neighbours are, washed as
                // they are (`drawCabinDoors`); the user, 2026-12-05.)
                if (e.what === 'party' && e.until) {
                    const shut = s.add.image(e.x, e.y, 'shipart', 'door-cabin-bg').setOrigin(0.5, 1).setDepth(D.decor + 0.1);
                    this.add([shut]);
                    this.things.push({ id: `${e.id}_shut`, x: e.x, y: e.y, route: 'inside', items: [shut], after: e.until });
                }
                break;
            }
            case 'low': {
                // Something she must crawl under or through (a blanket fort): solid above her on
                // hands and knees; its picture, if it has one, in front of her.
                const zone = s.add.zone(e.x, e.y - 30, e.x1 - e.x0, 98).setOrigin(0.5, 1);
                s.physics.add.existing(zone, true);
                this.low.push({ route: e.route, x0: e.x0 - 18, x1: e.x1 + 18, y: e.y });
                const py = e.y + (e.dy ?? 0);      // (its pictures `dy` px lower: the fort 1, the user, 2026-11-27)
                const items = e.frame ? [s.withFoot(this.image(e.x, py, e.frame).setOrigin(0.5, 1).setDepth(D.player + 0.04))] : [];
                // (Its picture's far parts behind her, `<thing>-back` where the atlas has one: the fort's tunnel mouths'
                // dark slots, so that at a mouth she is in it, as at the linen room's shaft; the user, 2026-11-26.)
                const back = e.frame?.startsWith('thing:') ? `${e.frame.slice(6)}-back` : '';
                if (back && s.textures.get('things').has(back))
                    items.push(s.withFoot(s.add.image(e.x, py, 'things', back).setOrigin(0.5, 1).setDepth(D.player - 0.02)));
                this.add(items);
                const thing = { ...e, items, zone };
                this.lows.push(thing);
                this.things.push(thing);
                break;
            }
            case 'claw': {
                // The Arcade's claw machine (population: `CLAW_MACHINES`; the user's play-test, 7, 2026-12-09): its own
                // picture, E plays it on its close-up, its toy car the prize (src/world/claw.js).
                this.movers.push(new ClawMachine(this, e));
                break;
            }
            case 'jackpot': {
                // The jackpot machine (population: `sec_jackpot`; remade as the secrets' refinement 16, the user,
                // 2026-12-06, its glint taken off: it is a secret, shown by its pulse alone): E, once: she pulls its
                // lever, its reels stop on three tangerines, its lights and bells, and it pays them out of its tray
                // (src/world/jackpot.js; tangerines that need its flag).
                const machine = new Jackpot(this, e);
                this.movers.push(machine);
                this.jackpot = machine;
                const thing = { ...e, items: [], reach: 16, until: `flag:${e.flag}`, interact: () => machine.pull() };
                this.things.push(thing);
                break;
            }
            case 'picture':
            case 'engraving': {
                // A picture (§6.1.11): a framed picture in a secret place; E opens it full screen. (And the lighting
                // catwalk's engraving, secret 22: E opens its close-up the same way.)
                if (e.kind === 'picture' && !PICTURES.includes(e.id)) console.error(`a picture not in PICTURES (src/config.js): ${e.id}`);
                this.library.textures();
                // (its own picture small in a frame, where it has one: `thumb-<id>`; the gold frame with a heart otherwise;
                // or, `art`, a picture standing on the floor: deck 8's first balcony's painting on its easel, behind the
                // balcony's glass front and her, the user, 2026-12-02)
                // (or `inroom`, nothing of its own: it is drawn into the room's picture, the lighting catwalk's words
                // scratched into its handrail; E shows `view`, a close-up, not a photo, so no gold frame)
                // (or `piece`, the map's own piece on the wall is its picture, pulsing by src/highlight.js's PIECES: deck
                // 7's forward plaque wall, row 90, the user's watercolour small in the certificate's place, `plaque-reader`;
                // `level` its height, where the pulse finds it)
                const img = e.inroom || e.piece ? null : e.art
                    ? s.add.image(e.x, e.y, e.art).setOrigin(0.5, 1).setDepth(s.DEPTH.player - 0.01)
                    : s.add.image(e.x, e.y - (e.dy ?? 56), s.textures.exists(`thumb-${e.id}`) ? `thumb-${e.id}` : 'photo-frame')
                        .setDepth(depth + 0.01);
                // (`stop`: she is stopped in front of it, as at her crew cabin's mirror: a wall that far aft of it.)
                if (e.stop) s.addRouteWall(e.x + e.stop, -1, e.y, e.route);
                if (img) this.add([img]);
                this.things.push({ ...e, ...(e.piece ? { level: e.y - e.dy } : {}), items: img ? [img] : [], reach: e.stop ? e.stop + 4 : 16, interact: () => {
                    this.cut(async () => {
                        if (e.inroom) s.player.setFlipX(e.x < s.player.x);
                        // (A picture has no chime: E opens it the same every time, the user, 2026-12-05; still
                        // recorded, for the win screen's Pictures row. The engraving is a secret: its chime, once.)
                        this.secretFound(e.id);
                        await this.library.panel(e.view ?? `photo-${e.id}`);
                        if (!this.save.seen.includes(e.id)) {
                            this.save.seen.push(e.id);
                            writeSave(this.save);
                        }
                    });
                    return true;
                } });
                break;
            }
            case 'quirk': {
                // A moment of hers with no reward (§6.1.11): E on the thing, or standing still by it.
                const thing = { reach: 20, ...e, items: [], quirk: true };
                // (A small thing of its own, `frame`: the Medical Center's bell, its eye chart, its scale.)
                if (e.frame) {
                    thing.items = [this.image(e.x, e.y - (e.up ?? 0), e.frame).setOrigin(0.5, 1).setDepth(depth)];
                    this.add(thing.items);
                }
                if (e.trigger === 'E') thing.interact = () => this.quirk(thing);
                // (The lighting booth's console: the bar of lamps it raises, src/world/lampbar.js.)
                if (e.gag === 'lampbar') this.movers.push(this.lampBar = new LampBar(this, thing));
                // (The Photo Gallery's cat photo: its picture and its round, src/world/catphoto.js.)
                if (e.gag === 'catphoto') {
                    this.catPhoto = new CatPhoto(this, thing);
                    this.movers.push(this.catPhoto);
                }
                this.things.push(thing);
                break;
            }
            case 'sign': {
                // A plate by a door (brass, its name), a notice, a plaque, words painted on the wall: the
                // looks of src/signs.js; the brass name plates are still text.
                const text = SIGN_LOOKS[e.style] ? sign(s, e.x, e.y - (e.dy ?? 52), e.text, e.style) : s.add.text(e.x, e.y - (e.dy ?? 52), e.text, {
                    fontFamily: 'Verdana, sans-serif', fontSize: `${e.size ?? 5}px`, fontStyle: 'bold', align: 'center',
                    color: '#45293f', backgroundColor: '#d9a43b',
                    padding: { left: 2, right: 2, top: 1, bottom: 1 }, resolution: 4, wordWrap: e.wrap ? { width: e.wrap } : undefined,
                });
                // (`front`: a card hung on a rope that stands among the props, in front of its posts as a flight's is.)
                // (In a room, over its picture: the Medical Center's.)
                text.setOrigin(0.5).setDepth(e.route === OUTSIDE ? D.exterior + 0.09 : e.front ? D.props + 0.01 : e.route === 'inside' ? D.decor + 0.25 : depth - 0.005);
                this.add([text]);
                this.things.push({ ...e, items: [text] });
                break;
            }
            case 'push': {
                const img = this.image(e.x, e.y, e.frame).setOrigin(0.5, 1).setDepth(depth + 0.02);
                this.add([img]);
                const done = () => !e.flag || this.progress.has(e.flag);
                const goal = e.goal ?? e.max;       // (the end it is pushed to: the linen room's rolls forward, to its `min`)
                const x = done() ? goal : e.x;
                // (`tall`: jammed in a doorway, it fills it until it is free; "top": it stands by the
                // wall, she walks past it, and only its rim holds her when she jumps onto it; "rim": in her way, solid, she
                // stands on its rim, the linen room's laundry cart.)
                const top = e.tall === 'top' || e.tall === 'rim', block = e.tall === 'rim';
                const rim = top ? (this.data.linen?.cartTop ?? 36) : img.height - 4;
                // (`wall`: a wall to the ceiling until that flag is set, whatever its kind: the linen room's cart with its
                // stack of pillows, "We cannot jump past it, or on top of it", the user, 2026-11-24.)
                const walled = !!e.wall && !this.progress.has(e.wall);
                // (`block`: px it reaches forward and aft of its middle: the steward pulling at his trolley is in her way too.)
                const [fore, aft] = e.block ?? [(img.width - 4) / 2, (img.width - 4) / 2], at = to => to + (aft - fore) / 2;
                const zone = s.add.zone(at(x), e.y, fore + aft, (e.tall === true && !done()) || walled ? 128 : rim).setOrigin(0.5, 1);
                s.physics.add.existing(zone, true);
                img.x = x;
                // (A tall one, free: too tall to hop, it stands back against the wall, out of her
                // way: the steward's trolley, the user, 2026-11-17.)
                const aside = () => { zone.aside = true; zone.body.enable = false; img.setDepth(D.decor + 0.11); };
                if (e.tall === true && done()) aside();
                const thing = { ...e, x, items: [img], zone, width: img.width - 4, min: e.min, max: e.max, goal, sides: e.sides ?? 0, top, block, rim,
                    unwall: () => { zone.setSize(img.width - 4, rim); zone.body.updateFromGameObject(); },
                    moveTo: to => {
                        thing.x = img.x = to;
                        zone.x = at(to);
                        // (`doors`: a round with stops, over when its last delivery is: `release`, src/world/steward.js.)
                        if (to === goal && e.flag && !e.doors && !this.progress.has(e.flag)) thing.release();
                        zone.body.updateFromGameObject();
                    },
                    release: () => {
                        // Free of the doorway: it stands in the corridor, low enough to hop; a
                        // tall one stands back against the wall.
                        zone.setSize(img.width - 4, rim);
                        if (e.tall === true) aside();
                        this.progress.setFlag(e.flag);
                        if (s.pushing === thing) { s.pushing = null; s.mode = 'play'; }
                        zone.body.updateFromGameObject();
                    } };
                this.pushables.push(thing);
                this.things.push(thing);
                break;
            }
        }
    }

    itemTaken(e) {
        const [type, name] = e.what.split(':');
        if (type === 'keep') return this.save.keeps.includes(e.what);
        if (type === 'verb') return this.save.verbs.includes(name);
        if (type === 'book') return !!this.save.books[name];
        return this.save.items.includes(name) || this.save.seen.includes(e.id);
    }

    placeTangerine(e) {
        const s = this.scene, D = s.DEPTH;
        if (this.save.collected.includes(e.id)) return;
        let y = e.y;
        if (e.on === 'table') {
            if (e.first) {
                const out = e.route === OUTSIDE;
                const table = out ? s.add.image(e.x + 4, e.y, 'shipart', 'outdoor-table').setOrigin(0.5, 1).setDepth(D.exterior + 0.1)
                    : s.add.image(e.x + (e.id.includes('#') ? 4 : 0), e.y, 'sidetable').setOrigin(0.5, 1).setDepth(D.decor + 0.2);
                this.add([table]);
                if (out) this.things.push({ id: `${e.id}-table`, x: e.x, y: e.y, route: OUTSIDE, items: [table] });
            }
            // (On its top: a side table's is its picture's top row.)
            y -= e.route === OUTSIDE ? 24 : s.textures.get('sidetable').getSourceImage().height;
        } else {
            y -= e.on;
        }
        // (`nx`, `ny`: the tangerine alone moved on its table, px aft and down: `TANGERINE_NUDGE`.)
        const tt = s.addTangerine(e.id, e.x + (e.nx || 0), y + (e.ny || 0), e.route);
        // (Out of a crate just broken: it hops out and waits a moment on the floor before it is hers.)
        if (tt && this.popping && e.needs === `broken:${this.popping.id}`) this.popping.tangerine(tt);
    }

    // E at a pickup: a verb, a book, a pocket item. (Nothing says how a verb is used: no hint
    // pops up anywhere in the game, finding out is part of it: the user, 2026-11-14.)
    take(thing) {
        const s = this.scene;
        const [type, name] = thing.what.split(':');
        if (type === 'verb') {
            // (The grip socks and the parasol show at the HUD's top right as their close-up closes: src/hud.js.)
            s.hud?.expect(name);
            this.progress.learn(name);
            this.closeup(name, () => s.hud?.release(name));
        } else if (type === 'book') {
            // (The books' count shows, or goes up, as its cover closes, as a found thing's does.)
            s.hud?.expect('book');
            this.library.got(name);
            this.sparkle(thing.x, thing.pick.y - 6, 0xf68181);
            this.cover(name, () => s.hud?.release('book'));
        } else if (type === 'keep') {
            // (Its kind's count shows, or goes up, as its close-up closes: src/hud.js.)
            const kind = thing.what.split(':')[1];
            s.hud?.expect(kind);
            this.save.keeps.push(thing.what);
            this.sparkle(thing.x, thing.pick.y - 4, 0xf9c22b);
            this.closeup(thing.what.split(':')[2], () => s.hud?.release(kind));
        } else {
            // (A thing in her pocket shows on the HUD as its close-up closes.)
            s.hud?.expect(name);
            this.save.items.push(name);
            this.closeup(name, () => s.hud?.release(name));
        }
        thing.done = true;
        thing.pick.destroy();
        thing.items = thing.items.filter(i => i !== thing.pick);
        if (type !== 'verb') sfx.take();
        writeSave(this.save);
        this.refresh();
        return true;
    }

    // A thing to find handed to her (the dog's owner's tennis ball): `what` is "keep:<whose>:<name>".
    // (`quiet`: its arrival already had its sparkle and sound, `tossOver`'s.)
    giveKeep(what, x, y, { quiet = false } = {}) {
        if (this.save.keeps.includes(what)) return;
        const kind = what.split(':')[1];
        this.scene.hud?.expect(kind);
        this.save.keeps.push(what);
        if (!quiet) {
            sfx.take();
            this.sparkle(x, y, 0xf9c22b);
        }
        writeSave(this.save);
        this.refresh();
        this.closeup(what.split(':')[2], () => this.scene.hud?.release(kind));
    }

    // A thing she has just got, seen close (the user, 2026-11-19: "A and C"): its picture
    // (tools/build_closeups.py, the world's pixel size) in the middle of the screen over a dim, a warm
    // light behind it; she holds still and nothing touches her (`scene.viewing`) until any key. Every
    // thing to find and every key card; the books' covers the same way (`cover()`). The
    // playtests skip it (`window.__skipCloseups`) but where it is what they check. `then(dim)`: called
    // as it starts to close (or at once, with none shown), with what lies lowest in it: the HUD's card
    // flies out from behind it.
    // (`texture`, `dim`, `shadow`, `glow`: a picture of its own, the dim's alpha, a faint shadow, the light's scale.)
    closeup(frame, then = null, opts = {}) {
        const s = this.scene, texture = opts.texture ?? 'closeups';
        const pictured = texture === 'closeups' ? s.textures.get('closeups').has(frame) : s.textures.exists(texture);
        if (window.__skipCloseups || !pictured) {
            then?.();
            return;
        }
        this.cut(() => this.showCloseup(frame, then, opts));
    }

    // The close-up itself, until a key closes it (a promise): by default any key after a moment; `closeOn(state)` and
    // `after` (ms) for another set (a book's cover seen again from the row: a direction or Esc, `Library.choose()`).
    showCloseup(frame, then = null, { texture = 'closeups', dim: dimAlpha = 0.62, shadow = false, glow: glowScale = 1,
        closeOn = null, after = 450 } = {}) {
        const s = this.scene;
        if (!s.textures.exists('closeup-glow')) {
            const size = 360, c = s.textures.createCanvas('closeup-glow', size, size), ctx = c.getContext();
            const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
            g.addColorStop(0, 'rgba(255, 240, 214, 0.62)');
            g.addColorStop(0.45, 'rgba(255, 240, 214, 0.32)');
            g.addColorStop(1, 'rgba(255, 240, 214, 0)');
            ctx.fillStyle = g;
            ctx.fillRect(0, 0, size, size);
            c.refresh();
        }
        return new Promise(resolve => {
            s.viewing = true;
            const cx = VIEW.width / 2, cy = VIEW.height / 2;
            const dim = s.add.rectangle(0, 0, VIEW.width, VIEW.height, 0x0d1422, dimAlpha).setOrigin(0);
            const glow = s.add.image(cx, cy, 'closeup-glow').setScale(glowScale);
            const pic = s.add.image(cx, cy, texture, frame).setScale(texture === 'closeups' ? CLOSEUP_SCALE[frame] ?? 2 : 2);
            const all = [dim, glow];
            // (a book's faint shadow, 4 px down and right)
            if (shadow) all.push(s.add.rectangle(cx + 4, cy + 4, pic.width * 2, pic.height * 2, 0x000000, 0.35));
            all.push(pic);
            s.uiLayer.add(all);
            s.tweens.add({ targets: all, alpha: { from: 0, to: 1 }, duration: 200 });
            const close = () => {
                then?.(dim);
                s.tweens.add({ targets: all, alpha: 0, duration: 160, onComplete: () => {
                    all.forEach(o => o.destroy());
                    s.viewing = false;
                    resolve();
                } });
            };
            // Any key, after a moment (so the E that took it does not close it at once).
            const any = i => i.activatePressed || i.jumpPressed || i.leftPressed || i.rightPressed || i.escapePressed
                || i.startPressed || i.dashPressed || i.throwPressed || i.upPressed || i.downPressed;
            s.time.delayedCall(after, () => {
                const poll = () => {
                    if ((closeOn ?? any)(s.controls.state)) {
                        s.events.off('postupdate', poll);
                        close();
                    }
                };
                s.events.on('postupdate', poll);
            });
        });
    }

    // A book given to her (the honeymooners' thanks): hers to carry to the Library.
    // (`then`: once its cover is put away.)
    giveBook(n, then = null) {
        this.scene.hud?.expect('book');
        this.library.got(n);
        writeSave(this.save);
        this.refresh();
        this.cover(n, () => { this.scene.hud?.release('book'); then?.(); });
    }

    // A book she has just got, its cover seen close (plan-the-rest §2.3; the user, 2026-11-18: "the screen is dimmed
    // slightly, a generated book cover is shown in the center of the screen with the title and author"): her own
    // copy's cover (tools/build_covers.py) at 2x over a lighter dim than a found thing's, with the same warm light
    // behind it (the user's B of two, 2026-11-22), until any key. A book is got once, so each cover shows once.
    // (`then`: as it starts to close, the HUD's count let on.)
    cover(n, then = null) {
        this.closeup(undefined, then, Library.COVER(n));
    }

    // Cabin 8206 seen close (the user, 2026-11-22), at 2x over the dim, until any key: `desk`, the bare desk and on it
    // each of her things and his she has found; `bed`, Bumbot asleep on the bed on the day after and his things round
    // him. Each in its place (`assets/ship/<scene>/`, tools/build_desk.py); nothing found yet, the bare picture.
    seenClose(scene) {
        const s = this.scene;
        if (s.viewing) return false;
        const [list, whose] = scene === 'bed' ? [BED_THINGS, /^keep:cat:/] : [DESK_THINGS, /^keep:(her|him):/];
        const found = list.filter(k => this.save.keeps.some(w => w.endsWith(`:${k}`) && whose.test(w)));
        const bare = s.textures.get(`${scene}-bare`).getSourceImage(), A = s.cache.json.get(`${scene}-arrangement`);
        if (s.textures.exists(`${scene}-seen`)) s.textures.remove(`${scene}-seen`);
        const tex = s.textures.createCanvas(`${scene}-seen`, bare.width, bare.height), ctx = tex.getContext();
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(bare, 0, 0);
        for (const t of A.things.filter(t => found.includes(t.key)).sort((a, b) => a.z - b.z)) this.drawArranged(ctx, t, A.smooth !== false);
        tex.refresh();
        s.viewing = true;
        // (She held while it shows: the key that closes it is not also her jump or her dash.)
        this.cut(() => this.library.panel(`${scene}-seen`, { scale: 2 }).then(() => { s.viewing = false; }));
        return true;
    }

    // One thing of the desk or the bed as the user arranged it (tools/arrange.html, 2026-12-02; assets/ship/<scene>/
    // arrangement.json): its close-up, `h` px high, its middle at (x, y), turned `angle` degrees, mirrored by `flip`, shrunk
    // smoothly or by nearest px. Drawn as the editor draws it, so the scene is what the user saw there.
    drawArranged(ctx, t, smooth = true) {
        const atlas = this.scene.textures.get('closeups'), f = atlas.get(t.key);
        const w = f.cutWidth * t.h / f.cutHeight;
        ctx.save();
        ctx.imageSmoothingEnabled = smooth;
        ctx.imageSmoothingQuality = 'high';
        ctx.translate(t.x, t.y);
        ctx.rotate((t.angle || 0) * Math.PI / 180);
        if (t.flip) ctx.scale(-1, 1);
        ctx.drawImage(atlas.getSourceImage(), f.cutX, f.cutY, f.cutWidth, f.cutHeight, -w / 2, -t.h / 2, w, t.h);
        ctx.restore();
    }

    // The scripted places that are not rooms: the pool's hatch, the stage's trap door, the linen
    // room's chute.
    buildSpecials() {
        const s = this.scene, D = s.DEPTH;
        this.buildPoolPieces();
        const linen = this.rooms.linen;
        if (linen) {
            // (Her own cabin's door is a checkpoint: population §2.5, `cp_8206`.)
            const own = s.rooms.find(r => r.route === 'cabin');
            if (own) s.addCheckpoint('cp_8206', own.door, own.floor, { door: null });
            // Its desk (the cabin picture's columns 92 to 128): E there shows it close, her things and his on it as she
            // finds them (the user, 2026-11-22: the room has no space for the eight at the game's size).
            // (Any time she is in the cabin, whatever the story's moment, Bumbot in her arms too: `look`; the user.)
            if (own) this.things.push({ id: 'desk', x: own.door - 59 + 110, y: own.floor, route: 'cabin', items: [], reach: 16, look: true,
                interact: () => this.seenClose('desk') });
            // The laundry chute's hatch, low in the wall by the door (drawn in the room's picture):
            // E, and down she goes to the laundry on deck 4 (population: `scn_chute`).
            this.things.push({ id: 'chute', x: this.data.linen.chuteX, y: linen.floor, route: 'linen', items: [], reach: 16,
                interact: () => this.story.chute() });
        }
    }

    // A map piece by its name (without its wash's suffix), where it stands.
    mapPiece(name, x, y, reach = 40) {
        return this.mapPieces(name, y).find(o => Math.abs(o.x - x) < reach) ?? null;
    }

    // Every map piece of a name standing by a deck's floor line.
    mapPieces(name, y) {
        const found = [];
        const walk = list => {
            for (const o of list) {
                if (o.list) walk(o.list);
                else if (o.texture?.key === 'shipart' && String(o.frame.name).replace(/-(bg|w20|lt)$/, '') === name && Math.abs(o.y - y) < 48) found.push(o);
            }
        };
        walk(this.scene.children.list);
        return found;
    }

    // The first pool's own pieces (tools/build_pool.py, docs/pool-remake-log.md; the user, 2026-11-24: "The opening on
    // the pool floor I couldn't find at all"). On the tank's wall and floor, under the water and seen through it from the
    // start: the ladder on down to the floor (the map's ladder ends at the water), the drain's grate at the aft end,
    // where the water goes, and the maintenance hatch in the floor, seen a little from above as the floor's own strip
    // of tiles is, near enough to the aft rim to be in view as the water leaves it. Open, its lid stands up behind
    // her against the tank's wall and its near edge is drawn over her as she goes down its ladder. Under it, in deck
    // 10's hallway's ceiling, the panel she drops out of, hanging open after.
    buildPoolPieces() {
        const s = this.scene, D = s.DEPTH, h = this.data.hatchPool, lido = this.data.lido, L = s.cache.json.get('pool-layout');
        const tank = lido.tankY, under = D.poolTank + 0.004;
        this.poolPieces = [];
        const piece = (key, x, y, depth, want = true) => {
            const obj = s.add.image(x, y, key).setOrigin(0).setDepth(depth);
            this.add([obj]);
            const e = { obj, want, deck: lido.deck ?? 11 };
            this.poolPieces.push(e);
            return e;
        };
        const P = this.pool = { x: h.x, tank, lipY: tank + L['hatch-lip'][1] + 1, ceilY: h.toY - POOL.ceiling };
        // (Every ladder of the deck's two pools: the second pool's shows through its water.)
        for (const lad of this.mapPieces('pool-ladder', lido.y)) {
            piece('pool-ladder-low', lad.x, lido.y + L['ladder-low'].dy, under).obj.setOrigin(lad.originX, 0).setFlipX(lad.flipX);
        }
        P.drain = piece('pool-drain', lido.drainX + L.drain.dx, tank + L.drain.dy, under);
        P.shut = piece('pool-hatch-shut', h.x + L['hatch-shut'][0], tank + L['hatch-shut'][1], under);
        // (Under the water the two are washed out, not seen through: over each a copy of itself filled with the floor's
        // own pale tile colour, as the ship's washes are made. Made half transparent, the floor's tile lines showed
        // through them: the user, 2026-11-24, "they cannot show a pool's floor through them".)
        const wash = e => {
            const w = piece(e.obj.texture.key, e.obj.x, e.obj.y, under + 0.0005);
            w.obj.setTint(POOL.floorTile).setTintMode(Phaser.TintModes.FILL);
            return w;
        };
        P.shutWash = wash(P.shut);
        P.drainWash = wash(P.drain);
        P.back = piece('pool-hatch-back', h.x + L['hatch-back'][0], tank + L['hatch-back'][1], under, false);
        P.lip = piece('pool-hatch-lip', h.x + L['hatch-lip'][0], tank + L['hatch-lip'][1], D.player + 0.03, false);
        // (The wall wet above the sinking water, and the puddles it leaves on the floor: drawn by `drainPool`.)
        for (const k of ['wet', 'puddles']) {
            const obj = s.add.graphics().setDepth(D.poolTank + (k === 'wet' ? 0.002 : 0.003));
            this.add([obj]);
            P[k] = { obj, want: true, deck: lido.deck ?? 11 };
            this.poolPieces.push(P[k]);
        }
        const ceil = key => {
            const obj = s.add.image(h.x + L[key][0], P.ceilY + L[key][1], `pool-${key}`).setOrigin(0).setDepth(D.decor + 0.3);
            this.add([obj]);
            return obj;
        };
        P.ceilShut = ceil('ceiling-shut');
        P.ceilOpen = ceil('ceiling-open');
        this.things.push({ id: 'hatch_pool', x: h.x, y: tank, route: 'inside', needs: 'drain', items: [], reach: 18,
            interact: () => this.hatchDown() });
        // (Under the water the hatch and the grate hardly show; clear as it goes: `drainPool`.)
        this.poolClear(0);
    }

    // How clear the hatch and the drain's grate are: 0 under the water (washed out toward the floor's tiles, `POOL.under`
    // of themselves left), 1 in the dry tank (no wash: its copies put away, so that only the hatch itself pulses).
    poolClear(k) {
        const P = this.pool, a = (1 - POOL.under) * (1 - k);
        this.poolWash = a;
        for (const w of [P.shutWash, P.drainWash]) w.obj.setAlpha(a);
        this.poolHatch();
    }

    // In the first pool's dry tank her picture is drawn `POOL.floor` px lower than her body, on the floor's strip of
    // tiles; eased in over the last px of her way down into it, and out as she jumps out of it.
    tankDrop(p) {
        const s = this.scene, lido = this.data.lido, pool = lido.pools[0];
        if (!this.progress.has('drain') || s.route !== 'inside' || s.pools.some(w => w.x0 === pool.x0 && w.deck === (lido.deck ?? 11))) return 0;
        if (p.x < pool.x0 - 8 || p.x > pool.x1 + 8 || p.y > lido.tankY + 4) return 0;
        return Math.round(POOL.floor * Phaser.Math.Clamp((p.y - lido.y - 8) / 12, 0, 1));
    }

    // The hatch and the panel under it as they stand: shut until she has opened it (`pool_hatch`).
    poolHatch() {
        const P = this.pool, open = this.progress.has('pool_hatch');
        if (!P) return;
        P.shut.want = !open;
        P.shutWash.want = !open && this.poolWash > 0.001;
        P.drainWash.want = this.poolWash > 0.001;
        P.back.want = P.lip.want = open;
        P.ceilShut.setVisible(!open);
        P.ceilOpen.setVisible(open);
        this.scene.poolsHidden = null;      // (the ship scene shows the tank's pieces again, by what is wanted)
    }

    // E at the hatch in the drained tank. The first time she steps beside it, bends to its ring and heaves the lid up
    // against the wall. Then onto its ladder, her back to us, and down: in front of the lid, behind the hatch's near
    // edge. Under the tank she comes out of the hallway's ceiling panel and drops to deck 10's carpet (one way).
    hatchDown() {
        const s = this.scene, p = s.player, h = this.data.hatchPool, P = this.pool, G = this.progress, cell = PLAYER.cell;
        const lidoDeck = this.data.lido.deck ?? 11;
        if (this.carry) return false;
        this.cut(async () => {
            p.body.enable = false;
            // (The pool deck stays in view until she is out of sight in the hatch: by her height alone the cut-away
            // would open deck 10 while she is still on the ladder.)
            s.viewOverride = lidoDeck;
            const walk = async x => {
                if (Math.abs(x - p.x) < 1) return;
                p.setFlipX(x < p.x);
                s.pose('run', 0.6);
                await this.tween({ targets: p, x, duration: Math.abs(x - p.x) * 9 + 40 });
            };
            if (!G.has('pool_hatch')) {
                const side = p.x <= h.x ? -1 : 1;
                await walk(h.x + side * POOL.hatch.beside);
                p.setFlipX(side > 0);
                if (s.anims.exists('her-reach')) {
                    p.anims.play('her-reach');
                    await this.wait(380);
                } else s.pose('stand');
                sfx.at(h.x, P.tank).hatch();
                rumble('bolt');
                G.setFlag('pool_hatch');
                this.poolHatch();
                await this.wait(320);
            }
            await walk(h.x);
            // Down the ladder: her picture's rows under the hatch's near edge are in the opening, not drawn.
            s.pose('back');
            if (s.anims.exists('her-climb')) p.anims.play('her-climb', true);
            const down = () => {
                const top = p.y + s.herDropPx() - cell;
                p.setCrop(0, 0, cell, Phaser.Math.Clamp(P.lipY - top, 0, cell));
            };
            sfx.at(h.x, P.tank).rung();
            await this.tween({ targets: p, y: P.tank + POOL.hatch.down, duration: POOL.hatch.downMs, onUpdate: down });
            // Out of the ceiling under it: deck 10 from here on. Its side opens first, she out of sight in the tank's
            // floor meanwhile (drawn at once, her legs hung over the closed hull for a moment).
            p.setVisible(false);
            s.herDrop(0);
            s.viewDeck = s.viewOverride = lidoDeck - 1;
            s.dimHeld = true;
            await this.wait(POOL.hatch.through);
            p.setVisible(true);
            s.pose('fall');
            const ceiling = P.ceilY + 2;
            const out = () => {
                const hidden = Phaser.Math.Clamp(ceiling - (p.y + PLAYER.sink - cell), 0, cell);
                p.setCrop(0, hidden, cell, cell - hidden);
            };
            p.setPosition(h.x, ceiling + POOL.out);
            out();
            sfx.at(h.x, ceiling).hatch();
            const fall = h.toY - p.y;
            await this.tween({ targets: p, y: h.toY, duration: Math.sqrt(2 * fall / PLAYER.gravity) * 1000, ease: 'Quad.easeIn', onUpdate: out });
            p.setCrop();
            s.viewOverride = null;
            s.dimHeld = false;
            p.body.enable = true;
            p.body.reset(h.x, h.toY);
            s.takeoffY = h.toY;
            s.grounded = false;
            s.pose('stand');
            sfx.at(h.x, h.toY).land('carpet');
        });
        return true;
    }

    updateSpecials(time) {
        const s = this.scene, p = s.player, P = this.progress;
        for (const w of this.bedFronts ?? []) {
            w.front.setVisible(s.route === w.route && Math.abs(p.y - w.y) < 2 && p.x >= w.x0 - 8 && p.x <= w.x1 + 8);
        }
        if (s.mode !== 'play') return;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        // The stage's trap door (population: `haz_trapdoor`): after the rehearsal's beat, standing on
        // it drops her one deck into the galley; no scare.
        const t = this.data.trapdoor;
        if (s.route === 'inside' && onFloor && P.has('bb3') && Math.abs(p.x - t.x) < 10 && Math.abs(p.y - t.y) < 2) {
            const to = this.rooms[t.room];
            sfx.trapdoor();
            s.travel(t.landX, to.floor - 80, t.room, () => P.setFlag('trapdoor'));
            return;
        }
        // (The tip of the bow, §6.1.9: src/world/finale.js.)
    }

    // --- What the story and the people use ------------------------------------------------------

    // A condition from the data: "flag:bb1", "region:2", "card:deck", "carry:lunch", "verb:dash",
    // "block:cleaner" (lifted), "broken:<id>"; "!" in front turns it round. What has really happened:
    // ?cards=all fakes none of it.
    cond(text) {
        if (!text) return true;
        // ("a|b": either; "a&b": both; the evening of the catch is "flag:catch&!flag:home".)
        if (text.includes('|')) return text.split('|').some(t => this.cond(t));
        if (text.includes('&')) return text.split('&').every(t => this.cond(t));
        if (text.startsWith('!')) return !this.cond(text.slice(1));
        const [kind, v] = text.split(':');
        const save = this.save;
        switch (kind) {
            case 'flag': return save.flags.includes(v);
            case 'region': return save.regions.includes(Number(v));
            case 'card': return save.cards.includes(v);
            case 'verb': return save.verbs.includes(v);
            case 'carry': return this.carry?.kind === v;
            case 'books': return v === 'held' ? this.library.held().length > 0 : this.library.returned().length === BOOKS;
            case 'broken': return save.broken.includes(v);
            // (A one-way door she has been through, propped open since: "opened:part-door-8-194".)
            case 'opened': return save.opened.includes(v);
            // (A secret found: "seen:sec_chess".)
            case 'seen': return save.seen.includes(v);
            case 'block': return this.progress.blockLifted(v) && !this.progress.openAll;
            // (A block out of her way, by its own lifting or by `?cards=all`: whoever stands on the way it shuts is gone
            // with it, the photographer and the bride on the atrium's staircase, "lifted:photographer".)
            case 'lifted': return this.progress.blockLifted(v);
        }
        return false;
    }

    // A pictogram for a speech bubble (requests are never words: §6.1.2), drawn here.
    icon(name) {
        const s = this.scene, key = `pict-${name}`;
        if (s.textures.exists(key)) return key;
        const g = s.make.graphics({ x: 0, y: 0 }, false);
        const ink = 0x2e222f;
        const draw = {
            tray: () => {
                g.fillStyle(ink, 1).fillRect(0, 10, 16, 3).fillEllipse(8, 10, 14, 16).fillRect(7, 0, 2, 3);
                g.fillStyle(0xc7dcd0, 1).fillRect(1, 11, 14, 1).fillEllipse(8, 10, 12, 14);
                g.fillStyle(0xffffff, 1).fillRect(4, 5, 2, 2);
                g.fillStyle(0xffffff, 1).fillRect(0, 13, 16, 3);
            },
            book: () => {
                g.fillStyle(ink, 1).fillRect(2, 1, 12, 14);
                g.fillStyle(0xae2334, 1).fillRect(3, 2, 10, 12);
                g.fillStyle(0xf3ecdd, 1).fillRect(11, 3, 1, 10).fillRect(5, 4, 5, 1).fillRect(5, 6, 4, 1);
            },
            cart: () => {
                g.fillStyle(ink, 1).fillRect(1, 2, 14, 10).fillRect(2, 12, 3, 3).fillRect(11, 12, 3, 3);
                g.fillStyle(0xc7dcd0, 1).fillRect(2, 3, 12, 8);
                g.fillStyle(0x4d9be6, 1).fillRect(3, 4, 10, 2).fillRect(3, 8, 10, 2);
            },
            softserve: () => {
                g.fillStyle(ink, 1).fillTriangle(3, 8, 13, 8, 8, 16).fillRect(4, 5, 8, 4).fillRect(5, 2, 6, 3).fillRect(7, 0, 2, 2);
                g.fillStyle(0xe6904e, 1).fillTriangle(5, 9, 11, 9, 8, 14);
                g.fillStyle(0xf68181, 1).fillRect(5, 6, 6, 2).fillRect(6, 3, 4, 3).fillRect(7, 1, 2, 2);
                g.fillStyle(0xffffff, 1).fillRect(6, 4, 1, 1).fillRect(5, 6, 2, 1);
            },
            canister: () => {
                g.fillStyle(ink, 1).fillRect(3, 3, 10, 13).fillRect(6, 0, 4, 4);
                g.fillStyle(0xc7dcd0, 1).fillRect(4, 4, 8, 11);
                g.fillStyle(0xf68181, 1).fillRect(4, 8, 8, 4);
                g.fillStyle(0xffffff, 1).fillRect(5, 5, 1, 9).fillRect(7, 1, 2, 2);
            },
            door: () => {
                g.fillStyle(ink, 1).fillRect(3, 0, 10, 16);
                g.fillStyle(0x8fd3ff, 1).fillRect(4, 1, 8, 14);
                g.fillStyle(0xffffff, 1).fillRect(5, 2, 1, 9).fillRect(7, 2, 1, 5);
                g.fillStyle(ink, 1).fillRect(9, 8, 2, 2);
            },
            camera: () => {
                g.fillStyle(ink, 1).fillRect(1, 4, 14, 10).fillRect(4, 2, 5, 3);
                g.fillStyle(0x625565, 1).fillRect(2, 5, 12, 8);
                g.fillStyle(ink, 1).fillCircle(8, 9, 4);
                g.fillStyle(0x8fd3ff, 1).fillCircle(8, 9, 3);
                g.fillStyle(0xffffff, 1).fillRect(7, 7, 1, 1).fillRect(12, 6, 2, 1);
            },
            // Region 8: a tall glass with mint and a straw; a steaming cup; the ship's horn.
            cocktail: () => {
                g.fillStyle(ink, 1).fillRect(4, 3, 8, 13).fillRect(10, 0, 2, 5);
                g.fillStyle(0xc7dcd0, 1).fillRect(5, 4, 6, 11);
                g.fillStyle(0xb9e04c, 1).fillRect(5, 7, 6, 8);
                g.fillStyle(0x239063, 1).fillRect(6, 6, 2, 2).fillRect(8, 9, 2, 2).fillRect(6, 12, 2, 1);
                g.fillStyle(0xffffff, 1).fillRect(5, 5, 1, 9);
                g.fillStyle(0xe83b3b, 1).fillRect(10, 1, 1, 6);
            },
            coffee: () => {
                g.fillStyle(ink, 1).fillRect(2, 7, 10, 9).fillRect(12, 9, 3, 5);
                g.fillStyle(0xffffff, 1).fillRect(3, 8, 8, 7).fillRect(12, 10, 2, 3);
                g.fillStyle(ink, 1).fillRect(12, 11, 1, 1);
                g.fillStyle(0x7a4528, 1).fillRect(3, 8, 8, 2);
                g.fillStyle(0x9babb2, 1).fillRect(4, 3, 1, 3).fillRect(5, 1, 1, 2).fillRect(8, 4, 1, 2).fillRect(9, 1, 1, 3);
            },
            // Region 9: a wedding cake, three tiers.
            cake: () => {
                g.fillStyle(ink, 1).fillRect(1, 10, 14, 6).fillRect(3, 5, 10, 6).fillRect(5, 1, 6, 5);
                g.fillStyle(0xffffff, 1).fillRect(2, 11, 12, 4).fillRect(4, 6, 8, 4).fillRect(6, 2, 4, 3);
                g.fillStyle(0xf68181, 1).fillRect(2, 13, 12, 1).fillRect(4, 8, 8, 1).fillRect(6, 3, 4, 1);
                g.fillStyle(0xe83b3b, 1).fillRect(7, 0, 2, 2);
            },
            horn: () => {
                g.fillStyle(ink, 1).fillRect(5, 5, 9, 6).fillTriangle(6, 8, 0, 1, 0, 15);
                g.fillStyle(0xf9c22b, 1).fillRect(6, 6, 7, 4).fillTriangle(6, 8, 1, 3, 1, 13);
                g.fillStyle(0xfbff86, 1).fillRect(6, 6, 7, 1);
                g.fillStyle(0xab947a, 1).fillRect(11, 11, 1, 3);
                g.fillStyle(0xe83b3b, 1).fillRect(10, 13, 3, 3);
            },
        }[name];
        (draw ?? (() => g.fillStyle(ink, 1).fillRect(6, 2, 4, 8).fillRect(6, 12, 4, 3)))();
        g.generateTexture(key, 16, 16);
        g.destroy();
        return key;
    }

    // A picture: a piece of the ship's atlas, one of the plan's things ("thing:robot"), or one the
    // game draws ("@tray").
    image(x, y, frame) {
        const s = this.scene;
        if (frame.startsWith('@')) return s.add.image(x, y, frame.slice(1));
        if (frame.startsWith('thing:')) return s.add.image(x, y, 'things', frame.slice(6));
        return s.add.image(x, y, 'shipart', frame);
    }

    // A burst of gold sparks at a spot.
    sparkle(x, y, tint = 0xf9c22b) {
        const s = this.scene;
        for (let i = 0; i < 10; i++) {
            const a = (Math.PI * 2 * i) / 10;
            const spark = s.add.image(x, y, 'dot').setTint(tint).setDepth(s.DEPTH.fx);
            this.add([spark]);
            s.tweens.add({ targets: spark, x: x + Math.cos(a) * 18, y: y + Math.sin(a) * 18, alpha: 0, duration: 450, onComplete: () => spark.destroy() });
        }
    }

    // A word over her for a moment (her own exclamations; `opts` for src/popup.js: `kind`, a hint's
    // 'plate'; `from`, 'bumbot' for his "Meow!" in her arms).
    say(text, ms = 900, opts = {}) {
        const s = this.scene;
        s.lockedUntil = s.time.now + ms;
        s.alert.setText(text, opts).setVisible(true);
        sfx.bubble();
        s.time.delayedCall(ms, () => { if (s.alert.text === text) s.alert.setVisible(false); });
    }

    // The hint of a new mechanic (`key` in src/lang.js, or several, a line each; its `.pad` words while the controller
    // is in use; the user,
    // 2026-12-06, "Hint popup refactor"): on the hints' plate in the middle of the screen over a dim, she held as in a
    // close-up, until Esc or B (`HINT` in the config). Queued: it waits until she is hers and on her feet, no scene, no
    // close-up, no flight to the HUD under way, then `HINT.beat` more ("make sure, it doesn't show too early"); several,
    // one after the other. The playtests skip the plate (`window.__skipHints`, read as it would show) but where it is
    // what they check: each still waits for its moment, and goes into `hintLog` instead.
    hint(key) {
        const s = this.scene;
        (this.hintQueue ??= []).push(key);
        if (this.hintPoll) return;
        let since = null;
        this.hintPoll = () => {
            if (!this.hintQueue.length) {
                s.events.off('postupdate', this.hintPoll);
                this.hintPoll = null;
                return;
            }
            if (!this.hintReady()) { since = null; return; }
            since ??= s.time.now;
            if (s.time.now - since < HINT.beat) return;
            since = null;
            const next = this.hintQueue.shift();
            if (window.__skipHints) (this.hintLog ??= []).push(this.hintWords(next).text);
            else this.cut(() => this.showHint(next));
        };
        s.events.on('postupdate', this.hintPoll);
    }

    // Whether a hint may show now: she is hers (play, no scene of the world's, no close-up, not the outside view, the
    // camera on her), on her feet, and no tangerine is still flying to the HUD's count.
    hintReady() {
        const s = this.scene, b = s.player.body;
        return s.mode === 'play' && !this.cuts && !s.viewing && !s.intro && !s.overview && s.viewOverride == null
            && !(s.flying > 0) && !!(b?.blocked.down || b?.touching.down);
    }

    // A hint's words in what she plays with now: its lines (`text`, them joined by a line's end), and the small line.
    hintWords(key) {
        const pad = this.scene.controls.device === 'pad' ? '.pad' : '';
        const lines = [key].flat().map(k => t(k + pad));
        return { lines, text: lines.join('\n'), sub: t(`hint.continue${pad}`) };
    }

    // The plate itself, until Esc or B (a promise; run in a `cut`). Its words follow the device while it shows.
    showHint(key) {
        const s = this.scene, k = HINT.scale, cx = VIEW.width / 2, cy = VIEW.height / 2;
        return new Promise(resolve => {
            s.viewing = true;
            sfx.bubble();
            const dim = s.add.rectangle(0, 0, VIEW.width, VIEW.height, 0x0d1422, HINT.dim).setOrigin(0);
            const plate = s.add.image(0, 0, '__DEFAULT').setOrigin(0).setScale(k);
            const line = s.add.image(0, 0, '__DEFAULT').setOrigin(0).setScale(HINT.subScale);
            const all = [dim, plate, line];
            let device = null;
            const draw = () => {
                device = s.controls.device;
                const { lines, text, sub } = this.hintWords(key);
                const P = s.popups.hintPlate(lines, sub, { ...HINT, maxW: Math.floor((VIEW.width - 2 * HINT.margin) / k) });
                plate.setTexture(P.key).setPosition(Math.round(cx - P.w * k / 2), Math.round(cy - P.h * k / 2));
                line.setTexture(P.sub).setPosition(Math.round(cx - P.subW * HINT.subScale / 2),
                    Math.round(plate.y + P.subY * k - P.subTop * HINT.subScale));
                this.hintShown = text;
            };
            draw();
            s.uiLayer.add(all);
            s.tweens.add({ targets: all, alpha: { from: 0, to: 1 }, duration: HINT.fadeIn });
            const from = s.time.now;
            const poll = () => {
                if (s.controls.device !== device) draw();
                if (s.time.now - from < HINT.closeAfter || !s.controls.state.escapePressed) return;
                s.events.off('postupdate', poll);
                this.hintShown = null;
                s.tweens.add({ targets: all, alpha: 0, duration: HINT.fadeOut, onComplete: () => {
                    all.forEach(o => o.destroy());
                    s.viewing = false;
                    resolve();
                } });
            };
            s.events.on('postupdate', poll);
        });
    }

    // Someone who wants something shows it again: their bubble hops.
    nudge(person) {
        const s = this.scene;
        // (One hop at a time: a second begun in the first starts from where that has it, and the cloud climbs.)
        if (!person.bubbleItems || person.nudging) return;
        person.nudging = true;
        sfx.at(person.x, person.y).bubble();
        s.tweens.add({ targets: person.bubbleItems, y: '-=5', duration: 110, yoyo: true, repeat: 1, onComplete: () => { person.nudging = false; }, onStop: () => { person.nudging = false; } });
    }

    // A scripted moment: her input is off while `fn` runs (an async function), then play goes on.
    cut(fn) {
        const s = this.scene, p = s.player;
        s.mode = 'scripted';
        s.script = null;
        p.body.setVelocity(0, 0);
        s.pose('stand');
        // (One moment may begin before another has quite ended: play goes on after the last.)
        this.cuts = (this.cuts ?? 0) + 1;
        const done = () => {
            this.cuts--;
            if (s.mode === 'scripted' && !this.cuts) s.mode = 'play';
            this.refresh();
        };
        Promise.resolve().then(fn).then(done, err => { console.error(err); done(); });
    }

    // Words from behind a door opened a crack (a delivery's thanks): a speech popup from the crack at a head's height, a while.
    thanks(x, y) {
        const s = this.scene;
        const pop = s.popups.make('speech', () => ({ x, y: y - 52, top: y - 60 }), 1).setText(t('say.thanks')).setVisible(true);
        sfx.bubble();
        s.time.delayedCall(1800, () => pop.setVisible(false));
    }

    wait(ms) {
        return new Promise(resolve => this.scene.time.delayedCall(ms, resolve));
    }

    // `ms` of the scene's own time, `at(t)` each frame with the ms gone (the last time exactly `ms`).
    clock(ms, at) {
        const s = this.scene, from = s.time.now;
        at(0);
        return new Promise(resolve => {
            const tick = () => {
                const t = Math.min(ms, s.time.now - from);
                at(t);
                if (t < ms) return;
                s.events.off('update', tick);
                resolve();
            };
            s.events.on('update', tick);
        });
    }

    // From `x0` to `x1` at `speed` px/s, whole px: `at(x, px gone)` each frame.
    walked(x0, x1, speed, at) {
        const far = Math.abs(x1 - x0), dir = Math.sign(x1 - x0);
        return this.clock(far / speed * 1000, t => { const px = Math.min(far, t / 1000 * speed); at(Math.round(x0 + dir * px), px); });
    }

    tween(config) {
        return new Promise(resolve => this.scene.tweens.add({ ...config, onComplete: resolve }));
    }

    // Loose pictures at a spot, bottom to top (a tray and its load in someone's hands).
    prop(x, y, ...keys) {
        const s = this.scene;
        const items = keys.map((key, i) => s.add.image(x, y - i * 3, key).setOrigin(0.5, 1).setDepth(s.DEPTH.props + 0.1 + i * 0.01));
        this.add(items);
        return items;
    }

    // Someone hands her a thing: it crosses from their hands to hers, sparkles, and `then` it is hers.
    // (`GIVE_HANDS[who]`: their `give` clip reaches out with it, in the fist from the clip's frame `from` on, its top
    // left corner `at` [px ahead of their middle, px up from their feet], behind the fingers; it leaves the hand
    // `out` ms in, while the arm is still out: her husband's book across his table.)
    async handOver(person, frame, then, tint) {
        const s = this.scene, p = s.player, sp = person.sprite;
        const hand = person.meta.anims.give && GIVE_HANDS[person.who];
        const img = this.image(person.x + person.dir * 12, person.y - 34, frame).setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.05);
        if (tint) img.setTint(tint);
        this.add([img]);
        if (hand) {
            img.setVisible(false).setOrigin(person.dir < 0 ? 1 : 0, 0).setDepth(sp.depth - 0.001);
            const held = (anim, f) => {
                if (f.index - 1 < hand.from) return;
                sp.off('animationupdate', held);
                img.setPosition(Math.round(sp.x) + person.dir * hand.at[0], Math.round(sp.y) - hand.at[1]).setVisible(true);
            };
            sp.on('animationupdate', held);
        }
        if (person.meta.anims.give) this.people.play(person, 'give');
        await this.wait(hand ? hand.out : 350);
        if (hand) img.setVisible(true).setOrigin(0.5, 1).setPosition(img.x + person.dir * 5, img.y + 13).setDepth(s.DEPTH.player + 0.05);
        sfx.at(person.x, person.y).give();
        await this.tween({ targets: img, x: p.x, y: p.y - 40, duration: 420, ease: 'Sine.easeInOut' });
        await this.received(img, frame, then);
    }

    // Someone tosses her a thing, with a clip of theirs (`clip`): it is in their fingers in the frames
    // `held` names ({ frame: [px ahead of their middle, px up from their feet] }, behind their hand),
    // leaves them at frame `release` from `from`, and flies to her chest in a lob, on the game's clock
    // (the scene's `update`, not a tween: the lesson of the tennis ball); then as `handOver`.
    tossOver(person, frame, then, tint, { clip, held, release, from }) {
        const s = this.scene, p = s.player, sp = person.sprite;
        if (!person.meta.anims[clip]) return this.handOver(person, frame, then, tint);
        const img = this.image(0, 0, frame).setOrigin(0.5, 0.5).setDepth(sp.depth - 0.001).setVisible(false);
        if (tint) img.setTint(tint);
        this.add([img]);
        const at = ([dx, up]) => img.setPosition(Math.round(person.x) + person.dir * dx, sp.y - up);
        return new Promise(resolve => {
            const hold = (anim, f) => {
                const i = f.index - 1;
                if (held[i]) at(held[i]).setVisible(true);
                else if (i < release) img.setVisible(false);
                if (i < release) return;
                sp.off('animationupdate', hold);
                at(from).setVisible(true).setDepth(s.DEPTH.player + 0.05);
                sfx.at(person.x, person.y).give();
                // (A lob: its top a fifth of the way across, at least 12 px over where it left; it
                // comes down on her where she is by then, if she has gone on meanwhile.)
                const x0 = img.x, y0 = img.y, tx0 = p.x, ty = p.y - 40, g = 400;
                const top = Math.max(12, Math.abs(tx0 - x0) * 0.2), vy = -Math.sqrt(2 * g * (y0 - Math.min(y0, ty) + top));
                const T = (-vy + Math.sqrt(Math.max(0, vy * vy - 2 * g * (y0 - ty)))) / g, t0 = s.time.now;
                const fly = () => {
                    const t = Math.min(T, (s.time.now - t0) / 1000);
                    const tx = tx0 + (p.x - tx0) * t / T;
                    img.setPosition(x0 + (tx - x0) * t / T, y0 + vy * t + g * t * t / 2);
                    if (t < T) return;
                    s.events.off('update', fly);
                    this.received(img, frame, then).then(resolve);
                };
                s.events.on('update', fly);
            };
            sp.on('animationupdate', hold);
            this.people.play(person, clip);
        });
    }

    // A thing handed or tossed to her has reached her: a sparkle, and it is hers.
    async received(img, frame, then) {
        const s = this.scene;
        if (frame.startsWith('thing:key-card')) sfx.card();
        else sfx.take();
        for (let i = 0; i < 10; i++) {
            const a = (Math.PI * 2 * i) / 10;
            const spark = s.add.image(img.x, img.y - 8, 'dot').setTint(0xf9c22b).setDepth(s.DEPTH.fx);
            this.add([spark]);
            s.tweens.add({ targets: spark, x: img.x + Math.cos(a) * 20, y: img.y - 8 + Math.sin(a) * 20, alpha: 0, duration: 450, onComplete: () => spark.destroy() });
        }
        await this.tween({ targets: img, y: img.y - 14, alpha: 0, duration: 380 });
        img.destroy();
        then?.();
    }

    // A secret completed (the user's list, 2026-12-05: `SECRETS` in src/config.js, docs/plan-secrets.md): the chime the
    // first time, recorded in the save (the win screen counts it). Anything not on the list is no secret: nothing. Every
    // secret goes through here, so none chimes or records otherwise. True the first time.
    secretFound(id) {
        if (!SECRETS.includes(id) || this.save.seen.includes(id)) return false;
        sfx.secret();
        this.save.seen.push(id);
        writeSave(this.save);
        return true;
    }

    // One of her quirks: she turns to the thing and does her bit; any key after a moment ends it.
    quirk(thing) {
        const s = this.scene, p = s.player;
        if (thing.gag === 'bed') return this.peekBed(thing);
        if (thing.gag === 'stall') return this.stallKnock(thing);
        if (thing.gag === 'bell') return this.story.deskBell(thing);
        if (thing.gag === 'chart') return this.story.eyeChart(thing);
        if (thing.gag === 'scale') return this.story.weighIn(thing);
        if (thing.gag === 'letter') return this.story.letter(thing);
        if (thing.gag === 'mic') return this.story.deskMic(thing);
        if (thing.gag === 'lampbar') return this.lampBar.raise();
        if (thing.gag === 'catphoto') return this.catPhoto?.look() ?? false;
        if (this.carry || !s.anims.exists(`her-${thing.clip}`)) return false;
        if (thing.clip === 'dance' && this.progress.has('table') && s.textures.exists('couple-dance')) return this.coupleDance(thing);
        this.cut(async () => {
            p.setFlipX(thing.face ? thing.face < 0 : thing.x < p.x);
            // (Her dance faces us: mirrored, its hands would swap. It keeps its own pace, 12 frames a second: started from
            // her stand it took the slowed pace her idles keep after a run, the user, 2026-12-02, "that is not an idle
            // animation"; the pace is given back after it, as her shrug's. The DJ plays along, slower, then stands again.)
            const dance = thing.clip === 'dance', pace = p.anims.timeScale, dj = dance ? this.people.byId.amb_dj : null;
            if (dance) {
                p.setFlipX(false);
                p.anims.timeScale = 1;
                if (dj && this.people.anim(dj, 'bob', { speed: 0.7 })) dj.state = 'acting';
            }
            p.anims.play(`her-${thing.clip}`);
            // (Something near joins in: the disco ball throws its lights while she dances.)
            if (thing.glitter) {
                const [gx, gy] = thing.glitter;
                for (let i = 0; i * 400 < thing.ms; i++) {
                    s.time.delayedCall(i * 400, () => this.sparkle(gx + Phaser.Math.Between(-8, 8), gy + Phaser.Math.Between(-5, 5), [0xffffff, 0xf9c22b, 0x8fd3ff, 0xf68181][i % 4]));
                }
            }
            if (thing.say) this.say(thing.say, thing.ms);
            // (Her bow on the stage is to a house that claps; her dance has a beat to it.)
            if (thing.clip === 'bow') sfx.clap(thing.ms / 1000);
            if (thing.clip === 'dance') {
                sfx.discoGroove();
                this.bliss?.wake(thing.ms);
            }
            await this.wait(thing.ms);
            if (dance) {
                p.anims.timeScale = pace;
                if (dj) this.people.idle(dj);
            }
            s.pose('stand');
            this.secretFound(thing.id);
        });
        return true;
    }

    // Her dance at Bliss once her husband has given her his book (the user, 2026-12-02: "As soon as the dance starts, the
    // husband rushes in from the right and joins her. They dance together"; "Partner moves"; "keep the high five, but add
    // hug with the kiss after that"): the groove starts and she her dance; he runs in from the screen's right edge to her
    // side in `COUPLE.runIn` s; then the two are one picture, the together-parts (twirl, back-to-back disco, hands and a
    // high five) to the music's end, every frame from one clock; then she steps in front of him, her back to us, and they
    // embrace and kiss as at his table (`embraceKiss`, src/world/lido.js); he runs off to the right, and she is hers.
    // Every time she dances after his book. He is a person of his own here (`npc_husband_bliss`), there only while it plays.
    coupleDance(thing) {
        const s = this.scene, p = s.player, P = this.people, cam = s.cameras.main;
        this.cut(async () => {
            const X = Math.round(p.x), y = thing.y, pace = p.anims.timeScale;
            let h = this.blissHusband;
            if (!h) h = this.blissHusband = P.add({ id: 'npc_husband_bliss', who: 'husband', x: X, y, route: 'inside', face: -1 });
            h.gone = false;
            P.refresh();
            h.state = 'acting';
            const from = Math.round(cam.worldView.right) + COUPLE.edge, stop = X + COUPLE.gap;
            // (She does not start her own dance: she waits for him, facing us, in the very picture the together-parts start
            // from. The user, 2026-12-02: "If she is expecting her husband, don't start her alone dance".)
            p.setFlipX(false);
            p.anims.timeScale = 1;
            s.pose('front');
            sfx.discoGroove();
            this.bliss?.wake(thing.ms);
            if (thing.glitter) {
                const [gx, gy] = thing.glitter;
                for (let i = 0; i * 400 < thing.ms; i++) {
                    s.time.delayedCall(i * 400, () => this.sparkle(gx + Phaser.Math.Between(-8, 8), gy + Phaser.Math.Between(-5, 5), [0xffffff, 0xf9c22b, 0x8fd3ff, 0xf68181][i % 4]));
                }
            }
            const dj = P.byId.amb_dj;
            if (dj && P.anim(dj, 'bob', { speed: 0.7 })) dj.state = 'acting';
            // (The two as one picture: her middle on hers, the cells' floor row on her picture's lowest, a px under the floor.)
            const pic = s.add.sprite(X - COUPLE.her, y + PLAYER.sink - 1 - COUPLE.floor, 'couple-dance', 0).setOrigin(0, 0)
                .setDepth(s.DEPTH.player).setVisible(false);
            this.add([pic]);
            const n = COUPLE.frames;
            // (A glass door across the deck on his way opens for him as he comes to it and shuts behind him, as for anyone
            // walking through: the user, 2026-12-02, "Don't stop him, just open and close the door in sync".)
            let through = null;
            const doors = dir => {
                const half = 13;
                if (through && (h.x - through.x) * dir - half > through.w / 2 + 8) {
                    s.letGoDoor(through, h);
                    through = null;
                }
                const b = s.doorAhead(h.x, dir, y, half, 10);
                if (b && b !== through) {
                    if (through) s.letGoDoor(through, h);
                    through = b;
                    s.holdDoor(b, h);
                }
            };
            const clock = (fn) => new Promise(done => {
                const t0 = s.time.now;
                const tick = () => { if (fn((s.time.now - t0) / 1000) === false) { s.events.off('update', tick); done(); } };
                s.events.on('update', tick);
            });
            await clock(t => {
                if (t < COUPLE.runIn) {
                    h.x = Math.round(from + (stop - from) * t / COUPLE.runIn);
                    h.dir = -1;
                    P.anim(h, 'run');
                    P.place(h);
                    doors(-1);
                    return true;
                }
                if (t < COUPLE.runIn + COUPLE.dance) {
                    if (!pic.visible) {
                        pic.setVisible(true);
                        p.anims.stop();
                        p.setAlpha(0);
                        h.sprite.setVisible(false);
                    }
                    pic.setFrame(Math.min(n - 1, Math.floor((t - COUPLE.runIn) / COUPLE.dance * n)));
                    return true;
                }
                return false;
            });
            pic.destroy();
            p.setAlpha(1);
            p.anims.timeScale = pace;
            if (dj) P.idle(dj);
            // The kiss: he faces us where he danced; she steps in front of him, her back to us.
            h.x = stop;
            h.dir = 1;
            P.place(h);
            h.sprite.setVisible(true).anims.stop();
            h.sprite.setFrame(h.meta.front ?? h.meta.stand);
            const spot = stop + 6;
            p.body.enable = false;
            s.pose('run', 0.6);
            p.setFlipX(false);
            await this.tween({ targets: p, x: spot, duration: Math.abs(spot - p.x) * 11 + 60 });
            s.pose('back');
            if (through) s.letGoDoor(through, h);
            through = null;
            await this.story.embraceKiss(h, spot, y, { hearts: COUPLE.hearts, linger: COUPLE.linger });
            s.pose('stand');
            p.setFlipX(true);
            p.body.enable = true;
            p.body.reset(p.x, y);
            // He runs off to the right.
            const end = Math.round(cam.worldView.right) + COUPLE.edge;
            await clock(t => {
                h.x = Math.round(stop + COUPLE.off * t);
                h.dir = 1;
                P.anim(h, 'run');
                P.place(h);
                doors(1);
                return h.x < end;
            });
            if (through) s.letGoDoor(through, h);
            h.sprite.anims.stop();
            h.gone = true;
            h.state = 'idle';
            P.refresh();
            this.secretFound(thing.id);
        });
        return true;
    }

    // Deck 8's open cabin (`sec_peek_sea`; the user, 2026-11-18: "since it now reads as interactable,
    // let's add some gag at the E press"): she steps in and bounces on its made-up
    // bed, seen through the door: cut to its opening (her head under the lintel at each bounce), washed
    // 30% toward the wall as the room is ("she's in the background"); out again, she straightens her
    // badge. Any key ends the bouncing.
    // The restrooms' stall (`quirk_stall`, not a secret): she knocks at its shut door; from inside, an irritated "Occupied!" over its
    // top; then her embarrassed gag, the "Do Not Disturb" door's (23: her hands over her eyes, she tiptoes off), and her
    // checkpoint (the user, 2026-11-25).
    stallKnock(thing) {
        const s = this.scene, her = s.player;
        if (this.carry || s.holding || this.knockingStall) return false;
        this.knockingStall = true;
        this.cut(async () => {
            her.setFlipX(thing.x < her.x);
            if (s.anims.exists('her-knock')) her.anims.play('her-knock');
            else s.pose('back');
            for (let i = 0; i < 2; i++) {
                await this.wait(i ? 230 : 300);
                sfx.knock();
                const knock = s.add.text(thing.x - 4 + i * 6, thing.y - 50 - i * 4, t('say.knock'), { fontFamily: 'Verdana, sans-serif', fontSize: '6px', fontStyle: 'bold', color: '#2e222f', stroke: '#ffffff', strokeThickness: 2, resolution: 4 })
                    .setOrigin(0.5).setDepth(s.DEPTH.fx);
                this.add([knock]);
                s.tweens.add({ targets: knock, y: knock.y - 10, alpha: 0, duration: 700, onComplete: () => knock.destroy() });
            }
            await this.wait(450);
            // (From inside: over the stall's top, the voice's popup with no head under it but the stall.)
            const top = thing.y - thing.top;
            this.stallPop ??= s.popups.make('speech', () => ({ x: thing.x, y: top + 8, top }), 1);
            this.stallPop.setText(t('say.occupied')).setVisible(true);
            sfx.at(thing.x, thing.y).grumble();
            await this.wait(700);
            s.pose('stand');
            s.time.delayedCall(1100, () => this.stallPop.setVisible(false));
            this.knockingStall = false;
            // (After the cut has given her back: the gag is a fright, which plays only in play.)
            // (She tiptoes to the mirror and stops there, never off the screen: `sorryStop`.)
            s.time.delayedCall(0, () => {
                s.sorryStop = this.rooms[thing.route]?.mirror ?? null;
                s.scareContact(thing.x, 'dnd', { force: true });
            });
        });
        return true;
    }

    peekBed(thing) {
        const s = this.scene, p = s.player, door = this.things.find(t => t.id === thing.door);
        if (!door || this.carry || s.holding || s.towel) return false;
        const meta = s.cache.json.get('her-meta');
        // (The opening, past the leaf swung in: the picture's columns 8 to 28, from row 5, inside the cabin door's own frame
        // since 2026-12-03; it was columns 7 to 31 from row 2 in the old dark box.)
        const x0 = door.x - 9, x1 = door.x + 11, top = door.y - 69, BED = 22;
        // (Her wash inside it, 15% toward the room's wall: it was the room's 30%, "too strong", the user's choice of five, 2026-12-03.)
        const ghost = s.add.sprite(p.x, p.y, 'her').setOrigin(0.5, 1).setTint(0xece3cf).setTintMode(Phaser.TintModes.FILL).setAlpha(0.15).setVisible(false);
        this.add([ghost]);
        let inside = false;
        const cut = () => {
            if (!inside) { p.setCrop(); ghost.setVisible(false); return; }
            const fw = p.frame.width, fh = p.frame.height, left = Math.round(p.x) - fw / 2;
            let cx = x0 - left;
            const cw = x1 - x0 + 1, cy = top - (Math.round(p.y) - fh), ch = door.y - top;
            if (p.flipX) cx = fw - (cx + cw);
            p.setCrop(cx, cy, cw, ch);
            ghost.setTexture(p.texture.key, p.frame.name).setPosition(p.x, p.y).setFlipX(p.flipX)
                .setDepth(p.depth + 0.001).setCrop(cx, cy, cw, ch).setVisible(true);
        };
        s.events.on('postupdate', cut);
        const side = p.x < door.x ? -1 : 1, floor = p.y;
        const move = (to, ms, key = 'x') => this.tween({ targets: p, [key]: to, duration: ms });
        this.cut(async () => {
            try {
                p.body.enable = false;
                // In at the door, her back to us, at once (the user, 2026-11-18: a glance each way first
                // was "the delay after the E press").
                s.pose('run');
                p.setFlipX(door.x + 2 < p.x);
                await move(door.x + 2, Math.abs(door.x + 2 - p.x) * 7 + 40);
                s.pose('back');
                inside = true;
                await this.wait(260);
                // Up onto the bed.
                s.pose('rise');
                await move(floor - BED - 6, 140, 'y');
                await move(floor - BED, 90, 'y');
                // Bouncing, facing us, as on her own cabin's bed.
                const frames = meta.anims['bed-joy'];
                p.anims.stop();
                p.setFlipX(false);
                await new Promise(done => {
                    let t = 0, g0 = 0;
                    const step = (time, delta) => {
                        const i = s.controls.state;
                        t += delta;
                        const phase = (t % BED_JOY.cycleMs) / BED_JOY.cycleMs;
                        p.setTexture('her', frames[Math.floor(phase * frames.length)]);
                        const g = ((phase * 2) % 1 + 0.35) % 1;
                        if (g >= BED_JOY.air && !(g0 >= BED_JOY.air)) sfx.at(door.x, door.y).boing();
                        g0 = g;
                        p.y = floor - BED - (g < BED_JOY.air ? Math.round(BED_JOY.hop * Math.sin(Math.PI * g / BED_JOY.air)) : 0);
                        const key = t > 300 && (i.left || i.right || i.up || i.down || i.jumpPressed || i.dashPressed || i.activatePressed);
                        if (key || t > BED_JOY.cycleMs * 4) {
                            s.events.off('update', step);
                            done();
                        }
                    };
                    s.events.on('update', step);
                });
                // Down, and out the way she came.
                s.pose('fall');
                await move(floor, 130, 'y');
                s.pose('front');
                await this.wait(160);
                inside = false;
                s.pose('run');
                p.setFlipX(side < 0);
                await move(door.x + side * 30, 200);
                // Straightening her badge.
                p.anims.stop();
                for (const f of meta.anims.badge) {
                    p.setTexture('her', f);
                    await this.wait(110);
                }
            } finally {
                s.events.off('postupdate', cut);
                inside = false;
                p.setCrop();
                ghost.destroy();
                p.y = floor;
                p.body.enable = true;
                p.body.reset(p.x, floor);
                s.pose('stand');
            }
            this.secretFound(thing.id);
        });
        return true;
    }

    // Back at her checkpoint after a scare (the ship scene's `respawn`): whatever a respawn puts back (`respawned` on a
    // mover: the cat photo's Bumbot, the user, 2026-12-06; on a thing: the linen cart's next towel animal, 2026-12-13).
    respawned() {
        for (const m of [...this.movers, ...this.things]) m.respawned?.();
    }

    // Standing still by a quirk's spot long enough sets it off (or ↑ there, where it says `up`: the cat photo).
    updateQuirks(time, input) {
        const s = this.scene, p = s.player;
        if (s.mode !== 'play') return;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        const still = Math.abs(p.body.velocity.x) < 5 && onFloor;
        for (const t of this.things) {
            if (!t.quirk || !t.trigger.startsWith('still') || !this.usable(t)) continue;
            // (The cat photo only while he sits in it: once he has gone, nothing until her respawn.)
            if (t.gag === 'catphoto' && !this.catPhoto?.ready) {
                t.stillSince = null;
                continue;
            }
            if (t.up && input?.upPressed && onFloor && Math.abs(p.x - t.x) <= (t.reach ?? 20) && Math.abs(p.y - t.y) <= 8) {
                t.stillSince = null;
                if (t.moved) t.waitMove = true;
                this.quirk(t);
                continue;
            }
            // (Still at the spot: counted from when she stopped there, not from before she came.)
            if (!still || Math.abs(p.x - t.x) > (t.reach ?? 20) || Math.abs(p.y - t.y) > 8) {
                t.stillSince = null;
                t.waitMove = false;
                continue;
            }
            // (`moved`: after it, not again until she has moved or left: her dance at Bliss.)
            if (t.waitMove) continue;
            t.stillSince ??= time;
            if (time - t.stillSince > Number(t.trigger.split(':')[1]) * 1000 && time > (t.again ?? 0)) {
                t.again = time + (t.cool ?? 15000);
                t.stillSince = null;
                if (t.moved) t.waitMove = true;
                this.quirk(t);
            }
        }
    }

    // She has run into someone (the people's `touch`): a fright that fits, or with a tray a spill.
    touched(person) {
        const s = this.scene, t = person.touch;
        if (s.time.now < (this.touchCool ?? 0) || s.mode !== 'play') return;
        // (In a lunge she is through them: src/world/people.js has what each does about it.)
        if (!this.carry && s.lungeSafe()) {
            this.lunged(t.fright, person.x);
            return;
        }
        // (Their speed along the deck and their facing: which way the hit takes her, §1.6.)
        const walking = person.walk && s.time.now >= (person.pausedUntil ?? 0);
        const how = { vx: walking ? person.dir * person.walk.v * 48 : 0, dir: person.dir ?? 0 };
        if (this.carry) {
            this.touchCool = s.time.now + 1200;
            sfx.at(person.x, person.y).oh();
            this.carryBox.spill(person.x, false, t.fright || null, how);
            if (t.fright === 'waiter') this.people.steady(person);
        } else if (t.kind === 'scare') {
            if (!s.holding) sfx.at(person.x, person.y).hey();
            // (The porter's cart: who is in it, for her gag with him, 8a to 8d; the jogger, for 9b. `part`: in a jump, the part of him she met:
            // his bags have a top she can come down on.)
            const id = s.scareContact(person.x, t.fright, { ...how, ride: t.fright === 'cart' || t.fright === 'jogger' ? { person, part: person.partHit ?? null } : null });
            // (The waiter steadies his tray as she bounces off him.)
            if (id && t.fright === 'waiter') this.people.steady(person);
        }
    }

    // --- D: the cry and the lunge (docs/plan-three-uses.md §1.1, §2) ----------------------------

    // "Кісюнічка!!!": everyone and everything within the cry's reach on her deck and route hears
    // it (`heard()`), each in its own manner; machines do not.
    shout(x, y, route) {
        this.cry = { x, y, route, time: this.scene.time.now };
        this.people.heard(this.cry);
        for (const m of this.movers) m.heard?.(this.cry);
        this.story.heard(this.cry);
    }

    // Whether a thing at (x, y) on `route` is within the last cry's reach: on her deck, near her.
    hears(x, y, route = 'inside', reach = CRY.reach) {
        const c = this.cry;
        return !!c && c.route === route && Math.abs(x - c.x) < reach && Math.abs(y - c.y) < 70;
    }

    // In a lunge something would have frightened her by contact: she is through. What touched her
    // gives way in its own manner (each mover's and person's `lunged()`); a few leave a mark on her.
    // Once for each thing, however many frames she is in it.
    lunged(kind, fromX) {
        const s = this.scene, p = s.player, time = s.time.now;
        const key = `${kind}@${Math.round(fromX / 24)}`;
        this.lungedAt ??= {};
        if (time < (this.lungedAt[key] ?? 0)) return;
        this.lungedAt[key] = time + 1500;
        for (const m of this.movers) if (m.lunged?.(kind, fromX)) return;
        if (this.people.lunged(kind, fromX)) return;
        const head = p.y - PLAYER.height + 6;
        const mark = MISHAPS[kind]?.mark;
        if (mark === 'wet') this.drops(p.x, head, 0x8fd3ff, 1);
        else if (mark) this.drops(p.x, head, mark === 'soot' ? 0x625565 : 0xffffff, -1);
    }

    // A gull takes the tangerine from her as it swoops (docs/plan-three-uses.md §1.6, 20 to 22): it
    // goes from (x, y) to its beak and away with it.
    snatch(sprite, x, y) {
        const s = this.scene, t0 = s.time.now;
        // (In its beak: behind the bird, so that the beak closes over the fruit's top, frame by frame;
        // the user, 2026-11-18: it sat on the gull's back.)
        const img = s.add.image(x, y, 'tangerine').setOrigin(0.5, 0.6).setDepth(sprite.depth - 0.001);
        this.add([img]);
        const follow = () => {
            const k = Math.min(1, (s.time.now - t0) / 160);
            const b = this.inBeak(sprite);
            img.setOrigin(0.5, 0.6 + (0.15 - 0.6) * k);
            img.setPosition(x + (b.x - x) * k, y + (b.y - y) * k).setAlpha(sprite.alpha);
            if (s.time.now - t0 > (sprite.snatchMs ?? 1800) || !sprite.visible || !sprite.active) {
                s.events.off('postupdate', follow);
                img.destroy();
            }
        };
        // (After the bird has moved and flapped this frame: placed before it, the fruit took the other
        // wing frame's beak every other frame, 5 px off.)
        s.events.on('postupdate', follow);
    }

    // A tangerine loose near something (src/world/tangerine.js), each frame until one wants it:
    // whoever takes it has it (`offered(t)` true; it calls `this.scene.loose.remove(t)` or keeps it).
    offered(t) {
        if (this.scene.offeredHere?.(t) || this.lobbedInto(t)) return true;
        for (const m of this.movers) if (m.offered?.(t)) return true;
        return !!this.people.offered?.(t) || !!this.story.offered?.(t);
    }

    // Something at a cabin's door taken in by whoever is inside (the paper round's papers, the
    // breakfasts): the door opens a crack at its handle's side (these doors have their handles on
    // the left), a hand reaches out at `handY` and draws the things in, and the door shuts. `took()`
    // once the hand has drawn them in (whoever held them out lowers their hands then), `done()` once
    // the door is shut. `shrink`: taken from where they are held, not slid to the door: they shrink
    // a little, as if drawn in through it, and are gone (the breakfast tray: slid sideways it
    // crossed the stewardess holding it, the user, 2026-11-17).
    // `ajar`: the corridor's own door opens a little instead, its picture swapped for its ajar twin (the user,
    // 2026-11-30, of the breakfasts' and the papers' doors: "apply the same door visual logic" as deck 4's minibar and
    // towels doors): the plain cabin door's `door-cabin-ajar-bg`, each sticker door's own (`tools/build_ship_art.py`);
    // its lit gap is at the handle's side, 11 px from the door's middle, where the hand comes out.
    // The corridor's own cabin door at x (within 10 px of its middle) on the floor y shown a little open, or shut again:
    // its `-ajar` twin (deck 4's walkers at their doors, 45 and 49). Whether there was such a door to open.
    ajarDoor(x, y, on) {
        const s = this.scene, c = (s.cabinDoorsDrawn ?? []).find(c => c.y === y && Math.abs(c.x - x) < 10);
        if (!c?.img) return false;
        const f = on ? c.frame.replace(/-bg$/, '-ajar-bg') : c.frame;
        if (!s.textures.get('shipart').has(f)) return false;
        if (c.img.frame.name !== f) c.img.setFrame(f);
        return true;
    }

    // A picture of a thing turned about its middle, as a texture of its own (Phaser 4 crops a picture turned by `flipX` wrong).
    mirrored(img) {
        const s = this.scene, f = img.frame, key = `${img.texture.key}#${f.name}:m`;
        if (!s.textures.exists(key)) {
            const tex = s.textures.createCanvas(key, f.cutWidth, f.cutHeight), ctx = tex.getContext();
            ctx.translate(f.cutWidth, 0);
            ctx.scale(-1, 1);
            ctx.drawImage(f.source.image, f.cutX, f.cutY, f.cutWidth, f.cutHeight, 0, 0, f.cutWidth, f.cutHeight);
            tex.refresh();
        }
        return key;
    }

    // A thing at a cabin door taken in by a hand that pulls it (the user's NH, 2026-12-11: the deliveries, the breakfast round's
    // trays, the papers): the door a little open, the hand (`things`' `door-hand-open`, generated) out of its gap to the
    // thing's end, closed on it (`door-hand-grip`), and in with it, hand and things going out of sight column by column
    // behind the far edge of the gap: the frame's inner edge for what is on the gap's side of it (`HANDOVER.frame` px forward
    // of the door's middle), the leaf's edge for what is on the frame's side (`HANDOVER.leaf`). The hand's foot on the first
    // thing's. (It was a hand slid out and the things shrunk and faded where they were: "the animation has to look better".)
    handPulls(door, y, things, done, took) {
        const s = this.scene, H = HANDOVER;
        const side = things[0].x > door - H.frame ? 1 : -1;
        const cut = side > 0 ? door - H.frame : door - H.leaf;     // (hidden past it: left of it, or right of it)
        const drawn = (s.cabinDoorsDrawn ?? []).find(c => c.y === y && Math.abs(c.x - door) < 6);
        const open = drawn?.img && s.textures.get('shipart').has(drawn.frame.replace(/-bg$/, '-ajar-bg')) ? drawn : null;
        for (const t of things) if (t.flipX) t.setTexture(this.mirrored(t)).setFlipX(false);
        const first = things[0], depth = Math.max(...things.map(t => t.depth)) + 0.001;
        const hand = s.add.image(cut, first.y, 'things', 'door-hand-open').setOrigin(0.5, 1).setDepth(depth);
        // (Its fingers toward the things: drawn reaching right; the other way a picture of its own, the grip's made now too.)
        const grip = s.add.image(0, 0, 'things', 'door-hand-grip').setVisible(false);
        const pics = side > 0 ? ['things', 'door-hand-grip'] : [this.mirrored(grip)];
        grip.destroy();
        if (side < 0) hand.setTexture(this.mirrored(hand));
        this.add([hand]);
        const from = things.map(t => t.x);
        // (Each shown only on the corridor's side of the cut: cropped by its own columns, at the px it is drawn on.)
        const clip = () => {
            for (const img of [...things, hand]) {
                const left = Math.round(img.x - img.width * img.originX);
                if (side > 0) {
                    const cx = Math.max(0, Math.min(img.width, cut - left));
                    img.setVisible(cx < img.width).setCrop(cx, 0, img.width - cx, img.height);
                } else {
                    const cw = Math.max(0, Math.min(img.width, cut + 1 - left));
                    img.setVisible(cw > 0).setCrop(0, 0, cw, img.height);
                }
            }
        };
        const tip = { f: cut, dx: 0 };
        const place = () => {
            hand.x = tip.f - side * hand.width / 2 + tip.dx;
            things.forEach((t, i) => { t.x = from[i] + tip.dx; });
            clip();
        };
        place();
        // (Gone past the cut: the far end of the farthest thing, and then some.)
        const far = side > 0 ? Math.max(...things.map(t => t.x + t.width / 2)) - cut + 2 : cut - Math.min(...things.map(t => t.x - t.width / 2)) + 2;
        sfx.at(door, y).door();
        open?.img.setFrame(open.frame.replace(/-bg$/, '-ajar-bg'));
        s.tweens.chain({ tweens: [
            { targets: tip, f: cut, duration: H.openMs },
            { targets: tip, f: cut + side * H.reach, duration: H.reachMs, ease: 'Sine.easeOut', onUpdate: place },
            { targets: tip, f: cut + side * H.reach, duration: H.gripMs, onStart: () => { hand.setTexture(...pics); place(); } },
            { targets: tip, dx: -side * far, duration: H.pullMs, ease: 'Sine.easeIn', onUpdate: place, onComplete: () => {
                hand.destroy();
                things.forEach(t => t.destroy());
                took?.();
            } },
            { targets: tip, dx: -side * far, duration: H.shutMs, onComplete: () => { open?.img.setFrame(open.frame); sfx.at(door, y).doorShut(); done?.(); } },
        ] });
    }

    // Where a tangerine hangs from a gull's beak, its stem in it: the beak's tip and row in each of the
    // gull's frames (the things atlas, measured from its pixels: the orange beak), through the sprite's
    // origin and flip. The fruit is drawn with origin (0.5, 0.15), just short of the tip.
    inBeak(sprite) {
        const b = GULL_BEAKS[sprite.frame.name] ?? [sprite.width - 1, sprite.height / 2];
        const left = sprite.x - sprite.originX * sprite.width, top = sprite.y - sprite.originY * sprite.height;
        const dir = sprite.flipX ? -1 : 1;
        const tip = sprite.flipX ? left + sprite.width - 1 - b[0] : left + b[0] + 1;
        return { x: tip - dir * 2, y: top + b[1] + 0.5 };
    }

    // A gull comes down to a tangerine, pecks at it and flies off with it in its beak
    // (docs/plan-three-uses.md §2). The bird's sprite is the caller's: left hidden at the end, its
    // origin as it was, for the caller to bring back; `done()` then.
    gullTakes(sprite, t, done, { side, footAt } = {}) {
        const s = this.scene, img = s.loose.claim(t);
        const ox = sprite.originX, oy = sprite.originY;
        // (`side`: which side of it the bird stands, -1 to its right; `footAt(x)`: the floor under the bird
        // where it is not the fruit's, a stair's tread.)
        const x = img.x, off = side ?? (x < sprite.x ? -1 : 1), foot = footAt?.(x - off * 6) ?? img.y + 3;
        const down = s.textures.get('things').has('gull-down');
        img.setDepth(sprite.depth - 0.001);
        sprite.setOrigin(0.5, 1).setVisible(true).setAlpha(1).setFlipX(off < 0);
        const flap = s.time.addEvent({ delay: 120, loop: true, callback: () => sprite.setFrame(sprite.frame.name === 'gull-up' && down ? 'gull-down' : 'gull-up') });
        sfx.at(x, foot).gull();
        // (It lands just short of it, the fruit before its beak; a few pecks; away with it.)
        s.tweens.add({ targets: sprite, x: x - off * 6, y: foot, duration: 520, ease: 'Sine.easeIn', onComplete: () => {
            flap.paused = true;
            sprite.setFrame('gull-perched');
            s.tweens.add({ targets: sprite, y: foot - 1, duration: 140, yoyo: true, repeat: 3, onComplete: () => {
                flap.paused = false;
                sfx.at(x, foot).flap();
                // (In its beak, placed after the bird has moved and flapped each frame.)
                const hold = () => {
                    const b = this.inBeak(sprite);
                    img.setOrigin(0.5, 0.15).setPosition(b.x, b.y).setAlpha(sprite.alpha);
                };
                s.events.on('postupdate', hold);
                s.tweens.add({ targets: sprite, x: x + off * 90, y: foot - 140, alpha: 0, duration: 1000, ease: 'Quad.easeIn',
                    onComplete: () => {
                        s.events.off('postupdate', hold);
                        flap.remove();
                        img.destroy();
                        sprite.setVisible(false).setAlpha(1).setOrigin(ox, oy);
                        done?.();
                    } });
            } });
        } });
    }

    // A machine that has swallowed a tangerine (a vacuum): dead where it stands, a wisp of smoke off
    // it now and then (each caller on its own clock), until she has left the deck.
    choke(sprite) {
        sprite.setTint(0x6b6e72).setAngle(-8);
        sfx.at(sprite.x, sprite.y).vacChoke();
        this.drops(sprite.x, sprite.y - 10, 0x8a8a8a, -1);
    }

    // A few drops off her (`dir` 1: falling, water), or a wisp off her hair (-1: rising, smoke).
    drops(x, y, colour, dir) {
        const s = this.scene;
        for (let i = 0; i < 6; i++) {
            const d = s.add.image(x + Phaser.Math.Between(-7, 7), y + Phaser.Math.Between(-3, 3), 'dot').setTint(colour).setDepth(s.DEPTH.fx);
            this.add([d]);
            s.tweens.add({ targets: d, y: d.y + dir * Phaser.Math.Between(12, 22), x: d.x + Phaser.Math.Between(-4, 4), alpha: 0,
                duration: Phaser.Math.Between(380, 620), delay: i * 50, onComplete: () => d.destroy() });
        }
    }

    // A pictogram over a spot for a moment (a "!" startled, a heart, a finger to the lips).
    pop(x, y, icon, ms = 1500) {
        const s = this.scene, D = s.DEPTH, w = 22, h = 20;
        const g = s.add.graphics().setDepth(D.fx + 0.5).setPosition(x, y);
        g.fillStyle(0x2e222f, 1).fillRoundedRect(-w / 2 - 1, -h - 1, w + 2, h + 2, 4);
        g.fillStyle(0xffffff, 1).fillRoundedRect(-w / 2, -h, w, h, 3);
        g.fillStyle(0x2e222f, 1).fillTriangle(-4, 1, 4, 1, 0, 6);
        g.fillStyle(0xffffff, 1).fillTriangle(-3, 0, 3, 0, 0, 4);
        // (The cry's two answers are generated, a heart and a speaker crossed out for a quiet place; the
        // finger to the lips never read at a bubble's size: the user, 2026-11-17.)
        const pict = { heart: 'icon-heart', shh: 'icon-mute' }[icon];
        const img = (pict ? s.add.image(x, y - h / 2, 'things', pict) : s.add.image(x, y - h / 2, this.icon(icon))).setDepth(D.fx + 0.51);
        this.add([g, img]);
        s.tweens.add({ targets: [g, img], y: '-=4', duration: 120, yoyo: true });
        s.time.delayedCall(ms, () => {
            s.tweens.add({ targets: [g, img], alpha: 0, duration: 200, onComplete: () => { g.destroy(); img.destroy(); } });
        });
        return [g, img];
    }

    // A look-out's porthole on a corridor's wall (population `LOOKOUTS`): the corridor's brass porthole (washed as its
    // props, 35%) with its glass taken out of the picture, the live sea behind it (the windows' view), a glint on it.
    porthole(x, y) {
        const s = this.scene, D = s.DEPTH, frame = 'porthole-bg', key = 'porthole-open';
        if (!s.textures.exists(key)) {
            const src = s.textures.getFrame('shipart', frame), w = src.width, h = src.height;
            const tex = s.textures.createCanvas(key, w, h), c = tex.getContext();
            c.drawImage(src.source.image, src.cutX, src.cutY, w, h, 0, 0, w, h);
            // (Its dark glass: a disc of 8.6 px round (13, 13.5) of the 26 x 27 picture.)
            c.globalCompositeOperation = 'destination-out';
            c.beginPath();
            c.arc(13, 13.5, 8.6, 0, Math.PI * 2);
            c.fill();
            tex.refresh();
        }
        const pic = s.add.image(x, y, key).setDepth(D.decor + 0.1);
        this.add([pic]);
        s.windowView?.mask.fillCircle(x, y + 0.5, 9);
        s.glassGfx?.fillStyle(0xffffff, 0.35).fillRect(x - 4, y - 4, 2, 1).fillRect(x - 5, y - 3, 1, 2);
        return pic;
    }

    // E at the binoculars on the promenade's sill (deck 6's fill, 13; the user, 2026-12-01: "Binoculars on a ledge"): she
    // turns to us behind them (the user, 2026-12-02: "On E press, she faces the screen, not turns her back to it"), and
    // the view through them shows until a key; then she is hers again.
    lookThrough(e) {
        const s = this.scene;
        if (this.carry || s.holding) return false;
        this.cut(async () => {
            s.player.setX(e.x);
            s.pose('front');
            await this.wait(350);
            // (The view: the Gdańsk winter swimmers, src/world/binoculars.js; the user's D5, 2026-12-02.)
            if (!window.__skipCloseups) await binocularView(s);
            s.pose('stand');
            // The first time, the club's badge: its close-up, then it is at the HUD's top right (as the socks and the
            // parasol: src/hud.js), "After viewing it for the first time, she earns a badge".
            if (!this.progress.has('morsow')) {
                s.hud?.expect('badge');
                this.progress.setFlag('morsow');
                writeSave(this.save);
                sfx.take();
                if (window.__skipCloseups) s.hud?.release('badge');
                else await this.showCloseup('morsow-badge', () => s.hud?.release('badge'));
            }
        });
    }

    // E at a porthole (population `PORTHOLES`, look-out 2; the user, 2026-11-23): she turns her back to us, looking out
    // of it, and the outside view (O) shows, the whole ship from outside; any movement key (or O, Esc) and the camera
    // is back with her (the ship scene's `enterOverview`, `leaveOverview`).
    lookOutOf(e) {
        const s = this.scene;
        if (this.carry || s.holding) return false;
        this.cut(async () => {
            s.player.setX(e.x);
            s.pose('back');
            await this.wait(450);
            // (Within the moment: as it ends she is in play again, the game held by the outside view.)
            if (s.overview) return;
            s.enterOverview();
            s.overview.porthole = true;
        });
    }

    // --- Each frame -----------------------------------------------------------------------------

    update(dt, time, input) {
        const s = this.scene, p = s.player;
        if (!this.built || !p) return;
        // Off a ladder between routes: she is on the route of the end she left it at.
        if (this.onLadder && s.mode !== 'ladder') {
            const L = this.onLadder;
            s.route = p.y <= L.y1 + 2 ? L.routeTop : L.routeBottom;
            this.onLadder = null;
        }
        // (Taken from play on a crate's lid, by a hit: it bursts all the same.)
        if (this.stomp && s.mode !== 'play') this.endStomp();
        this.updateDuct(input, time, dt);
        this.updateLadders(time);
        this.updateSpecials(time);
        if (s.route !== this.lastRoute) this.refresh();
        this.people.update(dt, time);
        // (Each mover's sounds are from its route: heard on its side of the ship's side only, the user's D11.)
        for (const m of this.movers) {
            sfx.speaker(m.def?.route);
            m.update(dt, time);
        }
        sfx.speaker(null);
        // (Listening at the choir's door: any key of play gives her back, src/world/choir.js.)
        for (const c of this.choirs ?? []) c.held(input);
        this.carryBox.update();
        this.story.update(dt, time, input);
        this.updateQuirks(time, input);
        this.updateHud();
        // (Her raised fist is 6 to 9 px in front of her middle, 49 to 53 px over her feet, in both
        // frames of the glide: the shaft comes up out of it, the crook hangs under it, and the
        // parasol is drawn behind her so that the hand is on the shaft, not under it.)
        if (this.parasol?.visible) this.parasol.setPosition(p.x + (p.flipX ? -8 : 8), p.y - PLAYER.height + 18).setFlipX(p.flipX).setDepth(p.depth - 0.01);
    }

    // Gusts along the ship's side push her aft while she is in the air (src/world/outside.js).
    push(dt, onFloor) {
        const x = this.scene.player.x;
        for (const g of this.winds) g.push(dt, onFloor);
        // A gust carrying her (the balconies, the bow): a faint tremor while it does.
        if (this.scene.player.x !== x) rumbleNow('gust', 400);
        this.offPartition();
    }

    // A balcony's partition is a wall, never a ledge: coming down on its top she slips off it, to
    // the side she is more on.
    offPartition() {
        const s = this.scene, p = s.player;
        if (s.route !== OUTSIDE || p.body.velocity.y < 0) return;
        const half = PLAYER.bodyWidth / 2;
        for (const z of this.wallZones) {
            const dx = p.x - z.x, reach = z.width / 2 + half;
            if (z.width > 6 || Math.abs(dx) >= reach || p.body.bottom < z.body.top - 3 || p.body.bottom > z.body.top + 12) continue;
            // (The way she is going, if she is going anywhere: a vault carries on over it.)
            const vx = p.body.velocity.x;
            const to = z.x + (Math.abs(vx) > 20 ? Math.sign(vx) : dx >= 0 ? 1 : -1) * (reach + 0.5);
            p.body.x += to - p.x;
            p.x = to;
            return;
        }
    }

    // E: a cart's end, a pickup, a switch, a hatch.
    interact() {
        const s = this.scene, p = s.player;
        // Bumbot in her arms: no hand for anything, but she can still look (`look`: cabin 8206's desk seen close).
        if (!s.holding && this.story.interact()) return true;
        for (const t of this.pushables) {
            if (this.carry || s.holding) break;          // her hands are full
            if (t.route !== s.route || Math.abs(p.y - t.y) > 4 || (t.flag && this.progress.has(t.flag) && !t.free)) continue;
            if (!this.met(t.needs)) continue;
            const side = p.x < t.x ? -1 : 1;
            if (t.sides && side !== t.sides) continue;
            const end = t.width / 2 + PLAYER.bodyWidth / 2;
            // (A cart by the wall: she steps to its end and takes hold.)
            if (t.top && Math.abs(Math.abs(p.x - t.x) - end) < 18) p.body.reset(t.x + side * (end + 1), p.y);
            if (Math.abs(Math.abs(p.x - t.x) - end) < 10) return s.startPush(t);
        }
        for (const t of this.things) {
            // (`holding`: a thing she can take with Bumbot in her arms: book 15 on the way home. `used`: there, but nothing
            // more to do at it until her next respawn: the linen cart.)
            if (!t.interact || t.done || t.used || !this.usable(t) || (s.holding && !t.look && !t.holding)) continue;
            if (Math.abs(p.x - t.x) > (t.reach ?? 18)) continue;
            // (`from`: taken only standing that high, the plant from the maid's bed; else from the floor or up there.)
            if (t.from != null ? Math.abs(p.y - (t.y - t.from)) > 4 : (Math.abs(p.y - t.y) > 8 && Math.abs(p.y - (t.level ?? t.y)) > 8)) continue;
            if (t.high && Math.abs(p.y - t.level) > 8) continue;
            if (t.interact() !== false) return true;
        }
        return false;
    }

    // `needs`: a flag's name, or a condition ("broken:<id>").
    met(needs) {
        return !needs || (needs.includes(':') ? this.cond(needs) : this.progress.has(needs));
    }

    shown(t) {
        if (t.done || !this.met(t.needs)) return false;
        if (t.after && !this.cond(t.after)) return false;
        if (t.until && this.cond(t.until)) return false;
        return t.route === 'inside' || t.route === this.scene.route || t.route === this.peek;
    }

    // Whether she can use a thing, or set it off: it is there, and on her side of the wall (the user, 2026-12-17). What is inside is built and shown
    // wherever she is, so from the promenade, the boat walkway and the balconies she used what stood behind the ship's side at her height: Bliss's dance,
    // the Library's armchairs, the jackpot, the deliveries.
    usable(t) {
        return t.route === this.scene.route && this.shown(t);
    }

    showParasol(on) {
        const s = this.scene;
        if (!this.parasol) {
            if (!on) return;
            this.parasol = s.add.image(0, 0, 'things', 'parasol-open').setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.02);
            this.add([this.parasol]);
        }
        this.parasol.setVisible(on);
    }

    // What a flag changes (the builder's `flagGives`): a verb learned at a beat, another flag.
    onFlag(name) {
        for (const g of this.data.flagGives[name] || []) {
            const [type, what] = g.split(':');
            if (type === 'verb') {
                this.progress.learn(what);
            } else {
                this.progress.setFlag(what);
            }
        }
        if (name === 'drain') this.drainPool(false);
        this.story.onFlag(name);
        this.refresh();
    }

    // The first pool drains (population §6.7; remade 2026-11-24, docs/pool-remake-log.md): its water goes down the
    // drain's grate at the tank's aft end, a funnel in its surface over the grate, and with it the swimming; the
    // tank's wall is wet for a while where the water stood, and puddles lie on its floor.
    drainPool(atOnce) {
        const s = this.scene, h = this.data.hatchPool, lido = this.data.lido, P = this.pool;
        const pool = s.pools.find(w => h.x > w.x0 && h.x < w.x1 && w.deck === 11);
        if (!pool) return;
        const out = () => {
            // No water left: no swimming; if she was in it, she stands in the tank.
            s.pools = s.pools.filter(w => w !== pool);
            if (s.mode === 'swim' && s.pool === pool) {
                s.mode = 'play';
                s.pool = null;
                s.player.setDepth(s.DEPTH.player);
                s.player.body.enable = true;
                s.player.body.reset(s.player.x, pool.bottom);
                s.takeoffY = pool.bottom;
                s.swimUp = 0;
                s.swimG?.clear();
                s.pose('stand');
            }
            [pool.water, pool.ripples].forEach(o => o.setVisible(false));
            pool.gurgle?.destroy();
            this.poolClear(1);
        };
        if (atOnce) return out();
        // (The water is drawn down to the wall's foot, a few px under the floor she stands on: `pool.foot`.)
        const top = pool.y, foot = pool.foot ?? pool.bottom, depth = foot - pool.y, x0 = pool.x0, x1 = pool.x1, dx = lido.drainX;
        pool.gurgle = s.add.graphics().setDepth(s.DEPTH.poolWater + 0.02);
        this.add([pool.gurgle]);
        sfx.at(dx, top).drain(POOL.drainMs / 1000);
        rumble('drain');
        const wet = P.wet.obj, puddles = P.puddles.obj;
        // (The puddles: where on the floor's strip, how wide, each a little later to go than the last.)
        const spots = [[x1 - 150, 26], [x1 - 236, 18], [x1 - 318, 30], [x1 - 420, 20], [x0 + 60, 24], [dx + 2, 16]];
        const drawPuddles = k => {
            puddles.clear();
            spots.forEach(([x, w], i) => {
                const left = Phaser.Math.Clamp(1.15 - k - i * 0.03, 0, 1), half = Math.round(w / 2 * Math.min(1, left * 1.6));
                if (half < 2) return;
                // (On the floor's face, as if seen a little from above: a darker rim, a glint. The wet patch's look.)
                puddles.fillStyle(0x4d9be6, 0.75).fillRect(x - half, pool.bottom + 5, half * 2, 3);
                puddles.fillStyle(0x4d9be6, 0.75).fillRect(x - half + 2, pool.bottom + 4, half * 2 - 4, 5);
                puddles.fillStyle(0xffffff, 0.8).fillRect(x - half + 3, pool.bottom + 5, Math.max(1, Math.round(half / 3)), 1);
            });
        };
        s.tweens.addCounter({
            from: 0, to: 1, duration: POOL.drainMs,
            onUpdate: tw => {
                // (A slow start, as the valve opens; then steadily down.)
                const k = tw.getValue(), e = k < 0.15 ? (k / 0.15) ** 2 * 0.05 : 0.05 + (k - 0.15) / 0.85 * 0.95;
                const y = top + depth * e, left = foot - y;
                pool.y = y;
                // The water, its surface drawn down into a funnel over the grate.
                const dip = Math.min(left, 3 + 9 * Math.sin(Math.PI * Math.min(1, k * 1.25))), half = 7 + dip * 1.3;
                const g = pool.water.clear().fillStyle(0x4d9be6, 0.55);
                g.fillPoints([{ x: x0, y }, { x: dx - half, y }, { x: dx, y: y + dip }, { x: dx + half, y }, { x: x1, y },
                    { x: x1, y: foot }, { x: x0, y: foot }], true);
                g.fillStyle(0x8fd3ff, 0.9).fillRect(x0, y, dx - half - x0, 1).fillRect(dx + half, y, x1 - dx - half, 1);
                for (let i = 0; i <= dip; i++) {
                    const off = Math.round(half * (1 - i / Math.max(1, dip)));
                    g.fillRect(dx - off, y + i, 1, 1).fillRect(dx + off, y + i, 1, 1);
                }
                pool.ripples.y = y + 1;
                pool.ripples.setAlpha(0.5 * (1 - k));
                // The whirl in it, and bubbles coming up over the grate.
                const w = pool.gurgle.clear(), t = s.time.now;
                for (let i = 0; i < 6; i++) {
                    const a = t / 90 + i * 1.05, r = half * (1 - i / 6.5);
                    w.fillStyle(0xffffff, 0.85).fillRect(Math.round(dx + Math.cos(a) * r), Math.round(y + (i / 6) * dip), 2, 1);
                }
                for (let i = 0; i < 4; i++) {
                    const f = ((t / 420 + i * 0.27) % 1), by = foot - 2 - f * Math.max(0, left - dip - 2);
                    if (left > 6) w.fillStyle(0xc7e7ff, 0.9 * (1 - f)).fillRect(Math.round(dx + Math.sin(i * 2.3 + t / 300) * 5), Math.round(by), 1, 1);
                }
                // The wall above the water, wet; drops run down it.
                wet.clear().fillStyle(0x1a2a5c, 0.2).fillRect(x0, top, x1 - x0, y - top);
                for (let i = 0; i < 9; i++) {
                    const x = x0 + 30 + i * ((x1 - x0 - 60) / 8) + (i % 3) * 7, f = ((t / 900 + i * 0.37) % 1);
                    const yy = top + f * (y - top);
                    if (y - top > 6) wet.fillStyle(0xc7e7ff, 0.75 * (1 - f)).fillRect(Math.round(x), Math.round(yy), 1, 2);
                }
                // (The puddles only as the last of the water goes: under it they lay on the floor from the start.)
                puddles.setAlpha(Phaser.Math.Clamp((k - POOL.puddlesFrom) / (1 - POOL.puddlesFrom), 0, 1));
                if (k >= POOL.puddlesFrom) drawPuddles(0);
                else puddles.clear();
                this.poolClear(e);
                if (s.mode === 'swim' && s.pool === pool) {
                    // (Too shallow to swim: her feet find the floor.)
                    if (pool.bottom - y < 16) out();
                    else s.player.y = s.swimY();
                }
            },
            onComplete: () => {
                out();
                // (The wall dries; the puddles go, the one over the grate last.)
                s.tweens.addCounter({ from: 0, to: 1, duration: POOL.wetMs, onUpdate: tw => wet.setAlpha(1 - tw.getValue()), onComplete: () => wet.clear().setAlpha(1) });
                puddles.setAlpha(1);
                s.tweens.addCounter({ from: 0, to: 1.15, duration: POOL.puddleMs, onUpdate: tw => drawPuddles(tw.getValue()), onComplete: () => puddles.clear() });
            },
        });
    }

    // What shows now: things whose flag has come, things in the room she is in; rooms that appear.
    refresh() {
        if (!this.built) return;
        const s = this.scene, P = this.progress;
        this.lastRoute = s.route;
        for (const e of this.pending.slice()) {
            if (!this.met(e.needs)) continue;
            this.pending.splice(this.pending.indexOf(e), 1);
            this.placeTangerine(e);
        }
        for (const t of this.things) {
            if (t.keepShown) continue;      // (shown as the ship's side shows it: a ladder's card reader)
            const on = this.shown(t);
            for (const i of t.items) i.setVisible(on);
            if (t.lifted && this.carry?.kind === t.gives) t.lifted.forEach(i => i.setVisible(false));
            // (`aside`: a trolley pushed free is nobody's wall again, shown as it is.)
            if (t.zone?.body && (t.until || t.after)) t.zone.body.enable = on && !t.zone.aside;
        }
        this.people.refresh();
        this.library.refresh();
        for (const r of Object.values(this.rooms)) {
            if (!r.def) continue;
            r.hidden = !!r.needs && !P.has(r.needs);
            r.outside.forEach(o => o.setVisible(!r.hidden));
        }
        for (const cat of s.cats) {
            if (!cat.flag) continue;
            cat.hidden = !P.has(cat.needs);
            // (`notYet`: a place before his in the story is not done, the ship scene's `oneBumbot`.)
            if (cat.route === 'inside') cat.sprite.setVisible(!cat.hidden && !cat.away && !cat.notYet);
        }
        for (const g of this.gates || []) {
            const open = P.flagSet(g.needs);
            if (g.hide) g.tiles.forEach(t => t.setAlpha(open && !g.art ? 1 : 0));
            g.lid?.setVisible(!open);
            g.extra?.forEach(i => i.setVisible(!open));
        }
        // The books' and the things to find's counts (src/hud.js).
        s.hud?.refresh();
    }

    addColliders(p) {
        const s = this.scene;
        s.physics.add.collider(p, this.platZones, null, (_, z) => s.route === OUTSIDE
            && (z.plat.solid || (s.droppingThrough !== z.plat && !(s.overRail && s.gliding && z.plat.drop)
                && p.body.velocity.y >= 0 && p.body.bottom <= z.body.top + 10)));
        // (A partition is a wall, never a ledge: coming down on its top she slips off it.)
        s.physics.add.collider(p, this.wallZones, (_, z) => {
            // (The promenade's rope: pushed into, she shrugs and its card lights up, `blockedBy`.)
            const R = this.ropes?.find(r => r.zone === z);
            if (R && (p.body.blocked.right || p.body.blocked.left || p.body.touching.right || p.body.touching.left)) s.blockedBy(R.card);
        }, (_, z) => s.route === OUTSIDE && p.body.bottom > z.body.top + 5);
        for (const z of this.ductFloors) s.physics.add.collider(p, z, null, () => s.route === 'duct');
        for (const t of this.pushables) {
            s.physics.add.collider(p, t.zone, null, () => t.route === s.route
                && (!t.top || (t.block && s.pushing !== t) || (p.body.velocity.y >= 0 && p.body.bottom <= t.zone.body.top + 10 && s.pushing !== t)));
        }
        for (const t of this.lows) s.physics.add.collider(p, t.zone, null, () => t.route === s.route);
        // (`through`: one that a lunge goes past, the breakfast trolley.)
        // (A shelf on the wall holds her only when she comes down onto it, and stops her head from under it. At the very
        // top of a jump from the floor her feet are 1 px short of its top, inside its thickness, and the physics lifted
        // her onto it: the feather's shelf on deck 4 was reached from the floor aft of it, from 15 of 24 take-offs,
        // with no climb; found measuring F8, 2026-11-29. Met from the side within its thickness she is stopped at its
        // end, as at a wall's, and comes down.)
        const onto = (t) => {
            if (t.kind !== 'shelf') return true;
            const b = p.body, z = t.zone.body;
            if (b.prev.y + b.height <= z.top + 0.25 || b.prev.y >= z.bottom - 1) return true;
            b.x = b.center.x < z.center.x ? z.left - b.width : z.right;
            b.velocity.x = 0;
            return false;
        };
        for (const t of this.solids) s.physics.add.collider(p, t.zone, null, () => t.route === s.route && !(t.through && s.isLunging()) && !t.open?.() && onto(t));
        for (const r of this.robots ?? []) r.addCollider(p);
        // The lunge goes through a breakable, and it is gone for good. So does she coming down on top of a crate of tangerines, the galley's and deck 11's two
        // (the user, 2026-12-17: "A jump/fall on top of a tangerine crate must break it like a dash does"): `stompOn`, one at a time.
        const onTop = t => t.splinters && s.mode === 'play' && !s.gagPending && !this.spent && p.body.velocity.y > 0 && p.body.prev.y + p.body.height <= t.zone.body.top + 1;
        for (const t of this.breakables) {
            s.physics.add.collider(p, t.zone, null, () => {
                if (t.route !== s.route || t.done) return false;
                if (!s.isLunging()) {
                    if (onTop(t)) this.stompOn(t);
                    return true;
                }
                this.breakThing(t);
                return false;
            });
        }
    }

    // She has come down on a crate (`CRATE.stomp`): she stands on its lid, knees bent, the crate shaking under her; then it gives way and she sinks through it onto what is
    // under it, the floor or the next crate: that one holds her until she has jumped again (`spent`).
    stompOn(t) {
        if (this.stomp) return;
        const s = this.scene;
        this.stomp = { t, at: s.time.now, step: 'lid', xs: t.items.map(i => i.x) };
        sfx.at(t.x, t.y).land('deck');
        rumble('land');
    }

    // Each frame of play: true while the crate has her.
    stomping(time) {
        const s = this.scene, p = s.player, down = p.body.blocked.down || p.body.touching.down;
        if (this.spent) {
            this.spent.stood ||= down;
            if (this.spent.stood && !down && !this.stomp) this.spent = null;
        }
        const k = this.stomp;
        if (!k) return false;
        const ms = time - k.at, A = CRATE.stomp;
        // (With a load, or Bumbot, in her arms her own knees are the fall's.)
        if (this.carry || s.holding) s.pose('fall');
        else {
            p.anims.stop();
            p.setTexture('her', s.cache.json.get('her-meta').anims.call[1]);
        }
        if (k.step === 'lid') {
            p.body.setVelocity(0, 0);
            k.t.items.forEach((i, n) => i.setX(k.xs[n] + (Math.floor(ms / 30) % 2 ? 1 : -1)));
            if (ms >= A.holdMs) {
                k.step = 'sink';
                k.at = time;
                this.spent = { stood: false };
                if (!k.t.done) this.breakThing(k.t, true);
            }
        } else if (k.step === 'sink') {
            p.body.setVelocity(0, A.sink);
            if (down && ms > 60) {
                k.step = 'stand';
                k.at = time;
                p.body.setVelocity(0, 0);
            }
        } else {
            p.body.setVelocity(0, 0);
            if (ms >= A.landMs) this.stomp = null;
        }
        s.takeoffY = p.y;
        s.lastGroundedAt = time;
        s.grounded = true;
        return true;
    }

    endStomp() {
        const { t, step } = this.stomp;
        this.stomp = null;
        if (step === 'lid' && !t.done) this.breakThing(t, true);
    }

    // A breakable smashed (by her lunge, or under her feet, `above`; the piñata by a lob too): gone for good.
    breakThing(t, above = false) {
        const s = this.scene;
        t.done = true;
        // (What stands on it goes with it: the dash takes both of deck 11's.)
        for (const o of this.breakables) if (o.on === t.id && !o.done && !above) this.breakThing(o);
        // (The galley's crate breaks into its own pieces, its tangerines hopping out: src/world/crate.js.)
        if (t.splinters) {
            if (above) sfx.at(t.x, t.y).giveWay(); else sfx.at(t.x, t.y).smash();
            this.popping = new CrateBreak(this, t, s.player.flipX ? -1 : 1, above);
            this.movers.push(this.popping);
        } else s.smash(t.x, t.y - (t.hang ?? 0) - 12);
        if (t.hang) this.confetti(t.x, t.y - t.hang - 10, t.y);
        if (t.lowZone) this.low = this.low.filter(z => z !== t.lowZone);
        this.save.broken.push(t.id);
        this.secretFound(t.id);                 // (the piñata, the galley's crate)
        t.items.forEach(i => i.destroy());
        t.items = [];
        t.zone.destroy();
        this.refresh();
        this.popping = null;
    }

    // A thrown tangerine that meets a thing hung up (the piñata) brings it down (docs/plan-three-uses.md §2), however it was thrown: a lob only until 2026-12-19, the user:
    // "Any hit with a tangerine should work here". The fruit is 4 px from its middle, and its bounce off has begun by now. Anything else breakable it only bounces off.
    lobbedInto(t) {
        if (!t.thrown) return false;
        const x = t.img.x, y = t.img.y;
        // (A thing to find up on a shelf was knocked down to the floor by a lob until 2026-12-02; the user: "No need
        // for that, she has to jump to the shelf.")
        for (const b of this.breakables) {
            if (!b.hang || b.done || b.route !== t.route) continue;
            const z = b.zone.body;
            // (Its string too, from its back to the ceiling: a throw in a jump goes over it.)
            const string = b.string && Math.abs(x - b.x) < 9 && y < z.top && y > b.y - ROOM.height;
            if (!string && (x < z.left - 9 || x > z.right + 9 || y < z.top - 9 || y > z.bottom + 9)) continue;
            this.scene.loose.remove(t);
            this.breakThing(b);
            return true;
        }
        return false;
    }

    // A burst of paper and sweets, coming down to the floor (the pinata).
    confetti(x, y, floor) {
        const s = this.scene, colours = [0xe83b3b, 0xf9c22b, 0x4d9be6, 0x1ebc73, 0xf68181, 0xffffff];
        for (let i = 0; i < 26; i++) {
            const bit = s.add.rectangle(x + Phaser.Math.Between(-6, 6), y, 2 + (i % 2), 2, colours[i % colours.length]).setDepth(s.DEPTH.fx);
            this.add([bit]);
            const dx = Phaser.Math.Between(-46, 46);
            s.tweens.add({ targets: bit, x: bit.x + dx * 0.5, y: y - Phaser.Math.Between(8, 30), duration: 200, ease: 'Quad.easeOut',
                onComplete: () => s.tweens.add({ targets: bit, x: bit.x + dx * 0.5, y: floor - 1, angle: Phaser.Math.Between(-200, 200),
                    duration: Phaser.Math.Between(500, 900), ease: 'Quad.easeIn',
                    onComplete: () => s.tweens.add({ targets: bit, alpha: 0, delay: 2500, duration: 600, onComplete: () => bit.destroy() }) }) });
        }
    }

    // How much is left of what she carries, where it runs out: a bar under her (src/loadbar.js).
    updateHud() {
        this.loadBar?.update(this.carry?.kind, this.carryBox.left());
    }

    buildHud(layer) {
        this.loadBar = new LoadBar(this.scene, layer);
        this.refresh();
    }
}
