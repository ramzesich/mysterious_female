// The old couple twisting at Bliss (deck 6, between its speakers, where the DJ's fog machine was; the user, 2026-12-15: "Let's
// remove the fog machine and place something different there, maybe a dancing old couple"; the twist, dressed for the 60s).
// One picture of the two (the people's `twist`: assets/source/people/twist-raw/). Round and round by one clock: they twist
// standing (`TWIST.up` s), twist their way down, twist low (`low` rounds of its clip), and back up. Standing they are too tall
// to hop, by rule (her best jump misses their heads by 5 px, measured); from low she hops them: cleared once her feet are over
// what is drawn of them, `forgive` px less. Run or jumped into at any time, the passenger's bounce (10f). Her dash passes and
// they dance on, never noticing. With a load near or after her "Excuse me!" she is let through, they dancing on. A tangerine
// they do not want: it bounces off them and lies where it lands (the user: "They don't want it", an exception to
// docs/people-rules.md's rule 1).

import { Queue } from './hazards.js';
import { TWIST as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const here = (s, d) => s.route === 'inside' && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;

export class Twist extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.k = 0;
        if (!p) return;
        p.x = (def.x0 + def.x1) / 2;
        world.people.place(p);
        // One round: [frame, ms, the phase, how high they are drawn].
        const A = p.meta.anims, round = [];
        for (let i = 0; i < C.up; i++) for (const f of A.twist) round.push([f, 1000 / C.fps, 'up', 99]);
        A.down.forEach((f, i) => round.push([f, C.downMs, 'down', C.high[i]]));
        for (let i = 0; i < C.low; i++) for (const f of A.low) round.push([f, 1000 / C.lowFps, 'low', C.lowHigh]);
        [...A.down].reverse().forEach((f, i) => round.push([f, C.downMs, 'rise', C.high[A.down.length - 1 - i]]));
        this.round = round;
        this.length = round.reduce((n, r) => n + r[1], 0);
    }

    now() {
        let k = this.k % this.length;
        for (const r of this.round) {
            if (k < r[1]) return r;
            k -= r[1];
        }
        return this.round[0];
    }

    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0]?.x ?? this.def.x0, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    dashed() {}

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.people[0];
        if (!p || !nearby(s, d)) return;
        if (s.mode !== 'play' || s.route !== 'inside' || s.viewing) this.graceUntil = time + 1000;
        this.k += dt * 1000;
        const [frame, , phase, high] = this.now();
        this.phase = phase;
        this.high = high;
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        p.moving = 0;
        this.world.people.place(p);
        p.aside = (!!this.world.carry && here(s, d) && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < 62) || time < (this.criedUntil ?? 0);
        p.blocking = !p.aside;
        if (p.blocking) this.hold(p, time);
    }

    // In her way: on the floor their two sides; in the air only her middle over their heads, and only under what is drawn.
    hold(p, time) {
        const s = this.scene, her = s.player, d = this.def;
        if (!here(s, d) || s.endThrow) return;
        const dx = her.x - p.x, reach = s.grounded ? PLAYER.bodyWidth / 2 + C.reach : C.heads, up = d.y - her.y;
        if (Math.abs(dx) >= reach || up >= this.high - C.forgive || up < -60) return;
        if (s.lungeSafe()) return;
        const toward = her.body.velocity.x * -dx > 0 && Math.abs(her.body.velocity.x) > 20;
        if ((toward || !s.grounded) && time > (this.graceUntil ?? 0) && time > (this.bouncedAt ?? 0)) {
            this.bouncedAt = time + 1500;
            if (this.bump(p)) return;
        }
        const side = dx === 0 ? (her.flipX ? 1 : -1) : Math.sign(dx), to = p.x + side * (PLAYER.bodyWidth / 2 + C.reach);
        her.body.x += to - her.x;
        her.x = to;
        if (her.body.velocity.x * side < 0) her.body.velocity.x = 0;
    }

    // A tangerine that comes at either of them bounces off, back the way it came, and lies where it lands.
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0], v = t.img.body?.velocity;
        if (!p || !v || !nearby(s, d) || t.route !== 'inside' || t.resting || t.offTwist) return false;
        const dx = t.img.x - p.x, up = d.y - t.img.y;
        if (Math.abs(dx) > C.off || up < 4 || up > Math.min(this.high ?? 62, 62) || v.x * -dx <= 0) return false;
        t.offTwist = true;
        t.img.body.setVelocity(-v.x * C.offV, v.y);
        sfx.at(t.img.x, t.img.y).thump?.();
        return false;
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, phase: this.phase, high: this.high, blocking: !!p.blocking, aside: !!p.aside, frame: p.sprite.frame.name };
    }
}
