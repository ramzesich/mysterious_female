// The ship's people (GAME_DESIGN.md §6.1.6, docs/population.md §1 and §7): crew who ask for things,
// passengers who are in the way, and scenery people. Each stands, or walks a loop (stopping here and
// there), may carry something with them (a cart), may show a pictogram bubble when she is near, and
// may do something when she touches them: a fright, a spilled tray. Sprites: assets/sprites/people
// (tools/cast.py, tools/build_people.py).

import { PLAYER, CRY, PEOPLE_IDLE, WAITER } from '../config.js';
import { sfx } from '../sfx.js';

const M = 48;                           // px per metre
// Where the eating hand's fist is in each frame of someone's `bite` clip (found frame by frame on
// the 96 px frames, composed offline with the fruit at the game's offsets, 2026-11-16): px ahead of
// their middle, px over their feet. The tangerine sits in it all the way, drawn behind the figure
// so that the fingers close over it: to the mouth, a bite (frames 2 and 3), the hand down, chewing.
const FISTS = {
    porter: [[17, 35], [14, 41], [6, 46], [9, 46], [17, 36], [17, 36], [17, 35], [17, 35]],
    paperboy: [[14, 36], [13, 41], [10, 48], [11, 46], [12, 38], [12, 38], [13, 38], [13, 38]],
    paperwoman: [[13, 37], [10, 43], [8, 49], [10, 47], [12, 38], [12, 38], [13, 37], [13, 37]],
    // (Deck 5's strollers, pacer, browsers at the posters and cleaner, deck 4's tourist: their `bite` made 2026-11-30 as
    // the porter's is, from a holding pose back to it, the user's approval; each hand traced frame by frame on a grid,
    // assets/source/people/tries-eat/, `hold/fists.json` there.)
    // (The two made again on 2026-12-03, row 82: their new `bite`'s hand set on a grid, the trace having fallen on her
    // arm and their foreheads: assets/source/people/couple6-remake/fists_by_hand.py.)
    // (Then 1 px out and 1 px up in every frame, the user's.)
    atriumwoman: [[9, 38], [10, 42], [9, 44], [6, 46], [6, 46], [6, 46], [8, 45], [10, 43]],
    railman: [[9, 32], [11, 37], [11, 46], [7, 49], [7, 49], [8, 48], [12, 40], [10, 35]],
    res_pacer: [[9, 31], [10, 36], [10, 45], [7, 46], [6, 48], [10, 45], [12, 38], [9, 33]],
    line_a: [[11, 32], [10, 36], [9, 44], [7, 46], [6, 47], [9, 45], [11, 37], [11, 32]],
    line_b: [[13, 32], [14, 36], [10, 43], [7, 45], [8, 45], [12, 39], [15, 31], [13, 32]],
    line_c: [[11, 31], [12, 38], [8, 43], [6, 45], [6, 45], [9, 41], [11, 36], [12, 32]],
    cleaner: [[14, 31], [14, 37], [10, 43], [7, 45], [7, 45], [10, 43], [14, 37], [11, 35]],
    tourist: [[15, 33], [13, 35], [9, 42], [7, 45], [7, 45], [9, 43], [14, 35], [15, 33]],
    // (Then the maitre d' at the Seven Seas and Shore excursions' agent, the user, 2026-11-30.)
    // (Deck 10's guest of 10230, 2026-12-12: his `bite` as the approved eaters' (people-rules B), his hand traced frame by
    // frame from his own stand (assets/source/people/guest10230-raw/README.md), frame 4's set by hand at his mouth.)
    guest10230: [[9, 29], [10, 34], [9, 42], [6, 44], [6, 46], [7, 44], [9, 42], [10, 34]],
    // (Deck 10's man photographing the dome, 2026-12-13: his free hand's pixels in each frame of his eating, the fruit's foot
    // on his palm, at his mouth in front of his fist: assets/source/people/domeman-raw/README.md.)
    domeman: [[15, 41], [12, 47], [11, 48], [11, 48], [11, 48], [11, 48], [13, 46], [16, 43]],
    // (Deck 10's officer, his tangerine out of his cap, 2026-12-13: on his palm, at his mouth: assets/source/people/officer_10-raw/README.md.)
    officer_10: [[12, 36], [11, 43], [10, 46], [10, 47], [10, 47], [12, 44], [15, 40], [14, 37]],
    maitre: [[12, 31], [13, 38], [7, 46], [7, 46], [8, 45], [10, 43], [13, 38], [12, 31]],
    agent: [[12, 33], [9, 43], [7, 45], [6, 47], [5, 47], [13, 36], [12, 33], [12, 33]],
    // (Deck 6's fill, 2026-12-02: the photographer, the model ship's guest, the gallery's three and the two power walkers,
    // their `bite` made as the approved eaters' (people-rules B); each hand traced frame by frame
    // (assets/source/people/tries-deck6/eat.py, `fists.json` there), in the game's terms as the approved preview laid the
    // fruit: its picture's top left 5 px left and 6 px up of the traced point, the frame by its canvas's middle and its
    // lowest row.)
    studio: [[12, 34], [11, 38], [7, 40], [6, 47], [4, 50], [9, 44], [11, 38], [12, 36]],
    modelguest: [[12, 31], [11, 40], [8, 45], [8, 46], [9, 44], [12, 38], [12, 33], [12, 31]],
    gallery_a: [[12, 31], [11, 37], [9, 42], [6, 45], [7, 44], [10, 38], [11, 33], [12, 31]],
    gallery_b: [[12, 32], [12, 34], [10, 42], [5, 49], [5, 49], [8, 45], [10, 42], [12, 34]],
    gallery_e: [[11, 31], [10, 38], [6, 44], [4, 46], [5, 45], [10, 41], [11, 35], [11, 31]],
    walkher: [[11, 31], [9, 39], [6, 44], [5, 44], [5, 47], [10, 39], [12, 31], [11, 31]],
    walkhim: [[9, 32], [13, 36], [9, 43], [8, 45], [7, 49], [9, 43], [10, 41], [13, 36]],
    // (Deck 7's two at the plaques, row 89, 2026-12-05: traced as deck 6's, assets/source/people/plaquewoman-raw/build.py; their
    // hand comes down a frame later, at 6: `BITE_AT`.)
    plaquewoman: [[5, 31], [8, 37], [8, 42], [5, 44], [5, 44], [7, 41], [7, 36], [8, 32]],
    plaqueman: [[10, 27], [11, 34], [10, 42], [7, 45], [7, 45], [9, 41], [10, 33], [10, 27]],
    // (Deck 7's carpet fitter, 2026-12-07: set on a grid, assets/source/people/fitter-raw/README.md.)
    fitter: [[10, 33], [10, 39], [9, 44], [6, 48], [6, 48], [8, 46], [11, 41], [11, 36]],
    // (The Arcade's girl, 2026-12-07: set on a grid, assets/source/people/vrgirl-raw/README.md.)
    vrgirl: [[9, 25], [9, 28], [8, 29], [8, 29], [9, 29], [10, 28], [10, 26], [9, 25]],
    // (Deck 11's man with the elastic band, 2026-12-17: his open hand set on a grid, the fruit's foot on his palm.)
    bandman: [[13, 35], [15, 39], [9, 46], [8, 48], [7, 48], [10, 46], [13, 42], [13, 35]],
    // (Deck 8's steward polishing the handrail, kneeling, 2026-12-10: traced, frames 4 and 6 set on the skin map,
    // assets/source/people/polisher-raw/setup.py.)
    polisher: [[14, 26], [13, 29], [8, 35], [6, 36], [6, 37], [7, 35], [10, 35], [14, 29]],
    // (Deck 9's kid in a towel cape, row 63, 2026-12-11: set on a grid of his built frames, the fruit composed on each at 8x;
    // at the mouth 1 px forward and down, off his nose.)
    capekid: [[6, 18], [8, 22], [5, 23], [6, 24], [6, 24], [7, 22], [7, 18], [6, 18]],
    // (Deck 9's holiday granny on her scooter, row 73, 2026-12-12: set by eye on a grid of the people sheet's own cells, her
    // hand frame by frame, the fruit's foot on her fingers (assets/source/people/scooter-raw/hands.py, `--fists` lays it
    // there); then every state checked in the game both ways (docs/part-11-round-3/deck9/r73_eat_frames.py). The user: a
    // first trace, on her shrunk canvas, had it under her hand.)
    scooter: [[3, 31], [3, 36], [1, 38], [2, 39], [2, 40], [2, 40], [2, 39], [1, 35]],
};
const DECK6_EATERS = ['studio', 'modelguest', 'gallery_a', 'gallery_b', 'gallery_e', 'walkher', 'walkhim'];
// (Their clip's frames, from 0: the bite at the mouth, and the hand coming down with a piece gone; the porter's and the
// paper rounds' by default.)
const BITE_AT = { atriumwoman: [3, 5], railman: [3, 5], res_pacer: [3, 5], line_a: [3, 5], line_b: [3, 5], line_c: [3, 5],
                  cleaner: [3, 5], tourist: [3, 5], maitre: [3, 5], agent: [3, 5],
                  ...Object.fromEntries(DECK6_EATERS.map(w => [w, [3, 5]])), plaquewoman: [3, 6], plaqueman: [3, 6], fitter: [3, 5], vrgirl: [3, 5],
                  polisher: [3, 6], capekid: [3, 5], scooter: [3, 6], guest10230: [3, 5], domeman: [3, 6], officer_10: [3, 5], bandman: [3, 5] };
// (The bitten pictures moved a little on some hands, px forward and down, by bite: the user, 2026-11-30: "Move the not
// whole tangerine 1 px out (right) and 1 px up"; the man beside her: the half under his hand, lifted onto it.)
const BITE_OFF = Object.fromEntries(['res_pacer', 'line_a', 'line_c', 'tourist'].map(w => [w, { 1: [1, -1], 2: [1, -1] }]));
// (Deck 10's guest of 10230: the bottom half 2 px up, the user, 2026-12-12: "when there's a bottom half of the tangerine left,
// it should be shifted up 1px", then "one more px up".)
BITE_OFF.guest10230 = { 2: [0, -2] };
// (The rail couple's man had { 2: [0, -3] } until he was made again, 2026-12-03: his new hand holds the half where it lies.)
// Whose hand the fruit is drawn over, covering the palm (the user, 2026-11-16: the steward's sat
// behind his palm); the others' fingers close over it.
const FRUIT_OVER = new Set(['paperboy', 'paperwoman', 'atriumwoman', 'railman', 'res_pacer', 'guest10230', 'line_a', 'line_b', 'line_c', 'cleaner', 'tourist', 'maitre', 'agent',
                            ...DECK6_EATERS, 'plaquewoman', 'plaqueman', 'fitter', 'vrgirl', 'polisher', 'capekid', 'scooter', 'domeman', 'officer_10', 'bandman']);
const BITES = ['tangerine', 'tangerine-bit1', 'tangerine-bit2'];
const BUBBLE = { w: 22, h: 20, rise: 8 };

// A clip's frames a second: an idle clip on the idles' own clock (`PEOPLE_IDLE`), any other its sheet's.
// Sounds on a clip's own frames (`<who>-<clip>`: [frame from 0, effect]), heard from where they are: a sip where the cup
// is at the mouth, a lick where the cone is (part 5: eating and drinking were silent).
const CLIP_SOUNDS = {
    'engineer-sip': [[2, 'sip'], [13, 'sip']],
    'wed_guest_a-sip': [[7, 'sip']],
    // (The kid's toes into the kids' pool.)
    'poolkid_a-dip': [[11, 'plop']],
    'husband-eat': [[4, 'lick']],
    // (The gangway officer's lunch, `OFFICER_LUNCH.seq`'s places: a bite of the sandwich, the bite again, his jaw.)
    'officer-lunching': [[10, 'munch'], [16, 'munch'], [22, 'munch']],
};
const clipFps = (p, clip) => (/^idle\d*$/.test(clip) ? PEOPLE_IDLE.fps : p.meta.fps[clip] ?? 8);

// How far back someone who stands aside goes, in depth: behind the others of the people and what they carry, never
// behind what hangs on the wall. (It was 0.2, which put them under the props' own depth: thrown a tangerine, the
// Seven Seas' waiter stood aside with the pantry's plate drawn across his head; the user, 2026-11-29.)
const ASIDE_BACK = 0.045;

export class People {
    constructor(world) {
        this.world = world;
        this.scene = world.scene;
        this.meta = this.scene.cache.json.get('people-meta')?.people ?? {};
        this.list = [];
        this.byId = {};
    }

    has(who) {
        return !!this.meta[who];
    }

    // One person from the population's data: { id, who, x, y, route, face, idle, walk, touch, carry,
    // until, after, layer, bubble }.
    add(def) {
        const s = this.scene, D = s.DEPTH;
        const meta = this.meta[def.who];
        if (!meta) return null;            // not drawn yet
        const inside = def.route === 'inside';
        // (`under`: behind a counter the game draws itself, which is the decor's own picture: Restaurant Reservations'
        // clerk, his head and shoulders over his desk.)
        const depth = !inside ? D.exterior + 0.135 : def.layer === 'under' ? D.decor - 0.1 : def.layer === 'behind' ? D.decor + 0.09 : def.layer === 'back' ? D.decor + 0.12
            : def.layer === 'front' ? D.player + 0.02 : def.layer === 'ahead' ? D.props + 0.15
            : def.layer === 'stairs' ? D.onFrontStairs : def.layer === 'flight' ? D.playerBehind - 0.02 : D.props + 0.05;
        // (`stairs`: on the atrium's double staircase, between its steps and its near balustrade, as she is when she
        // climbs it: the photographer and the bride of deck 5's photo session, the user, 2026-12-12. `flight`: on a stair hall's
        // flight, its rail in front of them and she too, coming up out of the floor by them: the security officer on deck 5's.)
        // (`ahead`: in front of the props' own fittings, a lift's frame (DEPTH.props + 0.1), still behind her: the wedding
        // guests waiting at deck 7's forward lift on the way home, the user, 2026-12-03, "Fix the layering here".)
        // (`pose`: turned to us at a rail ("front"), or away, reading a wall ("back").)
        const sprite = s.add.sprite(def.x, def.y - (def.dy ?? 0), 'people', meta[def.pose] ?? meta.stand).setOrigin(0.5, 1).setDepth(depth);
        sprite.setFlipX((def.face ?? 1) < 0);
        sprite.on('animationupdate', (anim, frame) => {
            const at = CLIP_SOUNDS[anim.key.slice(7)]?.find(([i]) => i === frame.index - 1);
            if (at && sprite.visible) sfx.at(sprite.x, sprite.y, def.route)[at[1]]();
        });
        this.world.add([sprite]);
        const p = { ...def, sprite, meta, items: [sprite], dir: def.face ?? 1, x: def.x, pausedUntil: 0, attached: [], state: 'idle' };
        // What goes along with them (the porter's cart): pieces of the ship's atlas, in front or behind.
        for (const a of def.carry ?? []) {
            // ("@name": a picture drawn by the game, not a piece of the atlas: a tray.)
            this.world.carryBox.textures();
            const img = (a.frame.startsWith('@') ? s.add.image(def.x, def.y, a.frame.slice(1)) : s.add.image(def.x, def.y, 'shipart', a.frame))
                .setOrigin(0.5, 1).setDepth(depth + (a.front ? 0.01 : -0.01));
            this.world.add([img]);
            p.attached.push({ ...a, img });
            p.items.push(img);
        }
        // What of them is behind the furniture they sit at, a frame of theirs of its own drawn behind the map's pieces
        // (her husband's far leg under his table, `under`: a clip of one frame on his own canvas).
        if (def.under && meta.anims[def.under]) {
            p.underPic = s.add.sprite(def.x, def.y - (def.dy ?? 0), 'people', meta.anims[def.under][0]).setOrigin(0.5, 1)
                .setDepth(D.decor + 0.09).setFlipX((def.face ?? 1) < 0);
            this.world.add([p.underPic]);
            p.items.push(p.underPic);
        }
        // Built furniture they stand behind, drawn again in front of them (a bar's counter).
        // (Kept as `coverPics`: a scene that gets them up hides them, her husband standing up from his chair.)
        p.coverPics = [];
        for (const c of def.cover ?? []) {
            const img = s.add.image(c.x, def.y - (c.dy ?? 0), 'shipart', c.frame).setOrigin(0.5, 1).setDepth(depth + 0.005).setFlipX(!!c.flip);
            this.world.add([img]);
            p.coverPics.push(img);
        }
        // The waiter's tables (`serve`): his clip at a table, one picture of him with his tray, cloche and the plate
        // (assets/ship/waiter/, assets/source/people/waiter-raw/serve/), and each table's plate once he has served it.
        if (def.serve && s.textures.exists('waiter-serve')) {
            const m = s.cache.json.get('waiter-serve-meta');
            p.serveMeta = m;
            // (His clip at a table and the plate it leaves stand as he does, `dy`: 1 px down since 2026-12-03.)
            p.serveSprite = s.add.sprite(def.x, def.y - (def.dy ?? 0), 'waiter-serve', 0).setDepth(depth).setVisible(false);
            this.world.add([p.serveSprite]);
            const pw = s.textures.getFrame('waiter-plate').width;
            p.tables = def.serve.map(t => {
                // (He stands on the far side of the table's middle from the diner he faces; the plate where the clip
                // leaves it, turned with him.)
                const x = t.x - t.dir * WAITER.stand, flip = t.dir > 0;
                const sx = flip ? m.cell[0] - 1 - m.stand[0] : m.stand[0];
                const col = flip ? m.cell[0] - m.plate[0] - pw : m.plate[0];
                const plate = s.add.image(x - sx + col, def.y - (def.dy ?? 0) - m.stand[1] + m.plate[1], 'waiter-plate').setOrigin(0)
                    .setFlipX(flip).setDepth(D.props + 0.01).setVisible(false);
                this.world.add([plate]);
                return { x, dir: t.dir, plate, plated: false };
            });
        }
        // Their wish: a thought cloud with its picture, over their head (src/popup.js). `bubbleItems`
        // keeps the calls made on the old bubble and its icon: shown or not, its picture changed
        // (`setTexture` of a `world.icon()` key), a hop (`world.nudge`'s tween of `y`).
        if (def.bubble) p.bubbleItems = s.popups.wish(p, def.bubble.icon);
        this.idle(p);
        this.place(p);
        this.list.push(p);
        this.byId[def.id] = p;
        return p;
    }

    anim(p, clip, { loop = true, speed = 1 } = {}) {
        const frames = p.meta.anims[clip];
        if (!frames) return false;
        const key = `people-${p.who}-${clip}`;
        const s = this.scene;
        if (!s.anims.exists(key)) {
            s.anims.create({ key, frames: frames.map(f => ({ key: 'people', frame: f })), frameRate: clipFps(p, clip), repeat: -1 });
        }
        if (p.sprite.anims.currentAnim?.key !== key || !p.sprite.anims.isPlaying) p.sprite.anims.play({ key, repeat: loop ? -1 : 0 });
        p.sprite.anims.timeScale = speed;
        return true;
    }

    idle(p) {
        p.state = 'idle';
        // (`still`: held in a clip's last frame: sat down on the floor.)
        if (p.still && p.meta.anims[p.still]) {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.anims[p.still].at(-1));
            return;
        }
        // (`cycle`: clips in turn, each so many times, round and round: the maid's bed-making and her stretch.)
        if (p.cycle?.length) return this.cycleIdle(p, 0);
        // (`hold`: standing as the first frame of that clip, the waiter with his tray up.)
        if (p.hold && p.meta.anims[p.hold]) {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.anims[p.hold][0]);
            return;
        }
        if (!p.idle || !this.anim(p, p.idle)) {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta[p.pose] ?? p.meta.stand);
        }
    }

    cycleIdle(p, k) {
        const [clip, times] = p.cycle[k % p.cycle.length];
        if (!this.anim(p, clip, { loop: false })) return;
        p.sprite.anims.play({ key: `people-${p.who}-${clip}`, repeat: times - 1 });
        p.sprite.once('animationcomplete', () => { if (p.state === 'idle') this.cycleIdle(p, k + 1); });
    }

    // A clip played once (a shake of the head, eating), then back to idling. Resolves when it is over.
    // (`stay`: held in its last frame, still acting, for the next clip: the sushi chef's trade.)
    play(p, clip, { times = 1, hold = 0, speed = 1, stay = false } = {}) {
        return new Promise(resolve => {
            const frames = p.meta.anims[clip];
            if (!frames) {
                this.scene.time.delayedCall(600 + hold, resolve);
                return;
            }
            const key = `people-${p.who}-${clip}`;
            if (!this.scene.anims.exists(key)) {
                this.scene.anims.create({ key, frames: frames.map(f => ({ key: 'people', frame: f })), frameRate: clipFps(p, clip), repeat: -1 });
            }
            p.state = 'acting';
            p.sprite.anims.play({ key, repeat: times - 1 });
            p.sprite.anims.timeScale = speed;
            p.sprite.once('animationcomplete', () => {
                p.sprite.anims.timeScale = 1;
                if (stay) return resolve();
                this.scene.time.delayedCall(hold, () => {
                    if (p.state === 'acting') this.idle(p);
                    resolve();
                });
            });
        });
    }

    // Someone looking out of a doorway is inside the room: seen only through its opening (`x0`..`x1`,
    // `top`..`bottom`, world px), never over the frame or the wall beside it (the user, 2026-11-18:
    // a boy's cap stuck through the door frame).
    doorway(p, x0, x1, top, bottom) {
        if (!p) return;
        p.door = { x0, x1, top, bottom };
        this.cropToDoor(p);
    }

    // (Their picture cut to the opening, in the picture's own unflipped px: turned, mirrored.)
    cropToDoor(p) {
        const d = p.door, sp = p.sprite, fw = sp.frame.width, fh = sp.frame.height;
        const left = sp.x - fw * sp.originX, top = sp.y - fh * sp.originY;
        const a = Math.max(0, Math.min(fw, d.x0 - left)), b = Math.max(0, Math.min(fw, d.x1 - left));
        const u0 = sp.flipX ? fw - b : a;
        const v0 = Math.max(0, d.top - top), v1 = Math.min(fh, d.bottom - top);
        sp.setCrop(u0, v0, b - a, v1 - v0);
    }

    place(p) {
        p.sprite.x = p.x;
        p.sprite.setFlipX(p.dir < 0);
        if (p.underPic) {
            p.underPic.x = p.x;
            p.underPic.setFlipX(p.dir < 0);
        }
        if (p.door) this.cropToDoor(p);
        for (const a of p.attached) {
            a.img.x = p.x + p.dir * a.dx;
            a.img.y = p.y - (a.dy ?? 0);
            a.img.setFlipX(p.dir < 0 !== !!a.flip);
        }
    }

    shown(p) {
        const P = this.world.progress;
        if (p.gone) return false;
        if (p.until && this.world.cond(p.until)) return false;
        if (p.after && !this.world.cond(p.after)) return false;
        return p.route === 'inside' || p.route === this.scene.route || p.route === this.world.peek;
    }

    refresh() {
        for (const p of this.list) {
            const on = this.shown(p);
            p.on = on;
            for (const i of p.items) i.setVisible(on);
            if (!on) p.bubbleItems?.forEach(i => i.setVisible(false));
            // (At a table the waiter is his clip's picture, his own and his tray's hidden.)
            if (p.serving) {
                p.sprite.setVisible(false);
                for (const a of p.attached) a.img.setVisible(false);
                p.serveSprite.setVisible(on);
            }
        }
    }

    update(dt, time) {
        const s = this.scene, her = s.player;
        const playing = s.mode === 'play' || s.mode === 'push';
        for (const p of this.list) {
            if (!p.on) continue;
            // (Their sounds are from their route: heard on their side of the ship's side only, the user's D11.)
            sfx.speaker(p.route);
            // Only near her does anyone move: the ship is long.
            const near = Math.abs(p.x - her.x) < 900 && Math.abs(p.y - her.y) < 400;
            if (p.walk && near && p.state !== 'acting') this.walk(p, dt, time);
            if (p.bubbleItems) {
                const b = p.bubble;
                const show = playing && s.route === p.route && Math.abs(her.x - p.x) < (b.range ?? 4) * M && Math.abs(her.y - p.y) < 40
                    && (!b.when || this.world.cond(b.when)) && (!b.unless || !this.world.cond(b.unless));
                const bob = Math.round(Math.sin(time / 300) * 1.5);
                const by = p.y - (p.dy ?? 0) - PLAYER.height - BUBBLE.rise + bob;
                // (Its pop, but not again each time a scene or her going to and fro hides it a moment.)
                if (show && !p.bubbleShown && time > (p.bubbleQuietUntil ?? 0)) sfx.at(p.x, p.y).bubble();
                if (show) p.bubbleQuietUntil = time + 6000;
                p.bubbleShown = show;
                // (`bubbleDx`: over his own head in a picture of him with something, px from its middle.)
                const bx = p.x + (p.bubbleDx ?? 0);
                p.bubbleItems[0].setVisible(show).setPosition(bx, by);
                p.bubbleItems[1].setVisible(show).setPosition(bx, by - BUBBLE.h / 2);
            }
            if (p.touch && playing && s.route === p.route && !p.aside && !p.busy && !s.aside && this.touching(p, her)) this.world.touched(p);
        }
        sfx.speaker(null);
    }

    // Her cry (src/world/world.js `shout`): within its reach on her deck, a walker in her way stops
    // and turns aside for a while, a "!" over him; anyone else standing about turns to look, a heart
    // over the few who like cats, a finger to the lips in a quiet place (`hear` in the data; "own":
    // their part of the story answers it). Each is deaf to the next cry for a while.
    heard(cry) {
        const time = this.scene.time.now, her = this.scene.player;
        for (const p of this.list) {
            if (!p.on || p.owned || p.hear === 'own' || p.state === 'acting' || p.busy || time < (p.deafUntil ?? 0)) continue;
            if (!this.world.hears(p.x, p.y, p.route)) continue;
            p.deafUntil = time + CRY.deafMs;
            const top = p.y - (p.dy ?? 0) - PLAYER.height - 6;
            if (p.walk) {
                this.standAside(p);
                continue;
            }
            if (p.hear === '♥' || p.hear === 'shh') this.world.pop(p.x, top, p.hear === '♥' ? 'heart' : 'shh', 1500);
            // Turned to her a moment: only those standing about (not one at work at something, sat
            // down, or turned to us or to a wall, who must keep facing what they do).
            if (p.idle === 'idle' && !p.pose && !p.still) {
                const was = p.dir, to = her.x < p.x ? -1 : 1;
                if (to === was) continue;
                p.dir = to;
                this.place(p);
                this.scene.time.delayedCall(CRY.startleMs, () => {
                    if (p.dir !== to || p.state === 'acting') return;
                    p.dir = was;
                    this.place(p);
                });
            }
        }
    }

    // At a table: his clip, forward to serve (the plate left on the table), backward to clear it (the plate taken up,
    // under the cloche). Meanwhile he is at the table, out of her way (`busy`: no touch, no cry); she passes in front.
    serveAt(p, t, time) {
        const m = p.serveMeta;
        p.busy = true;
        p.serving = { t, t0: time, back: t.plated };
        this.place(p);
        const flip = t.dir > 0;
        p.serveSprite.setFlipX(flip).setOrigin((flip ? m.cell[0] - 1 - m.stand[0] : m.stand[0]) / m.cell[0], m.stand[1] / m.cell[1])
            .setPosition(p.x, p.y - (p.dy ?? 0)).setFrame(t.plated ? m.frames - 1 : 0).setVisible(true);
        p.sprite.setVisible(false);
        for (const i of p.attached) i.img.setVisible(false);
        if (t.plated) t.plate.setVisible(false);
    }

    serving(p, time) {
        const { t, t0, back } = p.serving, m = p.serveMeta;
        const k = Math.floor((time - t0) / 1000 * WAITER.fps);
        if (k < m.frames) {
            p.serveSprite.setFrame(back ? m.frames - 1 - k : k);
            return;
        }
        if (time - t0 < m.frames / WAITER.fps * 1000 + WAITER.afterMs) return;
        t.plated = !back;
        t.plate.setVisible(t.plated);
        p.serving = null;
        p.busy = false;
        p.serveSprite.setVisible(false);
        p.sprite.setVisible(true);
        for (const i of p.attached) i.img.setVisible(true);
        this.place(p);
        this.anim(p, p.walk.clip ?? 'walk');
    }

    // Bumped into (the waiter, 10f): he stops and steadies his tray, a wobble of what he carries, then goes on.
    steady(p) {
        const s = this.scene, time = s.time.now;
        p.pausedUntil = Math.max(p.pausedUntil, time + WAITER.steadyMs);
        p.sprite.anims.pause();
        for (const a of p.attached) {
            s.tweens.killTweensOf(a.img);
            s.tweens.add({ targets: a.img, angle: { from: -WAITER.wobble, to: WAITER.wobble }, duration: 90, yoyo: true, repeat: 3,
                onComplete: () => a.img.setAngle(0) });
        }
    }

    // A walker startled by her cry: he stops
    // and stands aside for a while, a "!" over him.
    standAside(p) {
        const time = this.scene.time.now;
        if (!p.aside) {
            p.aside = true;
            p.sprite.setDepth(p.sprite.depth - ASIDE_BACK);
        }
        // (Against the wall, out of her way: a little further from us, as the steward at a door.)
        p.cried = true;
        for (const i of p.items) i.setScale(0.94);
        p.pausedUntil = Math.max(p.pausedUntil, time + CRY.startleMs);
        // (The jogger jogs on the spot, looking round; the others freeze mid-step, holding
        // what they carry as they were: their standing frame would leave a tray in the air.)
        if (p.walk.clip !== 'run') p.sprite.anims.pause();
        this.world.pop(p.x, p.y - (p.dy ?? 0) - PLAYER.height - 6, 'alert', 1200);
        sfx.at(p.x, p.y).oh();
    }

    // A tangerine loose at someone's feet (docs/plan-three-uses.md §2). The porter stops to pick it
    // up and peels it by the wall (10 s clear); the waiter stops and pockets it; both spent. The
    // jogger hops it without a look. Anyone else standing about turns to look at it a moment.
    // True if it was taken.
    offered(t) {
        const s = this.scene, time = s.time.now, loose = s.loose;
        for (const p of this.list) {
            if (!p.on || p.owned || p.hear === 'own' || p.state === 'acting' || p.busy || p.gone) continue;
            if (p.walk && p.touch) {
                // (Anywhere along what she would bump into: his cart's front too, so that he stops
                // for it before his cart reaches her.)
                if (!loose.near(t, p.x + p.dir * (p.touch.dx ?? 0), p.y, p.touch.w / 2 + 4, 14, p.route)) continue;
                if (p.walk.clip === 'run') {
                    if (time < (p.hopUntil ?? 0)) continue;
                    p.hopUntil = time + 700;
                    s.tweens.add({ targets: p.sprite, y: p.y - 10, duration: 170, yoyo: true, ease: 'Quad.easeOut' });
                    continue;
                }
                this.takeFruit(p, t, p.touch.kind === 'spill' ? 'pocket' : 'peel');
                return true;
            }
            // Standing about: a look at it, a while.
            if (t.resting || p.walk || p.idle !== 'idle' || p.pose || p.still || time < (p.lookUntil ?? 0)) continue;
            if (t.route !== p.route || Math.abs(t.img.x - p.x) > 2 * M || Math.abs(t.img.y - p.y) > 50) continue;
            p.lookUntil = time + 4000;
            const was = p.dir, to = t.img.x < p.x ? -1 : 1;
            if (to === was) continue;
            p.dir = to;
            this.place(p);
            s.time.delayedCall(1800, () => {
                if (p.dir !== to || p.state === 'acting') return;
                p.dir = was;
                this.place(p);
            });
        }
        return false;
    }

    // A walker takes it: `peel`, stood by the wall eating it 10 s; `pocket`, in his pocket and on.
    takeFruit(p, t, how) {
        const s = this.scene, time = s.time.now;
        const img = s.loose.claim(t);
        this.standAside(p);
        p.pausedUntil = time + (how === 'peel' ? 10000 : 2000);
        sfx.at(p.x, p.y).take();
        // (Up into his hand, at his front.)
        img.setDepth(p.sprite.depth + 0.01);
        s.tweens.add({ targets: img, x: p.x + p.dir * 9, y: p.y - 27, duration: 260, ease: 'Sine.easeOut', onComplete: () => {
            if (how === 'pocket') {
                s.tweens.add({ targets: img, y: img.y + 6, alpha: 0, duration: 300, delay: 250, onComplete: () => img.destroy() });
                return;
            }
            const was = p.state;
            p.state = 'acting';
            this.eat(p, img, () => {
                p.state = was === 'acting' ? 'idle' : was;
                if (p.walk.clip !== 'run') p.sprite.anims.pause();
            });
        } });
    }

    // Whether someone has an eating clip and its fists (`bite`, FISTS).
    canEat(p) {
        return !!(FISTS[p.who] && p.meta?.anims?.bite);
    }

    // Where their hand has a tangerine in their eating clip's first frame: px ahead of their middle, px over their feet.
    handAt(p) {
        return FISTS[p.who][0];
    }

    // A tangerine taken into the hand of someone a mover owns (deck 5's strollers, pacer, browsers and cleaner, deck 4's
    // tourist, 2026-11-30: as the porter does): up into their hand as their eating clip's first frame holds it out, then
    // eaten; `done` after. The mover holds them still meanwhile (`p.eating`).
    eatFromFloor(p, t, done) {
        const s = this.scene, img = s.loose.claim(t);
        p.eating = true;
        p.sprite.anims.stop();
        p.sprite.anims.timeScale = 1;       // (a walk's pace left on the sprite would slow the bites)
        p.sprite.setFrame(p.meta.anims.bite[0]);
        sfx.at(p.x, p.y).take();
        const [fx, fy] = FISTS[p.who][0];
        p.eatImg = img;
        img.setDepth(p.sprite.depth + (FRUIT_OVER.has(p.who) ? 0.001 : -0.001)).setFlipX(p.dir < 0);
        s.tweens.add({ targets: img, x: p.x + p.dir * fx, y: p.y - (p.dy ?? 0) - fy, duration: 260, ease: 'Sine.easeOut', onComplete: () => {
            this.eat(p, img, () => {
                p.eating = false;
                p.eatImg = null;
                done?.();
            });
        } });
    }

    // Someone eats a tangerine held in their hand (the user, 2026-11-16: "to their mouths, bite,
    // remove leftover food from their mouths, chew; the food has to stay in their hands"): their
    // `bite` clip three times, the fruit at their fist in every frame (FISTS), bitten at each bite
    // and gone at the third. `done` when they have finished.
    eat(p, img, done) {
        const s = this.scene, fists = FISTS[p.who], frames = p.meta.anims.bite;
        if (!fists || !frames) {
            img.destroy();
            done?.();
            return;
        }
        const key = `people-${p.who}-bite`;
        if (!s.anims.exists(key)) s.anims.create({ key, frames: frames.map(f => ({ key: 'people', frame: f })), frameRate: p.meta.fps.bite ?? 6 });
        // (Whoever eats one is washed a little less than out of her way, the tangerine with them: src/highlight.js's
        // EATING_WASH; the user, 2026-11-30: "every NPC who eats a tangerine should get the same wash, together with the
        // tangerine they're eating".)
        p.eating = true;
        p.eatImg = img;
        let bites = 0;
        const [biteAt, downAt] = BITE_AT[p.who] ?? [2, 4], off = BITE_OFF[p.who] ?? {};
        const hold = () => {
            const i = (p.sprite.anims.currentFrame?.index ?? 1) - 1, [fx0, fy0] = fists[i] ?? fists[0];
            const [ox, oy] = off[bites] ?? [0, 0], fx = fx0 + ox, fy = fy0 - oy;
            // (Behind the figure, the fingers over it; but over a cart of theirs that is drawn over
            // them, the porter's trolley as he stands aside, or it would be hidden behind it.)
            const over = Math.max(-Infinity, ...p.attached.map(a => a.img.depth));
            img.setPosition(p.x + p.dir * fx, p.y - (p.dy ?? 0) - fy).setFlipX(p.dir < 0)
                .setDepth(over > p.sprite.depth ? over + 0.001 : p.sprite.depth + (FRUIT_OVER.has(p.who) ? 0.001 : -0.001));
            // (The bite: at the mouth; the hand comes away with a piece gone.)
            if (i === biteAt && img.getData('bitten') !== bites) {
                img.setData('bitten', bites);
                sfx.at(p.x, p.y).munch();
            }
            if (i === downAt && img.getData('bitten') === bites) {
                bites += 1;
                if (bites < BITES.length) img.setTexture(BITES[bites]);
                else img.setVisible(false);
            }
        };
        const update = () => hold();
        p.sprite.on('animationupdate', update);
        p.sprite.anims.play({ key, repeat: BITES.length - 1 });
        hold();
        p.sprite.once('animationcomplete', () => {
            p.sprite.off('animationupdate', update);
            p.eating = false;
            p.eatImg = null;
            img.destroy();
            done?.();
        });
    }

    // In a lunge she went through someone (`touch`): she is past (the user, 2026-12-09: "the NPC's should be passable on
    // dash"), each in their own manner: the waiter steadies his tray, as when bumped; the porter stops a moment, his cart
    // with him (his cart knocked rolling the way she went had him run into her at a shut door: "Let's just pass him");
    // the jogger spun round like a top. True if it was one of them.
    lunged(kind, fromX) {
        const s = this.scene;
        const p = this.list.find(q => q.touch && q.on && Math.abs(q.x - fromX) < 1);
        if (!p) return false;
        if (p.touch.fright === 'waiter' && p.walk) {
            this.steady(p);
            sfx.at(p.x, p.y).oh();
            return true;
        }
        if (p.attached.length && p.walk) {
            p.pausedUntil = Math.max(p.pausedUntil, s.time.now + 1000);
            this.idle(p);
            sfx.at(p.x, p.y).oh();
            this.world.pop(p.x, p.y - (p.dy ?? 0) - PLAYER.height - 6, 'alert', 1000);
            return true;
        }
        if (p.walk) {
            // Spun round, and on again.
            p.busy = true;
            p.state = 'acting';
            sfx.at(p.x, p.y).oh();
            let n = 0;
            s.time.addEvent({ delay: 90, repeat: 7, callback: () => {
                p.sprite.setFlipX(!p.sprite.flipX);
                if (++n === 8) {
                    p.busy = false;
                    this.place(p);
                    this.idle(p);
                }
            } });
            return true;
        }
        return false;
    }

    // A loop between two ends, with a pause at each end and at the stops on the way (the waiter at his
    // tables: turned to the table he is out of the aisle, and she can slip past).
    walk(p, dt, time) {
        const w = p.walk;
        if (p.serving) return this.serving(p, time);
        if (time < p.pausedUntil) return;
        if (p.aside) {
            p.aside = false;
            p.sprite.setDepth(p.sprite.depth + ASIDE_BACK);
        }
        if (p.cried) {
            p.cried = false;
            for (const i of p.items) i.setScale(1);
            p.sprite.anims.resume();
        }
        const before = p.x;
        if (this.door(p, time)) return;
        p.x += p.dir * w.v * M * dt;
        if (p.x >= w.b) { p.x = w.b; p.dir = -1; p.pausedUntil = time + (w.endMs ?? 600); }
        else if (p.x <= w.a) { p.x = w.a; p.dir = 1; p.pausedUntil = time + (w.endMs ?? 600); }
        // (Its own name for the clip, or "walk".)
        if (time < p.pausedUntil) this.idle(p);
        else if (!this.anim(p, w.clip ?? 'walk')) p.sprite.setFrame(p.meta.stand);
        // The waiter's tables: each the way he faces it, served, then cleared on his next round there.
        for (const t of p.tables ?? []) {
            if (t.dir === p.dir && (before - t.x) * (p.x - t.x) <= 0 && before !== p.x && before !== t.x && time >= p.pausedUntil) {
                p.x = t.x;
                this.serveAt(p, t, time);
                return;
            }
        }
        for (const stop of w.stops ?? []) {
            if ((before - stop) * (p.x - stop) <= 0 && before !== p.x && time >= p.pausedUntil) {
                p.x = stop;
                p.pausedUntil = time + (w.stopMs ?? 2200);
                p.aside = true;
                p.sprite.setDepth(p.sprite.depth - ASIDE_BACK);
                p.sprite.anims.stop();
                p.sprite.setFrame(p.meta.back ?? p.meta.front ?? p.meta.stand);
                break;
            }
        }
        this.place(p);
    }

    // From their middle to their front and their back, the way they face (their cart's ends).
    ends(p) {
        const t = p.touch;
        return t ? { front: (t.dx ?? 0) + t.w / 2, back: t.w / 2 - (t.dx ?? 0) } : { front: 10, back: 10 };
    }

    // A door across the deck on their way (the user, 2026-11-17; ShipScene `stopShort`): one with no
    // lock they open, a moment at its handle, and go through, holding it till their back is past;
    // a locked one turns them back short of it, as at an end of their walk. True while they wait.
    door(p, time) {
        const s = this.scene, w = p.walk, { front, back } = this.ends(p);
        if (p.through && (p.x - p.through.x) * p.throughDir - back > p.through.w / 2 + 8) {
            s.letGoDoor(p.through, p);
            p.through = null;
        }
        const b = s.doorAhead(p.x, p.dir, p.y, front, 10);
        if (!b || b === p.through) return false;
        if (s.mayOpen(b)) {
            p.through = b;
            p.throughDir = p.dir;
            if (!s.holdDoor(b, p)) return false;
            p.pausedUntil = time + 450;
        } else {
            p.x = s.stopShort(p.x, p.x + p.dir * 10, p.y, front);
            p.dir = -p.dir;
            p.pausedUntil = time + (w.endMs ?? 600);
        }
        this.idle(p);
        this.place(p);
        return true;
    }

    // Her jump as it is going now, against their parts, he walking on as he is: whether she will meet one within a
    // second (`hit`), and where her middle is from his in a sixtieth of a second (`x`).
    ahead(p, her) {
        const t = p.touch, walking = p.walk && this.scene.time.now >= (p.pausedUntil ?? 0);
        const vx = her.body.velocity.x - (walking ? p.dir * p.walk.v * 48 : 0);
        const g = this.scene.physics.world.gravity.y + her.body.gravity.y;
        let x = her.x - p.x, up = p.y - her.y, vy = -her.body.velocity.y;
        const next = x + vx / 60;
        for (let i = 0; i < 60; i++) {
            x += vx / 60;
            vy -= g / 60;
            up += vy / 60;
            if (up <= 6) return { hit: false, x: next };
            for (const [a, b, h] of t.parts) {
                if (x >= Math.min(p.dir * a, p.dir * b) && x <= Math.max(p.dir * a, p.dir * b) && up < h) return { hit: true, x: next };
            }
        }
        return { hit: false, x: next };
    }

    // Her body against theirs (and their cart's): `touch.w` wide round them (shifted ahead by
    // `touch.dx` the way they face), `touch.h` tall; over it she is clear.
    touching(p, her) {
        const t = p.touch;
        // (Her feet off the floor and the figure's parts known: only her middle among them counts, each part to its own
        // height, so that a hop over them is fair by what is drawn: the porter and his heap of bags.)
        p.partHit = null;
        if (t.parts && her.y < p.y - 6) {
            return t.parts.some((part) => {
                const [a, b, h, top] = part;
                const x0 = p.x + p.dir * a, x1 = p.x + p.dir * b, lo = Math.min(x0, x1), hi = Math.max(x0, x1);
                if (her.x < lo || her.x > hi) return false;
                if (her.y > p.y - h) { p.partHit = part; return true; }
                // (A part with a top, the porter's bags: over it in a jump that is going to be caught, by it or by a
                // part past it (`ahead`), she is caught here, as she comes down to its top or is about to leave it,
                // not sunk into anything: the same jumps caught as before, the user's fair hop, each a little sooner.)
                if (!top || her.y <= p.y - top - 14) return false;
                const go = this.ahead(p, her);
                if (!go.hit || (her.body.velocity.y < 0 && go.x >= lo - p.x && go.x <= hi - p.x)) return false;
                p.partHit = part;
                return true;
            });
        }
        const cx = p.x + p.dir * (t.dx ?? 0);
        if (Math.abs(her.x - cx) > t.w / 2 + PLAYER.bodyWidth / 2) return false;
        return her.y > p.y - t.h && her.y - PLAYER.bodyHeight < p.y;
    }
}
