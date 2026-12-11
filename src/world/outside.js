// Region 7, "Outside" (GAME_DESIGN.md §6.1.3, docs/population.md decks 8-10's balconies, the boat
// walkway and §6.9): the balconies' own things (gusts along the ship's side, gulls perched on the
// rails that swoop on anyone who lingers, laundry lines across a folded partition, balconies with
// someone on them), the boat drill on the walkway, the steward on his rounds in deck 8's hallway;
// and the region's part of the story, mixed into the Story: the ajar balcony doors, the guest
// locked out on his balcony, the security officer at the tender. Places come from maps/world.json
// (`balcony`, `drill`).

import { PLAYER, CRY, GAGS, DRILL } from '../config.js';
import { wire } from '../wire.js';
import { sfx } from '../sfx.js';
import { t } from '../lang.js';
import { FOOD } from './hazards.js';

const M = 48;
// Where a gull sits on her head: its feet this far over her floor (her head's top at 59).
const HEAD = 57;
const OUT = 'promenade';            // the outside route's name (src/world/world.js)
// The rescue boat's two posts in its picture (`assets/ship/rescue-boat.png`): their middles' columns and
// their tops' row, where the falls are made fast.
const POSTS = { x: [50, 201], top: 12 };
// Down on the walkway the drill's boat is a floor she can jump into and run along (the user, 2026-11-21: "we're able
// to jump on top of it and run. It won't go up until we're off it"): its bottom inside the inflatable collar, px down
// from the picture's top, and how far in from its two ends it reaches.
const BOAT_FLOOR = { y: 41, x0: 12, x1: 240 };
// The warning light: px from the winch's crewman's middle, its lens's middle under its top, how long it is on and off.
const LAMP = { dx: 4, lens: 18, blinkMs: 200 };
const UNIT = 125;                   // a balcony, px
const TOWELS = [0xf68181, 0x8fd3ff, 0xfbb954, 0xb9e04c, 0xffffff];
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 320;
const deckOf = (def, y) => 8 + Math.round((def.bottom - y) / 144);

// A windsock on its pole (the hull's top review, finding 9; the user, 2026-11-27: generated, try B): its pole `h` px up
// from `foot` at `x`, the sock's swivel eye on the pole's top in every state, turned round it (`tools/build_windsock.py`):
// limp in a lull, half filled in a gust's tell, full in its blow. A Gusts' flapper (`sock: true`); `i` sets its phase.
export function windsock(world, x, foot, h, depth, i) {
    const s = world.scene;
    const pole = s.add.rectangle(x, foot, 2, h, 0xe8eaec).setOrigin(0.5, 1).setDepth(depth);
    const sock = s.cache.json.get('windsock'), p = sock.limp;
    const img = s.add.image(x, foot - h, 'windsock-limp').setOrigin(p.eye[0] / p.w, p.eye[1] / p.h).setDepth(depth + 0.005);
    world.add([pole, img]);
    return { img, sock, i, pole };
}

// Gusts along the ship's side (population: `gust_balc`): every few seconds the towels on the rails
// and the laundry flap (the tell), then the wind blows aft for a moment: in the air on the balconies
// she is carried aft with it. A vault aft goes further; a vault forward, or a climb, falls short.
export class Gusts {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // maps/world.json `balcony`; or a stretch of its own: { gust, towels, x0, x1, top, bottom, route }
        this.route = def.route ?? OUT;
        this.flappers = [];         // what the wind moves: { img, k: how freely, i }
        def.towels.forEach((t, i) => {
            // (`t.colour`, `def.towelDepth`: a stretch's own, the sun deck's muted towels just over their loungers, under the
            // deck's door, the user, 2026-11-26: "The towel is visible through the door. Make the towels less colorful".)
            const img = s.add.image(t.x, t.y, 'rail-towel').setOrigin(0.5, 0).setTint(t.colour ?? TOWELS[t.tint % TOWELS.length])
                .setDepth(def.towelDepth ?? (this.route === OUT ? D.player + 0.31 : D.props + 0.04));
            world.add([img]);
            // (Its deck by its rail's height over the floor, the data's own: a `+ 50` here, the old rail's, gave the deck
            // below once the rail was lowered. `balcony`: drawn over her, so not across a room she is in on that deck:
            // the user, 2026-11-25, "The towels are shown through the player and through the cabin's wall".)
            if (this.route === OUT) s.shellSlopes.push({ deck: deckOf(def, t.y + world.data.outside.rail), gfx: img, balcony: true });
            this.flappers.push({ img, k: 1, i });
        });
        this.streaks = s.add.graphics().setDepth(D.player + 0.45);
        world.add([this.streaks]);
        this.told = false;
    }

    phase(time) {
        const g = this.def.gust, t = (time / 1000) % g.every;
        return t < g.every - g.blow - g.tell ? 'calm' : t < g.every - g.blow ? 'tell' : 'blow';
    }

    // On the balconies (or in the air over one).
    out() {
        const s = this.scene, p = s.player, d = this.def;
        return s.route === this.route && p.y <= d.bottom + 2 && p.y > d.top - 80 && p.x > d.x0 - 40 && p.x < d.x1 + 40;
    }

    update(dt, time) {
        const s = this.scene, phase = this.phase(time), view = s.cameras.main.worldView;
        const force = phase === 'blow' ? 1 : phase === 'tell' ? 0.5 : 0;
        for (const f of this.flappers) {
            if (f.img.x < view.x - 60 || f.img.x > view.right + 60) continue;
            if (f.sock) {
                // (A windsock: its state by the wind, its eye on the pole's top; a slow sway limp, a quicker one half
                // filled, a flutter full.)
                const k = phase === 'blow' ? 'full' : phase === 'tell' ? 'half' : 'limp', p = f.sock[k];
                if (f.img.texture.key !== `windsock-${k}`) f.img.setTexture(`windsock-${k}`).setOrigin(p.eye[0] / p.w, p.eye[1] / p.h);
                const [ms, deg] = k === 'full' ? [55, 3] : k === 'half' ? [260, 5] : [900, 4];
                f.img.setAngle(Math.sin(time / ms + f.i * 1.7) * deg);
                continue;
            }
            // (Hung by its top: blown aft, its foot swings aft and it flutters.)
            const flutter = Math.sin(time / (force ? 55 : 700) + f.i * 1.7);
            f.img.setAngle(force ? -f.k * force * (16 + flutter * 9) : flutter * 1.5 * f.k);
        }
        const g = this.streaks.clear();
        const out = this.out();
        if (phase === 'calm') this.told = false;
        else if (out && !this.told) {
            this.told = true;
            // (The wind, to the end of its blow; and whatever flaps nearest her.)
            const gust = this.def.gust, p = s.player;
            sfx.gust(Math.max(0.3, gust.every - (time / 1000) % gust.every));
            const far = f => Math.abs(f.img.x - p.x) + Math.abs(f.img.y - p.y) * 2;
            const flap = this.flappers.reduce((a, f) => (!a || far(f) < far(a) ? f : a), null);
            if (flap) sfx.at(flap.img.x, flap.img.y).cloth();
        }
        if (phase !== 'blow' || !out) return;
        // The wind itself: streaks of spray going aft across the view.
        for (let i = 0; i < 9; i++) {
            const x = view.x - 40 + ((time * 0.75 + i * 149) % (view.width + 80));
            const y = view.y + 24 + ((i * 67) % (view.height - 48));
            const len = 14 + (i * 7) % 16;
            g.fillStyle(0xffffff, 0.75).fillRect(x, y, len, 1);
            g.fillStyle(0xffffff, 0.4).fillRect(x - 6, y, 6, 1).fillRect(x + len + 3, y + 1, 4, 1);
        }
    }

    // Called by the scene each frame of play, after her own speed is set.
    push(dt, onFloor) {
        const s = this.scene, p = s.player;
        if (onFloor || s.mode !== 'play' || this.phase(s.time.now) !== 'blow' || !this.out()) return;
        const dx = this.def.gust.drift * dt;
        p.x += dx;
        p.body.x += dx;
    }
}

// A gull perched on a balcony's rail (population: `gull_8`...): she lingers near it for two
// seconds and it goes up, hangs over her a second, and comes down on that spot: "Swooped" (or, if
// she carries food, the food is gone). Keeping on the move is the way. (No shadow on the floor since
// 2026-11-19, the user.) With a tangerine on her it takes one and flies off with it, out of sight,
// and is back once she is past (`flee`).
// An eager gull's (the walkway's) look before its dive, ms: up off the rail and over where she will be.
const EAGER = { markMs: 380, reach: 1.6 * M };   // (`reach`: the furthest from its rail it dives, px)
export class PerchGull {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y: the rail's top, floor[, route: where it is, if not on a balcony] }
        this.route = def.route ?? OUT;
        this.sprite = s.add.image(def.x, def.y, 'things', 'gull-perched').setOrigin(0.5, 1).setDepth(D.player + 0.34);
        // (A tangerine it takes stays in its beak until it is out of sight: `world.snatch`.)
        this.sprite.snatchMs = 8000;
        world.add([this.sprite]);
        if (this.route === OUT) s.shellSlopes.push({ deck: deckOf(world.data.balcony, def.floor), gfx: this.sprite, balcony: true });
        this.state = 'perched';
        this.linger = 0;
        this.at = 0;
        this.x = def.x;
        this.y = def.y;
    }

    // Her cry: off the rail for six seconds, without a swoop.
    heard() {
        const d = this.def, s = this.scene;
        if (!this.world.hears(d.x, d.floor, this.route) || this.state === 'dive') return;
        if (this.state === 'perched' || this.state === 'mark') sfx.at(d.x, d.y).flap();
        this.state = 'back';
        this.awayUntil = s.time.now + 6000;
    }

    // A tangerine on its balcony: it goes for it, and off with it; that balcony is safe until she
    // is past (docs/plan-three-uses.md §2).
    offered(t) {
        const d = this.def, s = this.scene;
        if ((this.state !== 'perched' && this.state !== 'mark') || t.route !== this.route
            || Math.abs(t.img.y + 3 - d.floor) > 14 || Math.abs(t.img.x - d.x) > 2.6 * M) return false;
        this.state = 'taking';
        this.world.gullTakes(this.sprite, t, () => { this.state = 'gone'; });
        return true;
    }

    // 20, the ship scene's `thingGag`: it has landed on her head (the world's gull hands over to their
    // clip, `gags` sheet, tools/build_gags.py): standing, she flails at it and breaks into a run;
    // running, she runs on; off she runs flailing with it sitting there, at her run's speed, out of
    // the screen, or to the next partition or wall. Back from it, it flies back to its rail.
    ride() {
        const s = this.scene, d = this.def, p = s.player, w = this.world;
        const dir = p.flipX ? -1 : 1, running = p.anims.currentAnim?.key === 'her-run';
        return {
            play: (done) => {
                this.state = 'onhead';
                this.sprite.setVisible(false);
                const m = s.cache.json.get('gags-meta');
                const pic = s.add.sprite(p.x, d.floor, 'gags', m.anims['gull-flail'][0]).setOrigin((dir > 0 ? m.gull.x : m.cell - m.gull.x) / m.cell, m.floor / m.cell)
                    .setFlipX(dir < 0).setDepth(p.depth);
                w.add([pic]);
                this.pic = pic;
                if (running) pic.play('gags-gull-run');
                else {
                    pic.play('gags-gull-flail');
                    pic.once('animationcomplete-gags-gull-flail', () => pic.play('gags-gull-run'));
                }
                // (The next partition ahead on her floor, or a wall: she runs no further.)
                const end = s.partitionShort(p.x, s.stopShort(p.x, p.x + dir * 4800, d.floor, 8), d.floor, 8);
                let flapAt = 0, over = false;
                s.script = (dt, time) => {
                    if (over) return;
                    const go = pic.anims.currentAnim?.key === 'gags-gull-run' || pic.anims.currentFrame.index - 1 >= 5;
                    if (go) pic.x += dir * PLAYER.runSpeed * dt;
                    if (time > flapAt) { flapAt = time + 380; sfx.at(pic.x, d.floor - 60).flap(); }
                    p.x = pic.x;
                    const view = s.cameras.main.worldView;
                    if ((pic.x - end) * dir >= 0 || pic.x < view.x - 60 || pic.x > view.right + 60) {
                        over = true;
                        pic.x = (pic.x - end) * dir >= 0 ? end : pic.x;
                        pic.anims.pause();
                        done();
                    }
                };
            },
            show: () => {
                const x = this.pic?.x ?? p.x;
                this.pic?.destroy();
                this.pic = null;
                this.sprite.setVisible(true);
                this.x = x;
                this.y = d.floor - HEAD;
                this.state = 'back';
                this.at = s.time.now + 2600;
            },
        };
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (this.state === 'taking' || this.state === 'onhead') return;
        if (this.state === 'gone') {
            // (Back once she is well past it, or gone from here.)
            if (s.route !== this.route || Math.abs(p.x - d.x) > 4 * M || Math.abs(p.y - d.floor) > 100) {
                this.state = 'back';
                this.x = d.x + 80;
                this.y = d.y - 120;
                this.sprite.setVisible(true);
            }
            return;
        }
        if (!nearby(s, d)) return;
        const frames = s.textures.get('things');
        const flap = Math.floor(time / 130) % 2 && frames.has('gull-down') ? 'gull-down' : 'gull-up';
        const near = s.route === this.route && s.mode === 'play' && Math.abs(p.y - d.floor) < 70 && Math.abs(p.x - d.x) < 2.6 * M;
        const away = time < (this.awayUntil ?? 0);
        if (this.state === 'perched' && away) this.state = 'back';
        if (this.state === 'perched') {
            this.linger = near ? this.linger + dt : Math.max(0, this.linger - dt * 2);
            // (Its hop on the rail before it goes, the balconies' gulls only: an eager one goes at once.)
            this.sprite.setFrame('gull-perched').setPosition(d.x, d.y - (!d.eager && this.linger > 1.2 ? Math.floor(time / 110) % 2 : 0));
            if (near) this.sprite.setFlipX(p.x < d.x);
            // (An `eager` one, the boat walkway's: the moment she is within reach, straight up, no hop on the rail first, at where
            // her speed puts her by the dive: a runner past it gets it, one who stops short as it squawks does not. The user,
            // 2026-11-26: lingering only, "I can run past them without even realizing they would move"; then "remove the
            // starting sequence, when the gull is preparing. Make it just fly up straight away".)
            const vx = p.body?.velocity.x ?? 0;
            if (d.eager && near && time > this.at) {
                this.state = 'mark';
                this.at = time + EAGER.markMs;
                // (Never further from its rail than `reach`: aimed at a runner's way it chased her across the screen, the user,
                // 2026-11-26: "There has to be some max range for them". Out of that stretch she is safe.)
                this.targetX = Phaser.Math.Clamp(p.x + vx * (EAGER.markMs + 230) / 1000, d.x - EAGER.reach, d.x + EAGER.reach);
                sfx.at(d.x, d.y).gull();
            } else if (this.linger > 2 && time > this.at) {
                this.state = 'mark';
                this.at = time + 1000;
                this.targetX = p.x;
                sfx.at(d.x, d.y).gull();
            }
        } else if (this.state === 'mark') {
            // It hangs over the spot.
            this.x += (this.targetX - this.x) * Math.min(1, dt * 5);
            this.y += (d.floor - 108 - this.y) * Math.min(1, dt * 5);
            this.sprite.setFrame(flap).setPosition(this.x, this.y).setFlipX(this.targetX < this.x);
            if (time > this.at) {
                this.state = 'dive';
                this.at = time + 230;
                this.from = { x: this.x, y: this.y };
                // (At food in her hands, down to it; else at her head, to land on it: 20.)
                this.diveY = FOOD.includes(this.world.carry?.kind) ? d.floor - 30 : d.floor - HEAD;
                sfx.at(this.x, this.y).gullDive();
            }
        } else if (this.state === 'dive') {
            const k = 1 - Math.max(0, this.at - time) / 230;
            // (Onto her head if she is still under it: it follows her the last few px.)
            if (Math.abs(p.x - this.targetX) < 17 && s.mode === 'play') this.targetX += (p.x + (p.flipX ? -1 : 1) - this.targetX) * Math.min(1, dt * 12);
            this.x = this.from.x + (this.targetX - this.from.x) * k;
            this.y = this.from.y + ((this.diveY ?? d.floor - 30) - this.from.y) * k * k;
            this.sprite.setFrame('gull-down').setPosition(this.x, this.y);
            if (time > this.at) {
                // (Under the open parasol she is out of its reach.)
                const hit = s.route === this.route && s.mode === 'play' && !s.gliding && Math.abs(p.x - this.targetX) < 17
                    && p.y > d.floor - 30 && p.y < d.floor + 8;
                if (hit) {
                    const carry = this.world.carry;
                    if (carry && FOOD.includes(carry.kind)) {
                        this.world.carryBox.give();
                        this.world.say(t('say.hey'), 900);
                        sfx.at(this.x, this.y).flap();
                    } else {
                        const n = s.save.tangerines;
                        s.scareContact(this.targetX + (p.flipX ? -8 : 8), 'railgull', { snatch: this.sprite, ride: this.ride() });
                        // (It took a tangerine: off with it, on past her and up, out of sight.)
                        if (s.mode === 'play' && s.isSafe() && (s.save.tangerines < n || s.infiniteTangerines())) {
                            this.state = 'flee';
                            this.fleeDir = this.x >= p.x ? 1 : -1;
                            sfx.at(this.x, this.y).flap();
                        }
                    }
                }
                if (this.state !== 'onhead' && this.state !== 'flee') {
                    this.state = 'back';
                    this.at = time + 2600;
                }
            }
        } else if (this.state === 'flee') {
            // Off with the tangerine in its beak, wings beating fast; out of sight it is gone until she is past.
            this.x += this.fleeDir * 170 * dt;
            this.y -= 110 * dt;
            this.sprite.setFrame(Math.floor(time / 65) % 2 && frames.has('gull-down') ? 'gull-down' : 'gull-up')
                .setPosition(this.x, this.y).setFlipX(this.fleeDir < 0);
            const view = s.cameras.main.worldView;
            if (this.x < view.x - 40 || this.x > view.right + 40 || this.y < view.y - 40) {
                this.sprite.setVisible(false);
                this.state = 'gone';
            }
        } else {
            // Up, round, and back to its rail (off it a while after her cry, wheeling over it).
            const tx = away ? d.x + Math.cos(time / 500) * 50 : d.x, ty = away ? d.y - 80 + Math.sin(time / 350) * 8 : d.y;
            this.x += (tx - this.x) * Math.min(1, dt * 2.2);
            this.y += (ty - this.y) * Math.min(1, dt * 2.2) - (!away && Math.abs(this.x - d.x) > 20 ? 50 * dt : 0);
            const home = !away && Math.abs(this.x - d.x) < 2 && Math.abs(this.y - d.y) < 2;
            this.sprite.setFrame(flap).setPosition(this.x, this.y).setFlipX(d.x < this.x);
            if (home) {
                this.state = 'perched';
                this.linger = 0;
                this.x = d.x;
                this.y = d.y;
            }
        }
    }
}

// A laundry line (population: `haz_line`): two balconies made one, the partition between them
// folded back against the wall, and a line of washing on two poles standing across the gap.
// Not solid (the user, 2026-12-10: "It cannot let me pass, and I can walk on top of it. It doesn't make sense. Let's give it
// the same mechanics the dry rack has"): as deck 4's garment rail, she wades through the washing at half her speed
// (`wading`), drawn in front of her and behind the balcony's glass front, the clothes swaying a px as she goes and a moment
// after; a tangerine goes through it.
const WASH_COLS = [3, 89], WASH_ROW = 3;        // the clothes in its picture: between the poles, under the line and its pegs
export class Laundry {
    constructor(world, def, gusts) {
        const s = world.scene, D = s.DEPTH, x = def.x, y = def.y;
        const deck = deckOf(world.data.balcony, y);
        this.def = def;
        // (No partition where it stands: the ship's side leaves it out and the recess runs on across the gap,
        // `buildOutside` in src/world/world.js. The panel drawn folded against the wall here read as a pipe and its
        // flat wall as a band: the user, 2026-12-10.)
        // The washing: a line between two poles that stand on the floor (generated, tools/build_balconies.py), cut by rule
        // into its frame (the line, its pegs, the poles) and its clothes, which sway; both over her, under the fronts.
        // (Each line its own laundry, `look`: the user, 2026-12-10.)
        const key = def.look > 1 ? `balcony-washing-${def.look}` : 'balcony-washing';
        const at = (k) => s.add.image(x, y, key).setOrigin(0.5, 1).setDepth(D.player + k);
        const frame = at(0.041), W = frame.width, H = frame.height;
        const [c0, c1] = WASH_COLS;
        frame.setCrop(0, 0, W, WASH_ROW);
        const poles = [at(0.041).setCrop(0, WASH_ROW, c0, H - WASH_ROW), at(0.041).setCrop(c1 - 1, WASH_ROW, W - c1 + 1, H - WASH_ROW)];
        this.clothes = at(0.04).setCrop(c0, WASH_ROW, c1 - 1 - c0, H - WASH_ROW);
        const items = [frame, ...poles, this.clothes];
        world.add(items);
        items.forEach(i => s.shellSlopes.push({ deck, gfx: i }));
        this.items = items;
        this.deck = deck;
        this.scene = s;
        this.half = W / 2 - 4;      // she is in the washing while her middle is between its poles
        this.inside = false;
        this.amp = 0;
    }

    update(dt, time) {
        // Not shown while she is inside on the deck over it (the user, 2026-11-24: from deck 11's pool the washing of the
        // balcony under it hung across the tank's floor). (By her height: the open decks have no deck "in view". Held by
        // `viewOverride` while she goes down the pool's hatch.)
        const s = this.scene, d = this.def, p = s.player, top = d.y - 144, y = p.y;
        const over = s.route === 'inside' && (s.viewOverride === this.deck + 1 || (y > top - 140 && y <= top + 40));
        if (over !== this.over) {
            this.over = over;
            this.items.forEach(i => i.setVisible(!over));
        }
        const inside = s.route === OUT && s.mode === 'play' && Math.abs(p.y - d.y) < 4 && Math.abs(p.x - d.x) < this.half;
        if (inside !== this.inside) {
            this.inside = inside;
            s.wading = inside;
            if (inside) sfx.at(d.x, d.y).cloth();
        }
        // (The sway: a px either way while she pushes through, dying away after; the rack's.)
        if (inside && Math.abs(p.body.velocity.x) > 10) this.amp = 1;
        else this.amp = Math.max(0, this.amp - (dt ?? 0) * 0.9);
        this.clothes.x = d.x + (this.amp > 0.15 ? Math.round(Math.sin((time ?? 0) / 110) * this.amp * 1.4) : 0);
    }
}

// A balcony with someone on it, a "Do Not Disturb" sign on each of its partitions (population:
// `haz_sunbather`): she lands on it: "Startled". The way past it is by another deck.
export class Occupied {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x0, x1, y, frame }
        const img = world.image((def.x0 + def.x1) / 2 + 3, def.y, def.frame).setOrigin(0.5, 1).setDepth(D.exterior + 0.12);
        const items = [img];
        for (const x of [def.x0 + 3, def.x1 + 3]) {
            // (The doors' own sign, `assets/source/ship/dnd-hanger/`.)
            items.push(s.add.image(x, def.y - 76, 'dnd-hanger').setOrigin(0.5, 0).setDepth(D.player + 0.32));
        }
        this.bang = s.add.text(img.x, def.y - 62, '!', {
            fontFamily: 'Verdana, sans-serif', fontSize: '12px', fontStyle: 'bold', color: '#e83b3b', stroke: '#ffffff', strokeThickness: 3, resolution: 4,
        }).setOrigin(0.5, 1).setDepth(D.fx).setVisible(false);
        world.add([...items, this.bang]);
        const deck = deckOf(world.data.balcony, def.y);
        items.forEach(i => s.shellSlopes.push({ deck, gfx: i, balcony: i !== img }));     // (its partitions' signs hang over her)
        this.d = { x: img.x, y: def.y };
        this.hit = false;
    }

    // Seen from the rail (src/world/balcony.js): their start, without her setting foot on it.
    seen() {
        if (this.hit) return;
        this.hit = true;
        this.bang.setVisible(true);
        this.scene.time.delayedCall(1300, () => this.bang.setVisible(false));
        sfx.at(this.d.x, this.d.y).hey();
    }

    update() {
        const s = this.scene, p = s.player, d = this.def;
        if (!nearby(s, this.d)) return;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        const on = s.route === OUT && s.mode === 'play' && onFloor && Math.abs(p.y - d.y) < 2 && p.x > d.x0 + 6 && p.x < d.x1;
        if (!on) {
            if (s.mode === 'play') this.hit = false;
            return;
        }
        if (this.hit) return;
        this.hit = true;
        this.bang.setVisible(true);
        s.time.delayedCall(1300, () => this.bang.setVisible(false));
        sfx.at(this.d.x, this.d.y).hey();
        s.scareContact(this.d.x, 'balcony');
    }
}

// The boat drill on the walkway (population: `haz_drill`): a rescue boat on its falls in the gap
// between the boats. Hoisted right up she walks under it; every few seconds, after a jolt and the
// winch's lamp (the tell), the crew lower it onto the walkway and hoist it again; running at it, she
// sets it off (`DRILL`). Under it as it comes down: "Bumped", stiff onto her back (15: 14a's gag),
// and it comes down over her as she lies, as low as on the bare walkway (`DRILL.pinPx`), and stays down
// until she is back at her checkpoint. Down, it is in her way. Its falls run from the davit's arms to
// the tops of the boat's two posts (`POSTS`).
export class DrillBoat {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: its forward end, y: the walkway, top: deck 8's floor, period, down, tell }
        const tex = s.textures.get('rescue-boat').getSourceImage();
        this.w = tex.width;
        this.h = tex.height;
        this.cx = def.x + this.w / 2;
        this.up = def.top + 6;
        this.low = def.y - 8 - this.h;
        this.d = { x: this.cx, y: def.y };
        // The davit's two arms under the overhang, a lamp on the forward one.
        const arms = s.add.graphics().setDepth(D.exterior + 0.08);
        this.hooks = POSTS.x.map(x => def.x + x);
        for (const hx of this.hooks) {
            arms.fillStyle(0xf7f8f8, 1).fillRect(hx - 14, def.top + 16, 28, 6);
            arms.fillStyle(0xd3e1da, 1).fillRect(hx - 14, def.top + 21, 28, 1);
        }
        // Its warning light, generated (the user, 2026-11-21: "a proper red warning light"; tools/build_things.py), hung
        // from the ceiling over the winch's crewman (by the davit's arm the hoisted boat's bow covered it): it blinks
        // through the tell and the lowering, a soft red glow round it while it is lit.
        this.lamp = world.image(def.winch + LAMP.dx, def.top + 16, 'thing:warning-light-off').setOrigin(0.5, 0).setDepth(D.exterior + 0.136);
        // (Its glow: three faint red rings, wider each fainter; one additive disc read as a flat pink one on the white wall.)
        this.glow = s.add.graphics().setDepth(D.exterior + 0.135).setVisible(false);
        for (const [r, a] of [[17, 0.07], [13, 0.09], [9, 0.12]]) this.glow.fillStyle(0xe83b3b, a).fillCircle(def.winch + LAMP.dx, def.top + 16 + LAMP.lens, r);
        this.falls = s.add.graphics().setDepth(D.player + 0.055);
        this.boat = s.add.image(def.x, this.up, 'rescue-boat').setOrigin(0).setDepth(D.player + 0.06);
        this.shade = s.add.ellipse(this.cx, def.y - 1, this.w - 30, 5, 0x2e222f, 0.3).setDepth(D.exterior + 0.14);
        // The winch and its crewman, one picture (tools/build_drill.py): he turns its wheel while the boat moves, one way
        // lowering it and the other hoisting it (the user, 2026-11-21), and holds it still otherwise. As the people out
        // here, behind her and behind the walkway's railing.
        const dm = s.cache.json.get('drill-meta');
        this.winch = dm && s.add.sprite(def.winch, def.y + 1, 'drill', dm.winch[0]).setOrigin(dm.winchX / dm.cell, (dm.winchFloor + 1) / dm.cell)
            .setDepth(D.exterior + 0.135);
        this.winchFrames = dm?.winch ?? [];
        // Its wire rope from the drum up to the ceiling (the user, 2026-11-21), through a plate there like the davits'.
        let rope = null;
        if (dm) {
            rope = s.add.graphics().setDepth(D.exterior + 0.134);
            const rx = def.winch + dm.ropeX - dm.winchX;
            rope.fillStyle(0xf7f8f8, 1).fillRect(rx - 6, def.top + 16, 13, 4);
            rope.fillStyle(0xd3e1da, 1).fillRect(rx - 6, def.top + 19, 13, 1);
            wire(rope, rx, def.top + 20, def.y + 1 - dm.cell + dm.ropeY + 1);
        }
        const items = [arms, this.lamp, this.glow, this.falls, this.boat, this.shade, this.winch, rope].filter(Boolean);
        world.add(items);
        items.forEach(i => s.shellSlopes.push({ deck: [6, 7], gfx: i }));
        this.k = 0;
        this.t0 = 0;                // when this round's tell started (the scene's ms)
        // Its floor, there only while it is down (`aboard`: she stands on it).
        this.floor = s.add.zone(def.x + BOAT_FLOOR.x0, this.low + BOAT_FLOOR.y, BOAT_FLOOR.x1 - BOAT_FLOOR.x0, 6).setOrigin(0, 0);
        s.physics.add.existing(this.floor, true);
        this.down = false;
    }

    // Whether she stands in it now.
    aboard() {
        const p = this.scene.player, b = p?.body;
        return !!b && this.down && this.scene.route === OUT && (b.blocked.down || b.touching.down)
            && Math.abs(b.bottom - this.floor.body.top) <= 1 && b.right > this.floor.body.left && b.left < this.floor.body.right;
    }

    // Her cry: the winchman looks round, and the boat holds one beat longer before it comes down.
    heard() {
        const time = this.scene.time.now;
        if (!this.world.hears(this.cx, this.def.y, OUT)) return;
        if (this.at(time).tell) this.t0 += 1000;
    }

    // Seconds from the tell's end until the keel, coming down, is at her head as she stands.
    hitS() {
        const want = (this.def.y - PLAYER.bodyHeight) - (this.up + this.h - 4), span = this.low - this.up;
        for (let k = 0; k <= 1; k += 0.01) if (span * k * k * (3 - 2 * k) >= want) return k * DRILL.lowerS;
        return DRILL.lowerS;
    }

    // How far down it is at `time`, 0 hoisted to 1 on the walkway; whether the tell is on; `idle` once
    // it is hoisted again, `t` s into the round.
    at(time) {
        const d = this.def, t = (time - this.t0) / 1000, lower = DRILL.lowerS, hoist = DRILL.hoistS;
        if (t < d.tell) return { k: 0, tell: true, t };
        const u = t - d.tell;
        if (u < lower) return { k: u / lower, coming: true };
        if (u < lower + d.down) return { k: 1 };
        if (u < lower + d.down + hoist) return { k: 1 - (u - lower - d.down) / hoist };
        return { k: 0, idle: true, t };
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        // (The clock's rounds, `period` s apart, when nothing sets it off sooner.)
        if (time - this.t0 >= d.period * 1000) this.t0 += Math.floor((time - this.t0) / (d.period * 1000)) * d.period * 1000;
        // (Its floor to land on, once she is in reach of it.)
        if (!this.floorCollider && p) {
            this.floorCollider = s.physics.add.collider(p, this.floor, null, () => this.down && s.route === OUT
                && p.body.velocity.y >= 0 && p.body.bottom <= this.floor.body.top + 10);
        }
        // (Down with her in it: it stays down until she is off it.)
        if (this.aboard() && this.at(time).k === 1 && time - this.t0 > (d.tell + DRILL.lowerS + d.down - 0.1) * 1000) this.t0 += dt * 1000;
        // (Down on her: it stays down until she is back at her checkpoint.)
        if (this.pinned) {
            if (s.mode === 'play') this.pinned = false;
            else if (this.at(time).k === 1 && time - this.t0 > (d.tell + DRILL.lowerS + d.down - 0.1) * 1000) this.t0 += dt * 1000;
        }
        if (!nearby(s, this.d)) return;
        let a = this.at(time);
        // She runs at it, hoisted and quiet: the tell starts now if the keel, once coming, would be at her
        // head as she is `inPx` under its end; not once she is nearer than `nearK` of that (it would come
        // down behind her), nor in the lull after it was hoisted.
        if (a.idle && a.t >= d.tell + DRILL.lowerS + d.down + DRILL.hoistS + DRILL.lullMs / 1000
            && s.mode === 'play' && s.route === OUT && Math.abs(p.y - d.y) < 30) {
            const v = p.body?.velocity.x ?? 0, gap = Math.abs(p.x - this.cx) - (this.w / 2 - DRILL.inPx);
            const reach = Math.abs(v) * (d.tell + this.hitS());
            if (Math.abs(v) > 20 && Math.sign(v) === Math.sign(this.cx - p.x) && gap <= reach && gap >= reach * DRILL.nearK) {
                this.t0 = time;
                a = this.at(time);
            }
        }
        const ease = a.k * a.k * (3 - 2 * a.k);
        let y = Math.round(this.up + (this.low - this.up) * ease) + (a.tell ? (Math.floor(time / 70) % 2) : 0);
        if (this.pinned) y = Math.min(y, this.low - DRILL.pinPx);
        this.boat.y = y;
        this.down = a.k === 1 && !this.pinned;
        const lit = (a.tell || a.coming) && Math.floor(time / LAMP.blinkMs) % 2 === 0;
        this.lamp.setFrame(lit ? 'warning-light' : 'warning-light-off');
        this.glow.setVisible(lit);
        this.shade.setScale(0.5 + 0.5 * ease, 1).setAlpha(0.15 + 0.3 * ease);
        const g = this.falls.clear();
        for (const hx of this.hooks) wire(g, hx, d.top + 22, y + POSTS.top);
        if (a.tell && !this.rang) {
            this.rang = true;
            if (s.route === OUT) sfx.at(this.cx, d.y).whistle();
        } else if (!a.tell) this.rang = false;
        // (The winch: its pawl while the boat is under way, its falls taking the weight to hoist it.)
        const hoisting = !a.coming && a.k > 0 && a.k < 1;
        if (s.route === OUT && a.k > 0 && a.k < 1 && y < this.low - (this.pinned ? DRILL.pinPx : 0) && time > (this.winchAt ?? 0)) {
            this.winchAt = time + 220;
            sfx.at(this.cx, y).ratchet();
        }
        if (s.route === OUT && hoisting && !this.hoisting) sfx.at(this.cx, y).creak();
        this.hoisting = hoisting;
        // (His wheel: a frame each 110 ms of the boat's moving, forward lowering it, backward hoisting it.)
        if (this.winch) {
            const moving = a.k > 0 && a.k < 1 && !(this.pinned && y >= this.low - DRILL.pinPx);
            if (moving) this.turn = (this.turn ?? 0) + (a.coming ? 1 : -1) * dt / 0.11;
            const n = this.winchFrames.length, i = ((Math.floor(this.turn ?? 0) % n) + n) % n;
            this.winch.setFrame(this.winchFrames[i]);
        }
        const half = this.w / 2 - 14 + PLAYER.bodyWidth / 2;
        // On its way up or down, its ends are a wall to her in a jump (the user, 2026-11-21: jumping into either end
        // half way, "a slight glitch"): from outside she cannot pass into it in the air, whatever her height on the walkway.
        const out = Math.abs(p.x - this.cx) >= half ? Math.sign(p.x - this.cx) : 0;
        const air = !(p.body.blocked.down || p.body.touching.down);
        if (a.k > 0 && a.k < 1 && s.route === OUT && s.mode === 'play' && air && !out && this.outSide
            && p.y <= d.y + 2 && p.y > d.y - 150) {
            const to = this.cx + this.outSide * half;
            p.body.x += to - p.x;
            p.x = to;
            if (p.body.velocity.x * this.outSide < 0) p.body.velocity.x = 0;
        } else {
            this.outSide = out;
        }
        // Her under it.
        if (s.route !== OUT || s.mode !== 'play' || Math.abs(p.y - d.y) > 30) return;
        const keel = y + this.h - 4, head = p.y - PLAYER.bodyHeight;
        if (Math.abs(p.x - this.cx) >= half || head >= keel) return;
        if (a.coming) {
            s.scareContact(this.cx, 'boat');
            if (s.mode !== 'play') this.pinned = true;
            return;
        }
        // Down, or still too low on its way up: she is held at its end.
        const side = p.x < this.cx ? -1 : 1;
        const to = this.cx + side * half;
        p.body.x += to - p.x;
        p.x = to;
        if (p.body.velocity.x * side < 0) p.body.velocity.x = 0;
    }
}

// The steward on his rounds (population: `haz_steward_rounds`): up and down deck 8's hallway
// behind his cart. The two of them fill it: she is held back, and carried along if he comes at her
// (never a fright). At some doors he pulls the cart in and knocks: for a few seconds the way is free.
export class Rounds {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        // (His round is one corridor's: short of any door or wall across the deck, ShipScene `stopShort`.)
        const span = s.spanOn((def.x0 + def.x1) / 2, def.x0, def.x1, def.y, 30);
        this.def = def = { ...def, x0: span.lo, x1: span.hi };   // { x0, x1, y, v (m/s), stops: [x], wait (s), who }
        this.p = world.people.add({ id: def.id, who: def.who, x: def.x0, y: def.y, route: 'inside', face: 1, owned: true });
        this.cart = s.add.image(def.x0, def.y, 'shipart', 'service-cart').setOrigin(0.5, 1).setDepth(D.props + 0.06);
        this.swan = s.add.image(def.x0, def.y - 28, 'shipart', 'towel-swan').setOrigin(0.5, 1).setDepth(D.props + 0.061);
        this.dark = s.add.rectangle(0, def.y - 2, 28, 70, 0x2e222f).setOrigin(0.5, 1).setDepth(D.decor + 0.105).setVisible(false);
        world.add([this.cart, this.swan, this.dark]);
        this.x = def.x0 + 40;
        this.dir = 1;
        this.until = 0;             // waiting (at an end, in a doorway) until then
        this.aside = false;
        this.depth = this.p?.sprite.depth ?? 0;
        this.d = { x: (def.x0 + def.x1) / 2, y: def.y };
    }

    // A tangerine at his cart's wheels: he stops, puts it on his cart, and goes on; hers to take
    // back with E. Not spent (docs/plan-three-uses.md §2).
    offered(t) {
        const s = this.scene, d = this.def;
        if (!this.p || this.aside || this.fruit || !s.loose.near(t, this.x + this.dir * 26, d.y, 22, 14)) return false;
        const img = this.fruit = s.loose.claim(t).setDepth(this.swan.depth + 0.001);
        this.until = s.time.now + 900;
        sfx.at(this.x, d.y).take();
        const cart = this.cart;
        const entry = { id: `${d.id}_fruit`, get x() { return cart.x; }, y: d.y, route: 'inside', items: [], reach: 24, interact: () => {
            entry.done = true;
            this.fruit = null;
            s.gainTangerine(img.x, img.y);
            img.destroy();
        } };
        this.world.things.push(entry);
        return true;
    }

    // Her cry: he pulls his cart in against the wall at once, as at a knock, a while.
    heard() {
        const time = this.scene.time.now;
        if (this.aside || !this.p || !this.world.hears(this.x, this.def.y)) return;
        this.aside = true;
        this.cried = true;
        this.until = time + CRY.startleMs;
        this.world.pop(this.p.x, this.def.y - PLAYER.height - 6, 'alert', 1200);
        sfx.at(this.x, this.def.y).oh();
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.p;
        if (!p || !nearby(s, this.d)) return;
        const D = s.DEPTH;
        if (time >= this.until) {
            if (this.aside) {
                this.aside = false;
                this.dark.setVisible(false);
                if (s.route === 'inside' && !this.cried) sfx.at(this.dark.x, d.y).doorShut();
                this.cried = false;
            }
            const before = this.x;
            this.x += this.dir * d.v * M * dt;
            if (this.x >= d.x1) { this.x = d.x1; this.dir = -1; this.until = time + 900; }
            else if (this.x <= d.x0) { this.x = d.x0; this.dir = 1; this.until = time + 900; }
            for (const stop of d.stops) {
                // (His cart's nose at the door.)
                const nose = stop - this.dir * 26;
                // (Reached, not left: from the nose he had stopped at, the same door stopped him again every 3 s, for good:
                // he stood at it with his back to us and never moved, the user's play, 2026-12-11.)
                if ((before - nose) * (this.x - nose) <= 0 && before !== nose && time >= this.until) {
                    this.x = nose;
                    this.until = time + d.wait * 1000;
                    this.aside = true;
                    this.dark.setPosition(stop, d.y - 2).setVisible(true);
                    // (He knocks, and has it open.)
                    if (s.route === 'inside') {
                        sfx.at(stop, d.y).knock();
                        s.time.delayedCall(170, () => sfx.at(stop, d.y).knock());
                        s.time.delayedCall(420, () => sfx.at(stop, d.y).door());
                    }
                    break;
                }
            }
        }
        const moving = time >= this.until;
        p.x = this.x;
        p.dir = this.dir;
        if (this.aside) {
            // In the doorway: the cart's nose in, him behind it with his back to us.
            p.x = this.x + this.dir * 26 - this.dir * 9;
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.back ?? p.meta.stand).setDepth(D.decor + 0.12).setScale(0.94);
            this.cart.setPosition(this.x + this.dir * 26 + this.dir * 7, d.y - 2).setDepth(D.decor + 0.11).setScale(0.9);
        } else {
            p.sprite.setDepth(this.depth).setScale(1);
            if (moving && (P.anim(p, 'push') || P.anim(p, 'walk'))) { /* walking */ } else {
                p.sprite.anims.stop();
                p.sprite.setFrame(p.meta.stand);
            }
            this.cart.setPosition(this.x + this.dir * 26, d.y).setDepth(D.props + 0.06).setScale(1).setFlipX(this.dir < 0);
        }
        this.swan.setPosition(this.cart.x, this.cart.y - 28 * this.cart.scaleY).setDepth(this.cart.depth + 0.001).setScale(this.cart.scaleX)
            .setFlipX(this.dir < 0);
        // (Her tangerine on the cart's top, beside the swan.)
        this.fruit?.setPosition(this.cart.x - this.dir * 8, this.cart.y - 31 * this.cart.scaleY).setDepth(this.swan.depth + 0.001);
        P.place(p);
        if (this.aside || s.route !== 'inside' || (s.mode !== 'play' && s.mode !== 'push') || Math.abs(her.y - d.y) > 100) return;
        // Across the hallway: his back to the cart's nose.
        const a = Math.min(this.x - this.dir * 15, this.x + this.dir * 39), b = Math.max(this.x - this.dir * 15, this.x + this.dir * 39);
        const half = PLAYER.bodyWidth / 2;
        if (her.x <= a - half || her.x >= b + half) return;
        // (In her dash she is through him and his cart: the user, 2026-12-09, "the NPC's should be passable on dash".)
        if (s.lungeSafe()) return;
        const side = her.x < (a + b) / 2 ? -1 : 1;
        const to = side < 0 ? a - half : b + half;
        her.body.x += to - her.x;
        her.x = to;
        if (her.body.velocity.x * side < 0) her.body.velocity.x = 0;
        if (time > (this.bumpAt ?? 0)) {
            this.bumpAt = time + 1600;
            sfx.at(this.x, d.y).grumble();
        }
    }
}

// --- The region's part of the story (mixed into the Story) --------------------------------------

export const outside = {
    setupOutside() {
        const s = this.scene, w = this.world, B = w.data.balcony, D = s.DEPTH;
        if (!B) return;
        this.outsideTextures();
        this.gusts = w.gusts = new Gusts(w, B);
        w.movers.push(this.gusts);
        w.winds.push(this.gusts);
        for (const f of B.furniture) {
            const img = s.add.image(f.x, f.y, 'shipart', f.frame).setOrigin(0.5, 1).setFlipX(!!f.flip).setDepth(D.exterior + 0.09);
            w.add([img]);
            s.shellSlopes.push({ deck: deckOf(B, f.y), gfx: img });
        }
        for (const g of B.perch) w.movers.push(new PerchGull(w, g));
        for (const l of B.lines) w.movers.push(new Laundry(w, l, this.gusts));
        for (const o of B.occupied) w.movers.push(new Occupied(w, o));
        if (w.data.drill) w.movers.push(this.drill = new DrillBoat(w, w.data.drill));
        // The ajar balcony doors: the glass slid aside, the cabin's light, a curtain blowing out.
        this.ajar = {};
        for (const room of Object.values(w.rooms)) {
            for (const d of room.doors ?? []) {
                if (d.kind !== 'balcony') continue;
                // (The balcony's own picture with its sliding door open on the lit cabin, a sheer curtain in the doorway:
                // generated, tools/build_balconies.py. It was a pale rectangle and a curtain drawn here, which "don't look
                // like doors at all", the user, 2026-11-23.)
                const out = w.data.outside, U = s.cache.json.get('balcony-layout').unit;
                const u = out.units.find(u => u.y === d.outY && d.outX >= u.x && d.outX < u.x + out.unit);
                w.balconyUnits[`${u.x}:${u.y}`]?.setFlipX(false);
                const door = s.add.image(u.x + U.x, u.y - out.partition, 'balcony-unit-ajar').setOrigin(0, 0).setDepth(D.exterior + 0.055);
                w.add([door]);
                s.shellSlopes.push({ deck: u.deck, gfx: door });
                this.ajar[room.id] = [door];
            }
        }
        this.refreshOutside();
    },

    outsideTextures() {
        const s = this.scene;
        const make = (key, w, h, draw) => {
            if (s.textures.exists(key)) return;
            const g = s.make.graphics({ x: 0, y: 0 }, false);
            draw(g);
            g.generateTexture(key, w, h);
            g.destroy();
        };
        // A towel over a rail: white, tinted by the game; two stripes.
        make('rail-towel', 12, 24, g => {
            g.fillStyle(0xffffff, 1).fillRect(0, 0, 12, 23).fillRect(1, 23, 10, 1);
            g.fillStyle(0xc7dcd0, 1).fillRect(0, 4, 12, 2).fillRect(0, 17, 12, 2).fillRect(11, 0, 1, 23);
        });
        const cloth = (key, w, h, colour, shade, extra) => make(key, w, h, g => {
            g.fillStyle(0x625565, 1).fillRect(1, 0, 2, 3).fillRect(w - 3, 0, 2, 3);        // the pegs
            g.fillStyle(colour, 1).fillRect(0, 2, w, h - 2);
            g.fillStyle(shade, 1).fillRect(w - 2, 2, 2, h - 2).fillRect(0, h - 2, w, 2);
            extra?.(g);
        });
        cloth('cloth-towel', 17, 69, 0xf68181, 0xc34d6d, g => g.fillStyle(0xffffff, 1).fillRect(0, 10, 17, 3).fillRect(0, 56, 17, 3));
        cloth('cloth-towel-b', 16, 64, 0x4d9be6, 0x3a6fb5, g => g.fillStyle(0xfbff86, 1).fillRect(0, 20, 16, 4).fillRect(0, 30, 16, 4));
        cloth('cloth-dress', 16, 68, 0xfbb954, 0xe6904e, g => {
            g.fillStyle(0xffffff, 1);
            for (let y = 8; y < 64; y += 9) g.fillRect(3 + (y % 2) * 6, y, 2, 2).fillRect(10 - (y % 2) * 6, y + 4, 2, 2);
        });
        cloth('cloth-tee', 15, 20, 0xffffff, 0xc7dcd0, g => g.fillStyle(0x1ebc73, 1).fillRect(4, 8, 7, 5));
        cloth('cloth-shorts', 13, 15, 0x1ebc73, 0x239063, g => g.fillStyle(0x239063, 1).fillRect(6, 8, 1, 7));
        cloth('cloth-sock', 6, 14, 0xffffff, 0xc7dcd0, g => g.fillStyle(0xe83b3b, 1).fillRect(0, 4, 6, 2));
        // An ajar balcony door: the glass slid aside on the lit cabin.
        make('balcony-ajar', 34, 98, g => {
            g.fillStyle(0xf4f4f4, 1).fillRect(0, 0, 34, 98);
            g.fillStyle(0xfdf0c8, 1).fillRect(2, 2, 30, 96);
            g.fillStyle(0xf9c22b, 0.35).fillRect(2, 60, 30, 38);
            g.fillStyle(0x8fd3ff, 0.55).fillRect(22, 2, 10, 96);          // the glass, slid aside
            g.fillStyle(0xffffff, 0.8).fillRect(24, 6, 1, 80);
            g.fillStyle(0xc7dcd0, 1).fillRect(21, 2, 1, 96);
        });
        make('balcony-curtain', 12, 78, g => {
            g.fillStyle(0xffffff, 0.92).fillRect(0, 0, 12, 76).fillRect(1, 76, 10, 2);
            g.fillStyle(0xc7dcd0, 1).fillRect(3, 0, 1, 76).fillRect(8, 0, 1, 76);
        });
    },

    // The guest's balcony door is shut until she has let him in.
    refreshOutside() {
        const guest = this.ajar?.guest10;
        if (guest) guest.forEach(i => i.setVisible(this.P.has('guest')));
    },

    updateOutside(dt, time) {
        const s = this.scene, w = this.world, her = s.player;
        if (!w.data.balcony) return;
        this.rivalOnWalkway(time);
        // The guest on his balcony waves at her when she is in sight of him.
        const g = this.who('npc_balcony_guest');
        if (g?.on && s.route === OUT && g.state !== 'acting') {
            const near = Math.abs(her.y - g.y) < 150 && Math.abs(her.x - g.x) < 6 * M;
            if (near) {
                g.dir = her.x < g.x ? -1 : 1;
                this.people.place(g);
                if (time > (this.guestWaveAt ?? 0)) {
                    this.guestWaveAt = time + 3400;
                    this.people.play(g, 'wave');
                    // (His call with it, every other wave.)
                    if (time > (this.guestHeyAt ?? 0)) {
                        this.guestHeyAt = time + 6000;
                        sfx.at(g.x, g.y).hey();
                    }
                }
            }
        }
    },

    // The security officer on the boat walkway, looking into a tender (population: `riv_walkway`):
    // once, as she comes along; he sees her, salutes, and hurries off aft.
    rivalOnWalkway(time) {
        const s = this.scene, r = this.who('riv_walkway'), her = s.player;
        if (!r?.on || this.rivWalking || s.route !== OUT || s.mode !== 'play') return;
        if (Math.abs(her.y - r.y) > 6 || Math.abs(her.x - r.x) > 3.4 * M) return;
        this.rivWalking = true;
        r.state = 'acting';
        r.dir = her.x < r.x ? -1 : 1;
        this.people.place(r);
        r.sprite.anims.stop();
        r.sprite.setFrame(r.meta.stand);
        const bang = s.add.text(r.x, r.y - 64, '!', {
            fontFamily: 'Verdana, sans-serif', fontSize: '12px', fontStyle: 'bold', color: '#2e222f', stroke: '#ffffff', strokeThickness: 3, resolution: 4,
        }).setOrigin(0.5, 1).setDepth(s.DEPTH.fx);
        this.world.add([bang]);
        sfx.at(r.x, r.y).oh();
        s.time.delayedCall(700, () => {
            bang.destroy();
            r.dir = 1;
            this.people.place(r);
            this.people.anim(r, 'walk', { speed: 1.8 });
            const end = r.x + 7 * M;
            s.tweens.add({
                targets: r, x: end, duration: 2100,
                onUpdate: () => { this.people.place(r); r.sprite.setAlpha(Math.min(1, (end - r.x) / 60)); },
                onComplete: () => { this.P.setFlag('riv_walkway'); },
            });
        });
    },

    // She opens his balcony door from inside (population: `scn_guest`): he comes in, thanks her,
    // and gives her the book he was reading out there: the seventh. His balcony door stays ajar.
    guestIn() {
        const s = this.scene, w = this.world, her = s.player, room = w.rooms.guest10;
        const g = this.who('npc_guest_in');
        if (!room || !g) {
            w.giveBook(7);
            return;
        }
        const door = room.doors.find(d => d.kind === 'balcony').x, rest = g.x;
        w.cut(async () => {
            sfx.doorSlide();
            g.state = 'acting';
            g.x = door + 6;
            g.dir = -1;
            this.people.place(g);
            g.sprite.setAlpha(0);
            // She steps back from the door; he comes in from the balcony.
            her.setFlipX(false);
            s.pose('run', 1);
            await w.tween({ targets: her, x: door - 44, duration: 420 });
            her.body.reset(her.x, her.y);
            s.pose('stand');
            this.people.anim(g, 'walk');
            await w.tween({ targets: g.sprite, alpha: 1, duration: 200 });
            await w.tween({ targets: g, x: door - 14, duration: 500, onUpdate: () => this.people.place(g) });
            sfx.at(g.x, g.y).aah();
            await this.people.play(g, 'thanks');
            await w.wait(150);
            await w.handOver(g, '@book-7', () => w.giveBook(7));
            await w.wait(250);
            // And goes to sit down with a sigh: at home again.
            this.people.anim(g, 'walk');
            g.state = 'acting';
            await w.tween({ targets: g, x: rest, duration: Math.abs(g.x - rest) * 14, onUpdate: () => this.people.place(g) });
            this.people.idle(g);
        });
    },
};
