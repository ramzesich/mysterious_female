// What she hears that nothing in particular makes (§5.2): the sea along the side, the engines low
// in the ship, the wind up top, the ventilation indoors, water lapping in the pools; the small
// steady sounds of a few places; and her own going, footstep by footstep, on whatever is under her.
// Each layer's loudness is set here from where she is; the layers themselves are in src/sfx.js.

import { SOUND, SHAFT } from '../config.js';
import { sfx, STALL_TUNES, STALL_BEAT, PIANO_TUNES, PIANO_BEAT } from '../sfx.js';
import { OUTSIDE } from './world.js';

const M = 48;
// Her own closed places (the user, 2026-12-09: the lifeboat "is its own area"; "The shaft is also its own area, so no
// sounds from the outside"): nothing of the ship is heard in them, nor they from the ship. Only over one of the
// shaft's grilles the deck it looks down on comes up through it, muffled.
const OWN = new Set(['lifeboat', 'duct']);
// Places with a sound of their own, heard only near them: where (px), within what reach, what, and
// how often (seconds, from..to).

const PLACES = [
    // The casino on deck 7: chips somewhere, a machine paying out.
    { deck: 7, x: 480 + 161 * M, reach: 13 * M, every: [1.8, 5], play: (x, y) => (Math.random() < 0.6 ? sfx.at(x, y).chips() : sfx.at(x, y).slot()), spread: 9 * M },
    // Magnum's pianist on deck 7 (the user, 2026-12-05: "mild piano music in the background"): his tune phrase after
    // phrase, each 8 beats, heard within 12 m of his piano (116.0 m).
    // (`fresh`: a phrase starts the moment she can hear him, not up to a phrase's length later (the user, 2026-12-05: it
    // "starts playing with a delay"; a phrase is as loud as where she was as it began, and one begun at the edge of
    // earshot was hardly heard): outside its reach, or before the page's sound runs, nothing is counted; and a phrase
    // asked for and not played (as the page opens, her ears not yet on her) is asked again the next frame.)
    { deck: 7, x: 480 + 116.0 * M, reach: 12 * M, every: [8 * PIANO_BEAT, 8 * PIANO_BEAT], phrase: 0, fresh: true,
      play(x, y) { sfx.at(x, y).pianoPhrase(this.phrase++); } },
    // The bridge on deck 10: the radar's sweep.
    { deck: 10, x: 2040, reach: 8 * M, every: [3.6, 3.6], play: (x, y) => sfx.at(x, y).ping() },
    // The restrooms by the Chapel (deck 12): someone in the shut stall humming a phrase now and then, heard only inside
    // (`room`: its route; `at`: px from its left edge, the stall's middle); a note rises over the stall's top for each
    // note sung, as it starts (`play` returns their times; `notes.up`: px up; the party's notes' look), so it shows with the sound off too (the
    // user, 2026-11-25: "I just imagined there would be notes coming up from the stall").
    { room: 'restroom', at: 104, every: [3, 6.5], notes: { up: 76 },
      play: (x, y) => { const n = Math.floor(Math.random() * 4); sfx.at(x, y).stallHum(n); let at = 0.14; return STALL_TUNES[n % 4].map(([, beats]) => { const s = at; at += beats * STALL_BEAT; return s; }); } },
];

export class Soundscape {
    constructor(scene) {
        this.scene = scene;
        this.levelsAt = 0;
        this.walked = 0;
        this.rolled = 0;
        this.last = null;
        this.gullAt = 6;
        this.clock = 0;
        this.placeAt = PLACES.map(() => 0);
    }

    // Out in the open: on the outside route, or on a deck with no ship's side beside her.
    open() {
        const s = this.scene, p = s.player;
        if (s.overview || s.fromAfar || s.route === OUTSIDE) return true;
        if (s.route !== 'inside') return false;
        const deck = s.deckOfY(p.y);
        if (deck === null) return true;             // over deck 12: the roof, the funnel
        return !s.exteriorLayer.getTileAt(Math.floor(p.x / 16), s.deckFloors[deck] - 4);
    }

    // What is under her feet: 'carpet' inside, 'deck' on the open decks' planks, 'metal' on the
    // roof and the funnel, 'duct' in the duct.
    floor() {
        const s = this.scene;
        if (s.route === 'duct') return 'duct';
        if (s.route === 'inside' && s.deckOfY(s.player.y) === null) return 'metal';
        return this.open() ? 'deck' : 'carpet';
    }

    update(dt) {
        const s = this.scene, p = s.player;
        this.clock += dt;
        this.ears();
        if (this.clock >= this.levelsAt) {
            this.levelsAt = this.clock + 0.15;
            sfx.ambience(this.levels());
        }
        if (s.overview || s.intro) return;
        this.steps();
        this.places(dt);
        // Out on deck, a gull somewhere off the ship now and then.
        this.gullAt -= dt;
        if (this.gullAt <= 0) {
            this.gullAt = 9 + Math.random() * 14;
            // (Off the ship: no door of the deck stands before it, `free`.)
            if (this.open()) sfx.at(p.x + (Math.random() < 0.5 ? -1 : 1) * (380 + Math.random() * 260), p.y - 120, undefined, true).gull();
        }
    }

    // Her ears are where she is; while a scene shows somewhere else (the horn's cascade, a look
    // through the telescope), where the camera is.
    ears() {
        const s = this.scene, p = s.player;
        const view = s.cameras.main.worldView;
        const away = Math.abs(view.centerX - p.x) > 300 || Math.abs(view.centerY - p.y) > 220;
        // (A sound placed in the world is heard only from the deck her ears are on: `deckOfY` of each.)
        const deckOf = this.deckOf ??= (y => s.deckOfY(y));
        // (Her route too, so that a sound from the other side of the ship's side is not heard: the user's D11; and what
        // stands between a sound and her, `between`. Not while the camera is away, which may show either.)
        if (away && !s.overview) sfx.listen(view.centerX, view.centerY + 40, deckOf);
        else sfx.listen(p.x, p.y - 30, deckOf, s.route, this.walls ??= (pos => this.between(pos)));
    }

    // What stands between a sound placed in the world and her (the user, 2026-12-09: "let's implement the door/wall
    // muffling"): `walls`, how many shut doors across the deck and walls of a room; one, and src/sfx.js muffles it,
    // two or more, and it is not heard. Nothing (null): heard as it is. A door that stands open is no wall.
    //   - a room behind a door (her cabin, the laundry, a balcony cabin): its wall is one, both ways; from one room
    //     to another, two;
    //   - her own closed places, the lifeboat and the shaft (`OWN`): nothing in, nothing out; but in the shaft, over a
    //     grille (as its view opens, `SHAFT.over`), the deck under it is heard through it, muffled (`across`: from
    //     another deck than her ears', the shaft being drawn in deck 9's height);
    //   - the ship's side is src/sfx.js's own rule (the outside route against every other).
    // A sound that names no route (`pos.route` null: a scene's, a timer's) is taken as the deck's own, the corridor's;
    // in a room, as the room's when it is within the room's ends.
    // (A room lies behind the corridor's wall all along its length, and a door across the corridor may stand before
    // its middle: the doors counted are those between the corridor's end of the way and the room's nearest end, not
    // where in the room she, or the sound, happens to be. The pantry, the Chapel's restrooms.)
    between(pos) {
        const s = this.scene, w = s.world, p = s.player, E = s.route, Q = pos.route ?? null;
        if (OWN.has(E) || OWN.has(Q)) {
            if (Q === E) return null;
            const d = w.data.duct;
            const grille = E === 'duct' && Q !== OUTSIDE && !OWN.has(Q) && s.deckOfY(pos.y) === d.dropDeck
                && (w.cones ?? []).some(c => Math.abs(p.x - c.x) < SHAFT.over);
            return grille ? { walls: 1, across: true } : { walls: 2 };
        }
        if (E === OUTSIDE || Q === OUTSIDE) return null;
        // (`a`, `b`: the two ends of the way along the corridor.)
        let walls = 0, a = pos.x, b = p.x;
        if (E !== 'inside') {
            if (Q === E || (Q === null && this.nearest(E, pos.x) === pos.x)) return null;
            walls = Q === null || Q === 'inside' ? 1 : 2;
            b = this.nearest(E, pos.x);
        } else if (Q !== null && Q !== 'inside') {
            walls = 1;
            a = this.nearest(Q, p.x);
        }
        if (walls < 2) {
            const deck = s.deckOfY(pos.y);
            this.doorDecks ??= new Map(s.bulkheads.map(d => [d, s.deckOfY(d.floor)]));
            for (const d of s.bulkheads) {
                if (!d.open && this.doorDecks.get(d) === deck && (d.x - a) * (d.x - b) < 0) walls++;
            }
        }
        return walls ? { walls } : null;
    }

    // The place in a room nearest to x along the deck: x itself within the room's two ends (the walls that stop her in
    // it: the ship scene's `routeWalls`), else the nearer end.
    nearest(route, x) {
        this.spans ??= {};
        if (!(route in this.spans)) {
            const xs = (this.scene.routeWalls || []).filter(z => z.route === route).map(z => z.x);
            this.spans[route] = xs.length > 1 ? [Math.min(...xs) - 16, Math.max(...xs) + 16] : null;
        }
        const span = this.spans[route];
        return span ? Math.max(span[0], Math.min(span[1], x)) : x;
    }

    // How loud each layer is where she stands (0 to 1).
    levels() {
        const s = this.scene, p = s.player;
        // From outside (O) the whole ship is in front of us: the sea and the wind.
        if (s.overview || s.fromAfar) return { sea: 1, wind: 0.5, engine: 0.15 };
        const high = Phaser.Math.Clamp((s.deckAt(p.y) - 4) / 8, 0, 1);        // 0 on deck 4, 1 on deck 12
        const open = this.open();
        const inRoom = s.route !== 'inside' && s.route !== OUTSIDE;       // a room behind a door, the duct
        const engine = 0.12 + 0.88 * (1 - high) ** 1.6;
        // A pool with water in it, near enough to hear it lap; in it, little else.
        let water = 0;
        for (const pool of s.pools) {
            if (!pool.water.visible || Math.abs(pool.y - p.y) > 100) continue;
            const d = Math.max(0, pool.x0 - p.x, p.x - pool.x1);
            water = Math.max(water, 1 - d / (8 * M));
        }
        if (s.mode === 'swim') return { sea: 0.15, wind: 0.1, engine: engine * 0.4, water: 1 };
        if (open) return { sea: 0.95 - 0.5 * high, wind: 0.22 + 0.6 * high, engine: engine * 0.45, water };
        if (s.route === 'duct') return { sea: 0.03, engine: engine * 1.2, air: 1.3 };
        if (inRoom) return { sea: 0.06, engine: engine * 0.8, air: 0.5 };
        return { sea: 0.14, engine, air: 0.8, water: water * 0.3 };
    }

    // Her feet, her hands on a ladder's rungs, a cart's wheels, her strokes in the pool: one sound
    // for each stretch she has covered, whatever moves her (her own run, a scene's walk).
    steps() {
        const s = this.scene, p = s.player;
        // (The intro walks her out of her door and sounds her steps on her clip's own frames.)
        if (s.intro) { this.last = null; this.walked = 0; return; }
        const was = this.last ?? { x: p.x, y: p.y, mode: s.mode };
        const dx = Math.abs(p.x - was.x), dy = Math.abs(p.y - was.y);
        this.last = { x: p.x, y: p.y, mode: s.mode };
        // (Put somewhere else by a door, a scene or a fright: not walked. Nor slid back or held by the shaft's gust,
        // braced on all fours: src/world/shaftwind.js; the user, 2026-12-09: it "plays her crawl sounds rapidly".)
        if (dx + dy > 40 || was.mode !== s.mode || !p.visible || p.alpha < 0.5 || s.world?.shaftWind?.held) {
            this.walked = 0;
            return;
        }
        const stride = SOUND.stride;
        if (s.mode === 'ladder' || s.mode === 'trunk') {
            this.walked += dy;
            if (this.walked >= 15) { this.walked = 0; sfx.rung(); }
        } else if (s.mode === 'stairs') {
            this.walked += Math.hypot(dx, dy);
            if (this.walked >= stride) { this.walked = 0; sfx.step(s.flight?.outside ? 'metal' : 'stair'); }
        } else if (s.mode === 'swim') {
            // (Her stroke's splash is on its clip's own frame: `HER_SOUNDS` in the ship scene.)
        } else if (s.mode === 'push') {
            this.walked += dx;
            this.rolled += dx;
            if (this.walked >= stride) { this.walked = 0; sfx.step(this.floor()); }
            if (this.rolled >= 20) { this.rolled = 0; sfx.roll(); }
        } else if ((s.mode === 'play' && s.grounded && !s.wading && !s.slipDir) || (s.mode === 'scripted' && dy === 0 && dx > 0)) {
            // Running, or walking with something in her hands: a step as a foot comes down in her clip (SOUND.runSteps,
            // SOUND.carrySteps); else by the floor walked.
            const clip = p.anims.isPlaying ? p.anims.currentAnim?.key : null;
            const feet = clip === 'her-run' ? SOUND.runSteps : clip === 'her-carry-run' ? SOUND.carrySteps : null;
            if (!s.crawling && feet) {
                const i = (p.anims.currentFrame?.index ?? 1) - 1;
                if (i !== this.runFrame && feet.includes(i)) sfx.step(this.floor());
                this.runFrame = i;
                this.walked = 0;
                return;
            }
            this.runFrame = -1;
            this.walked += dx;
            const each = s.crawling ? stride * 0.8 : s.isLunging() ? stride * 1.35 : stride;
            if (this.walked >= each) { this.walked = 0; sfx.step(s.crawling && s.route !== 'duct' ? 'crawl' : this.floor()); }
        }
    }

    // Notes rising over a place that sings (the restrooms' stall): one a sung note, at its time (`times`, s), the party's look.
    notes(place, times) {
        const s = this.scene, room = s.world.rooms[place.room], top = room.def.floor - place.notes.up;
        times.forEach((when, i) => {
            s.time.delayedCall(when * 1000, () => {
                if (s.route !== place.room) return;
                const note = s.add.text(place.x + Phaser.Math.Between(-10, 10), top, ['♪', '♫', '♪'][i % 3], {
                    fontFamily: 'Verdana, sans-serif', fontSize: '9px', color: ['#e83b3b', '#4d9be6', '#905ea9'][i % 3], resolution: 4,
                }).setOrigin(0.5).setDepth(s.DEPTH.fx);
                s.world.add([note]);
                s.tweens.add({ targets: note, y: top - 30, x: note.x + Phaser.Math.Between(-10, 10), alpha: 0, duration: 1400,
                    ease: 'Sine.easeOut', onComplete: () => note.destroy() });
            });
        });
    }

    places(dt) {
        const s = this.scene, p = s.player;
        const deck = s.route === 'inside' ? s.deckOfY(p.y) : null;
        PLACES.forEach((place, i) => {
            // (A room's: while she is in it, wherever she stands.)
            if (place.room) {
                const room = s.world?.rooms?.[place.room];
                if (s.route !== place.room || !room?.def) return;
                place.x = room.def.x0 + place.at;
            } else if (s.route !== 'inside' || place.deck !== deck || Math.abs(p.x - place.x) > place.reach + SOUND.far) return;
            if (place.fresh && (!sfx.running || Math.abs(p.x - place.x) > place.reach)) {
                this.placeAt[i] = 0;
                return;
            }
            this.placeAt[i] -= dt;
            if (this.placeAt[i] > 0) return;
            const [a, b] = place.every;
            this.placeAt[i] = a + Math.random() * (b - a);
            const before = sfx.playedCount;
            const sung = place.play(place.x + (Math.random() - 0.5) * 2 * (place.spread ?? 0), p.y - 30);
            // (Not heard after all, in the scene's first moments before her ears are on her: the next frame tries again.)
            if (place.fresh && sfx.playedCount === before) this.placeAt[i] = 0;
            if (place.notes && sung) this.notes(place, sung);
        });
    }
}
