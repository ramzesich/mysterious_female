// Deck 9's officer measuring the officers' corridor (part 11's deck 9, item 7; the user, 2026-12-12: "give her some more
// unique and interesting mechanic"; the tape measure, "This is passable, both the officer and the tape are considered to be
// in the background. But when the tape is released, and its hooked end reels back fast, it is a moving obstacle, and it hits
// us like a runner would"; then "Also, the officer bumps the player"). A `QUEUES` line of one (tools/population.py
// `haz_officer_9`): her round 54 to 70 m, a door's measure at two doors each way (QW): she walks past the door, turns to it,
// bends, hooks her tape's end on its frame, backs away 3 m bent over the tape (RR), reads it, lets go: the end flies back
// to her case (400 px/s) and she straightens and walks on. In her way: run into, she bounces her (10f); a hop clears her.
// The taut tape is passed through; its end flying back is the hit (`tape`: head-on the spin, at her back the shove, QJ),
// a hop clears it. With a load near, or at her "Excuse me!": walking, her back to her; with the tape out, she holds still,
// out of her way. Her dash: with the tape out she lets go at once (QP); walking, she turns to look the way Bumbusik went
// (RX). A tangerine lying on her way: she stops, bends, draws the tape over it, lets it snap, and walks on; it stays (QT).
// Her pictures: her character's state "Tape measure C" (assets/source/people/officer_9-raw/, its README); the case in her
// fist by rule (`tape-held/`), the tape drawn here.

import { Queue } from './hazards.js';
import { MEASURER as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const here = (s, d) => s.route === 'inside' && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;
// The tape: its lit edge, its body, its ticks; the tab of steel on its end.
const LIT = 0xf4d440, BODY = 0xcca02c, TICK = 0x4a3a16, STEEL = 0x969aa0, STEEL_LIT = 0xced2d8, STEEL_DARK = 0x464850;
const OUT = ['hook', 'back', 'read', 'fRead'];          // the phases with her tape out

export class Measurer extends Queue {
    constructor(world, def) {
        super(world, def);
        const s = this.scene, p = this.people[0];
        this.lo = def.x0;
        this.hi = def.x1;
        // Each way a leg: the doors she measures at (each with where she stands and which way she faces to hook it), then
        // its end, where she turns.
        const stop = (door, face) => ({ door, face, at: door + (face > 0 ? C.standAt[0] : C.standAt[1]) });
        this.legs = [{ dir: 1, stops: def.doors.aft.map(x => stop(x, -1)), end: this.hi },
                     { dir: -1, stops: def.doors.fwd.map(x => stop(x, 1)), end: this.lo }];
        this.leg = 0;
        this.stop = 0;
        this.phase = 'walk';
        this.k = 0;
        this.tape = s.add.graphics().setDepth((p ? p.depth0 : s.DEPTH.props) - 0.0005);
        world.add([this.tape]);
        if (p) {
            p.dir = 1;
            p.x = this.lo;
            world.people.place(p);
        }
    }

    // Her cry: only "Excuse me!" with a load (her D with her hands free is her dash: `dashed`).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0]?.x ?? this.lo, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // In her dash: with the tape out, startled, she lets go (QP); walking, she turns to look the way Bumbusik went (RX).
    dashed(p, time) {
        if (OUT.includes(this.phase)) return this.letGo();
        if (this.phase === 'walk' || this.phase === 'turn') {
            if (time < (this.lookUntil ?? 0)) return;
            this.lookUntil = time + C.look;
            this.lookDir = Math.sign(this.scene.player.body.velocity.x) || (this.scene.player.flipX ? -1 : 1);
            sfx.at(p.x, this.def.y).oh();
        }
    }

    // A tangerine come to rest near her, either side, not measured yet: hers to measure as soon as her hands are free (QT;
    // the user, 2026-12-12: "we agreed she would measure the thrown tangerine, letting us pass"); it stays where it lies.
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0];
        if (!p || !nearby(s, d) || t.route !== 'inside' || t.measured || this.fruit) return false;
        // Thrown at her, it reaches her middle (the people's box, `Queue.offered`): it glances off her back the way it
        // came and drops at her feet (it flew through her and rolled 5 m on, 2026-12-12).
        if (!t.resting) {
            if (!t.glanced && s.loose.near(t, p.x, d.y - 30, 15, 31, 'inside')) {
                t.glanced = true;
                const side = Math.sign(s.player.x - p.x) || -p.dir;
                t.img.body.setVelocity(side * C.glance, Math.max(0, t.img.body.velocity.y));
                sfx.at(p.x, d.y).plop();
            }
            return false;
        }
        if (Math.abs(t.img.x - p.x) <= C.fruitReach && Math.abs(t.img.y + 3 - d.y) < 12) this.fruit = t;
        return false;
    }

    // While she measures a tangerine she is out of Bumbusik's way (passable, washed as out of her way).
    busy() {
        return this.forFruit && ['fBend', 'fBack', 'fRead', 'reel', 'rise'].includes(this.phase);
    }

    letGo() {
        this.phase = 'reel';
        this.k = 0;
        sfx.at(this.people[0].x, this.def.y).swish();
    }

    // Where the tape starts, at her case's front, and its row (the top of its two).
    exit(p) {
        return { x: p.dir > 0 ? p.x + C.exit[0] : p.x - C.exit[0] - 1, y: this.def.y + 1 - C.exit[1] };
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.people[0];
        if (!p || !nearby(s, d)) return;
        if (s.mode !== 'play' || s.route !== 'inside' || s.viewing) this.graceUntil = time + 1000;
        const ms = dt * 1000, A = p.meta.anims;
        const load = (this.world.carry && here(s, d) && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < 62)
            || time < (this.criedUntil ?? 0);
        // A load near: with the tape out she holds still, out of her way; else her back to her, the round held.
        if (load) {
            p.aside = true;
            if (OUT.includes(this.phase)) this.show(p, p.sprite.frame.name, false);
            else this.show(p, p.meta.back ?? p.meta.stand, false);
            this.drawTape(p);
            return;
        }
        p.aside = false;
        // Her look after Bumbusik's dash (RX): turned the way she went, standing.
        if (time < (this.lookUntil ?? 0) && (this.phase === 'walk' || this.phase === 'turn')) {
            const dir = p.dir;
            p.dir = this.lookDir;
            this.show(p, p.meta.stand, true, time);
            p.dir = dir;
            this.drawTape(p);
            return;
        }
        this.k += ms;
        p.moving = 0;
        const frame = this.step(p, ms) ?? p.meta.stand;
        p.aside = this.busy();
        this.show(p, frame, !p.aside, time);
        this.drawTape(p);
        if (this.phase === 'reel' && !this.forFruit) this.hits(p, ms);
    }

    show(p, frame, blocking, time) {
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
        p.blocking = blocking;
        if (blocking) this.hold(p, time);
    }

    // Her round, one phase at a time; the frame now.
    step(p, ms) {
        const A = p.meta.anims, leg = this.legs[this.leg], st = leg.stops[this.stop];
        const next = (phase) => { this.phase = phase; this.k = 0; this.f = undefined; };
        const frameAt = (fps, n) => Math.floor(this.k * fps / 1000) % n;
        // A tangerine come to rest near her, her hands free (walking or turning): she turns to it and bends.
        if (this.fruit && (!this.fruit.img?.active || !this.fruit.resting)) this.fruit = null;
        if (this.fruit && (this.phase === 'walk' || this.phase === 'turn')) {
            p.dir = Math.sign(this.fruit.img.x - p.x) || p.dir;
            this.forFruit = true;
            next('fBend');
            return p.meta.stand;
        }
        switch (this.phase) {
            case 'walk': {
                p.dir = leg.dir;
                const to = st ? st.at : leg.end;
                // (She never walks into her standing in her way: she waits, 40 px short; people-rules 19.)
                const s = this.scene, her = s.player, d = this.def, ahead = (her.x - p.x) * p.dir;
                if (here(s, d) && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < 40 && Math.abs(her.body.velocity.x) < 20) {
                    this.k -= ms;
                    return A.walk[0];
                }
                // Her walk: smoothly at her line's speed, her frame by the px walked (`walkSlide` a frame, her planted
                // shoe's), as every walker's.
                const v = this.def.v * 48, go = Math.min(Math.abs(to - p.x), v * ms / 1000);
                p.x += Math.sign(to - p.x) * go;
                this.walked = (this.walked ?? 0) + go;
                const i = Math.floor(this.walked / C.walkSlide) % A.walk.length;
                if (Math.abs(to - p.x) < 0.5) {
                    p.x = to;
                    if (!st) {
                        this.leg = 1 - this.leg;
                        this.stop = 0;
                        next('turn');
                        this.turnTo = this.legs[this.leg].dir;
                    } else {
                        next('turn');
                        this.turnTo = st.face;
                    }
                    return p.meta.stand;
                }
                p.moving = p.dir * 48;
                return A.walk[i];
            }
            case 'turn':
                // A beat standing, turned the new way; at a door, then her bend.
                p.dir = this.turnTo;
                if (this.k < C.turn) return p.meta.stand;
                next(st && p.dir === st.face && (p.x === st.at) ? 'bend' : 'walk');
                return p.meta.stand;
            case 'bend':
            case 'fBend': {
                const i = Math.floor(this.k * C.bendFps / 1000);
                if (i < A.bend.length) return A.bend[i];
                if (this.phase === 'fBend') {
                    // (Picked up meanwhile: up again.)
                    if (!this.fruit) {
                        next('rise');
                        return A.tapeback[0];
                    }
                    // Too near her case to draw the tape over: a step or two back first, bent.
                    const ahead = (this.fruit.img.x - p.x) * p.dir;
                    next(ahead < C.fruitMin ? 'fBack' : 'fRead');
                    if (this.phase === 'fRead') sfx.at(p.x, this.def.y).knock();
                    return A.tapeback[0];
                }
                // The tab on the door's frame: its forward frame's face facing aft from forward of it, the aft one's.
                this.hook = st.door + (p.dir > 0 ? C.tab[0] : C.tab[1]);
                this.start = p.x;
                next('hook');
                sfx.at(p.x, this.def.y).knock();
                return A.tapeback[0];
            }
            case 'hook':
                if (this.k >= C.hook) next('back');
                return A.tapeback[0];
            case 'back': {
                // Bent over the tape, a step back each round of her clip (`backStep`, against the way she faces).
                const i = frameAt(C.backFps, A.tapeback.length);
                if (this.f !== undefined && i !== this.f) p.x += p.dir * C.backStep[this.f];
                this.f = i;
                if (Math.abs(p.x - this.start) >= C.out && i === 0) next('read');
                return A.tapeback[i];
            }
            case 'read':
                if (this.k >= C.read) this.letGo();
                return A.tapeback[0];
            case 'fBack': {
                if (!this.fruit) {
                    next('rise');
                    return A.tapeback[0];
                }
                const i = frameAt(C.backFps, A.tapeback.length);
                if (this.f !== undefined && i !== this.f) p.x += p.dir * C.backStep[this.f];
                this.f = i;
                if (i === 0 && this.f !== undefined && this.k > 100 && (this.fruit.img.x - p.x) * p.dir >= C.fruitMin) {
                    next('fRead');
                    sfx.at(p.x, this.def.y).knock();
                }
                return A.tapeback[i];
            }
            case 'fRead': {
                const t = this.fruit;
                if (!t?.img?.active || !t.resting) {
                    this.fruit = null;
                    next('rise');
                    return A.tapeback[0];
                }
                // Over the fruit, the tab just past its far side.
                this.hook = p.dir > 0 ? Math.round(t.img.x + 4) : Math.round(t.img.x - 4) - 1;
                if (this.k >= C.fruitRead) {
                    t.measured = true;
                    this.fruit = null;
                    this.letGo();
                }
                return A.tapeback[0];
            }
            case 'reel': {
                // The end flies back to her case; then she straightens.
                const e = this.exit(p), to = e.x < (this.hook ?? e.x) ? e.x + 1 : e.x - 2;    // the tab against the case
                if (this.hook === undefined) this.hook = to;
                const left = this.hook - to, go = C.reel * ms / 1000;
                this.endWas = this.hook;
                this.hook = Math.abs(left) <= go ? to : this.hook - Math.sign(left) * go;
                if (this.hook === to) {
                    this.hook = undefined;
                    sfx.at(p.x, this.def.y).clink();
                    next('rise');
                }
                return A.tapeback[0];
            }
            case 'rise': {
                const i = Math.floor(this.k * C.bendFps / 1000);
                if (i < A.bend.length) return A.bend[A.bend.length - 1 - i];
                // On with her round: after a door's measure the next door, or the leg's end (after a tangerine's, the
                // same door still ahead).
                if (this.forFruit) this.forFruit = false;
                else this.stop += 1;
                this.walked = 0;
                this.turnTo = leg.dir;
                next('turn');
                return p.meta.stand;
            }
        }
        return p.meta.stand;
    }

    // The tape from her case to its end, by rule: two rows, the lit edge over the body, a tick every 3 px from the end, a
    // long one every 12; the tab, 2 x 4, steel, at `hook` (its left column) and the next: on a door frame's face (the
    // user's mark, and its mirror on the aft frame), or just past a tangerine's far side.
    drawTape(p) {
        const g = this.tape;
        g.clear();
        if (!['hook', 'back', 'read', 'fRead', 'reel'].includes(this.phase) || this.hook === undefined) return;
        const e = this.exit(p), tab = Math.round(this.hook), y = e.y;
        const west = e.x < tab;                     // her case forward of the tab: the tape runs aft to it
        const near = west ? tab - 1 : tab + 2;      // the tape's last px at the tab
        const a = Math.min(e.x, near), b = Math.max(e.x, near), step = west ? -3 : 3;
        if (b >= a && (west ? e.x <= near : e.x >= near)) {
            g.fillStyle(LIT, 1).fillRect(a, y, b - a + 1, 1);
            g.fillStyle(BODY, 1).fillRect(a, y + 1, b - a + 1, 1);
            g.fillStyle(TICK, 1);
            for (let k = 1, x = near + step; west ? x >= e.x : x <= e.x; k++, x += step) g.fillRect(x, y, 1, k % 4 === 0 ? 2 : 1);
        }
        g.fillStyle(STEEL, 1).fillRect(tab, y - 1, 2, 4);
        g.fillStyle(STEEL_LIT, 1).fillRect(west ? tab + 1 : tab, y - 1, 1, 4);
        g.fillStyle(STEEL_DARK, 1).fillRect(west ? tab : tab + 1, y + 2, 1, 1);
    }

    // The end flying back: whoever it crosses on her floor, under its height, is hit (a hop clears it).
    hits(p, ms) {
        const s = this.scene, her = s.player, d = this.def;
        if (s.mode !== 'play' || s.route !== 'inside' || this.endWas === undefined || this.hook === undefined) return;
        if (Math.abs(her.y - d.y) >= 60 || her.y < d.y - C.exit[1] - 2) return;
        const a = Math.min(this.endWas, this.hook), b = Math.max(this.endWas, this.hook), half = PLAYER.bodyWidth / 2;
        if (b < her.x - half || a > her.x + half) return;
        if (this.scene.time.now < (this.hitAgain ?? 0)) return;
        this.hitAgain = this.scene.time.now + 1500;
        const dir = Math.sign(this.hook - this.endWas) || 1;
        if (this.world.carry) return this.world.carryBox.spill(this.hook, false, 'tape');
        if (s.lungeSafe()) return this.world.lunged('tape', this.hook);
        s.scareContact(this.hook - dir * 4, 'tape', { vx: dir * C.reel, dir });
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, phase: this.phase, leg: this.leg, stop: this.stop, blocking: !!p.blocking, aside: !!p.aside,
                 hook: this.hook ?? null, exit: this.exit(p), frame: p.sprite.frame.name, looking: this.scene.time.now < (this.lookUntil ?? 0) };
    }
}
