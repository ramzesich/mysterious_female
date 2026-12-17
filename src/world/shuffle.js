// Deck 12's shuffleboard (54, the user, 2026-12-17): the old man and the lady (`amb_shuffle_a`, `amb_shuffle_b`) push one disc to and fro along the lane on a steady rhythm of their own (`SHUFFLE`), whoever
// is about: each in turn takes aim, lunges, the disc slides to the other's cue, and they come up again. **It meets her as it slides, running or standing**: at her front she trips forward over it (25a, the gym
// ball's), from behind it takes her feet away (1); hopped, dashed by or lying still, nothing; they never look up. A tangerine in the disc's way is knocked on ahead of it and rolls off past the far player's feet, hers to pick up
// there: the players have no part in it, and there is never but the one disc. He has his own clip, its first frames there and back; she her own sheet (tools/build_shuffle.py).
// Both washed 12%, as the court's players beside them (0.6 of the deck's 20%; the user).

import { LOOSE, SHUFFLE } from '../config.js';
import { sfx } from '../sfx.js';

const C = SHUFFLE;

export class Shuffleboard {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { a, b: the two players' x, y }
        this.meta = s.cache.json.get('shuffle-meta');
        this.sides = [
            { x: def.a, dir: 1, head: C.man.head, ms: C.man.ms, slideS: C.man.slideS },
            { x: def.b, dir: -1, head: this.meta.head, ms: C.lady.ms, slideS: C.lady.slideS }];
        // (Where the disc lies at each one's cue.)
        for (const e of this.sides) e.rest = e.x + e.dir * (e.head[0] + C.touch);
        this.turn = 0;
        this.t = 0;                     // ms into the turn
        this.x = this.sides[0].rest;    // the disc's middle
        this.v = 0;                     // its px/s now
        this.disc = s.add.image(this.x, def.y, 'shuffle-disc').setOrigin(0.5, 1).setDepth(s.DEPTH.props + 0.06);
        world.add([this.disc]);
    }

    // [Where the disc is, its px/s] `t` ms into a turn: at the cue while its player aims, before the cue's head through the push, then sliding on, slower and slower, to the other's cue.
    place(e, t) {
        const n = e.head.length, u = t - C.aimMs, push = (n - 1) * e.ms, to = this.sides[1 - this.turn].rest;
        if (u < 0) return [e.rest, 0];
        // (With the cue's head, a frame at a time; its speed the whole push's.)
        if (u < push) return [e.x + e.dir * (e.head[Math.floor(u / e.ms)] + C.touch), e.dir * (e.head[n - 1] - e.head[0]) / push * 1000];
        const from = e.x + e.dir * (e.head[n - 1] + C.touch), k = Math.min(1, (u - push) / 1000 / e.slideS);
        return [from + (to - from) * k * (2 - k), 2 * (to - from) / e.slideS * (1 - k)];
    }

    update(dt) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people.byId, man = P.amb_shuffle_a, lady = P.amb_shuffle_b;
        if (!man?.on || !lady?.on || !(dt > 0)) return;
        if (Math.abs(her.x - (d.a + d.b) / 2) > C.near || Math.abs(her.y - d.y) > 300) return;
        for (const p of [man, lady]) if (p.state !== 'acting') { p.state = 'acting'; p.owned = true; p.washBy = 0.6; p.sprite.anims.stop(); }
        const e = this.sides[this.turn], n = e.head.length, push = C.aimMs + (n - 1) * e.ms, was = this.t;
        this.t += dt * 1000;
        const passed = at => was < at && this.t >= at;
        if (passed(C.aimMs)) sfx.at(this.x, d.y).discPush();
        if (passed(push)) sfx.at(this.x, d.y).discSlide(e.slideS);
        [this.x, this.v] = this.place(e, this.t);
        this.disc.x = Math.round(this.x);
        // The lunge: there with the push, held a moment, and up again, the same frames back.
        const up = this.t - push - C.holdMs, k = this.t < C.aimMs ? 0 : up < 0 ? Math.min(n - 1, Math.floor((this.t - C.aimMs) / e.ms)) : Math.max(0, n - 2 - Math.floor(up / C.backMs));
        const frame = this.turn ? [0, k] : [k, 0], [w, h] = this.meta.cell;
        man.sprite.setFrame(man.meta.anims.push[frame[0]]);
        lady.sprite.setTexture('shuffle', frame[1]).setFlipX(true).setOrigin((w - this.meta.mid) / w, this.meta.line / h);
        this.knock(e.dir);
        this.trip();
        // The disc at the other's cue: their turn.
        if (this.t >= push + e.slideS * 1000) {
            this.turn = 1 - this.turn;
            this.t = 0;
            this.v = 0;
        }
    }

    // A tangerine on the deck in its way: knocked on ahead, as hard as takes it rolling past the far player's feet, clear of the game.
    knock(dir) {
        const s = this.scene, speed = Math.abs(this.v);
        if (speed < C.live) return;
        for (const t of s.loose.all) {
            const img = t.img, ahead = (img.x - this.x) * dir;
            if (t.route !== 'inside' || t.floating || Math.abs(img.y + 3 - this.def.y) > 4 || ahead < -2 || ahead > C.apart) continue;
            if (!t.resting && img.body.velocity.x * dir > speed) continue;
            if (t.resting) {
                t.resting = false;
                t.still = 0;
                img.enableBody(true, img.x, img.y, true, true);
            }
            const far = (this.sides[1 - this.turn].x + dir * C.past - img.x) * dir;
            img.body.setVelocity(dir * Math.max(speed + 20, Math.sqrt(2 * LOOSE.rollDecel * Math.max(0, far))), 0);
            sfx.at(this.x, this.def.y).discClack();
        }
    }

    // Against her feet as it slides, whether she runs or stands (the user: "If she is standing there and is hit by the puck, the same gag should play").
    trip() {
        const s = this.scene, her = s.player, v = her.body.velocity.x;
        const onFloor = her.body.blocked.down || her.body.touching.down;
        if (Math.abs(this.v) < C.live || Math.abs(her.x - this.x) > C.reach) return;
        if (s.mode !== 'play' || s.route !== 'inside' || !onFloor || Math.abs(her.y - this.def.y) > 3 || s.isSafe()) return;
        // (The side it comes from, however near her middle it is by now: hers, as she runs up to it or it to her.)
        const way = her.flipX ? -1 : 1, front = Math.sign(v - this.v) === way;
        if (this.world.carry) this.world.carryBox.spill(her.x + (front ? -way : way) * 10, false, 'disc');
        else if (s.lungeSafe()) this.world.lunged('disc', this.x);
        else {
            sfx.slip();
            s.scareContact(her.x + (front ? way : -way) * 10, 'disc');
        }
    }

    state() {
        return { turn: this.turn, t: Math.round(this.t), x: Math.round(this.x), v: Math.round(this.v), rest: this.sides.map(e => e.rest) };
    }
}
