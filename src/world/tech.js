// Deck 6's Internet Cafe's technician (part 11's third round, row 83; the user, 2026-12-03): Crew IT in a white shirt
// and a lanyard ("Crew IT, shirt and lanyard"), seated in his rolling office chair the whole time. His round on one
// clock: he types at his desk (the forward station); swivels away from it, his hands down to his knees, through his back
// to us; pushes off with his feet and glides back first ("He is always rolling with his back forward, by pushing out
// with his legs. The roll is fast") to the printer's desk (the fourth station); lets his feet down; swivels to face it,
// his hands on his knees; sits a moment ("Let him just sit there for a moment, and then roll back"); pushes off the
// other way and glides back first to a little past his spot (his knees clear of his desk); his feet down, his hands up to
// the keys; in; types. At a desk he is behind its near part: his own desk's (`cafe-desk-under`, as the surfer's), the
// whole printer desk ("His entire sprite is obscured by the table, whenever the table is visible"); rolling he is drawn
// over the other stations. At his stops he is washed as the props there and she passes him; rolling he is in her way,
// as the housekeeper (`techroll`: by his motion, the spin, the shove, the bounce); a hop clears him (`TECH.over`). A
// tangerine rolls by him ("Nothing").
//
// His frames (assets/source/people/technician/, one canvas 80 x 64, the chair's middle at x 42: the sprite stands 2 px
// forward of the chair) are never mirrored: each way he faces is its own picture. Population: `TECHS`.

import { PLAYER, TECH as T } from '../config.js';

const CHAIR = 2;            // (his cell's middle is 2 px forward of the chair's)

export class TechRound {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { desk, printer: the chair's middle at each (px), y }
        this.at = D.decor + 0.12;   // (at a desk: behind its near part, as the surfer)
        this.roll = D.decor + 0.13; // (rolling: over the other stations and their near parts)
        this.p = world.people.add({ id: `${def.id}_1`, who: 'technician', x: def.desk - CHAIR, y: def.y, route: 'inside', face: 1,
                                    owned: true, layer: 'back' });
        // The desks' near parts drawn again over him (at the printer's the whole desk).
        this.covers = [s.add.image(def.desk + 26, def.y, 'shipart', 'cafe-desk-under-w20'),
                       s.add.image(def.printer + 26, def.y, 'shipart', 'cafe-desk-bare-w20')]
            .map(o => o.setOrigin(0.5, 1).setDepth(D.decor + 0.125));
        world.add(this.covers);
        this.legs = this.plan();
        this.round = this.legs.reduce((t, l) => t + l.s, 0);
    }

    // How far a glide of `L` px has gone `t` s in: `speed` px a second, easing to a stop over its last `ease` s.
    static glideTime(L) {
        return (L - T.speed * T.ease / 2) / T.speed + T.ease;
    }

    static glided(L, t) {
        const tc = (L - T.speed * T.ease / 2) / T.speed;
        if (t <= tc) return T.speed * t;
        const r = Math.min(T.ease, t - tc);
        return T.speed * tc + T.speed * r - T.speed * r * r / (2 * T.ease);
    }

    // His round's legs: each { what, s } and what it shows (`at(t)`: clip, frame, the chair's x, depth, in her way,
    // which way he moves).
    plan() {
        const d = this.def, dx = T.dx, n5 = dx.length - 1;
        const past = d.desk - T.past;
        const out = d.printer - d.desk - dx[n5], back = d.printer - dx[n5] - past;
        const frames = (fps, n) => n / fps;
        return [
            { what: 'type', s: T.type, at: t => ['type', Math.floor(t * T.typeFps) % 4, d.desk, this.at, false, 0] },
            { what: 'turn', s: frames(T.turnFps, 13), at: t => ['turn', Math.min(12, Math.floor(t * T.turnFps)), d.desk, this.at, false, 0] },
            { what: 'push', s: frames(T.pushFps, n5), at: t => { const k = Math.min(n5, 1 + Math.floor(t * T.pushFps));
                return ['push', k, d.desk + dx[k], this.roll, true, 1]; } },
            { what: 'glide', s: TechRound.glideTime(out), at: t => ['push', 6, d.desk + dx[n5] + TechRound.glided(out, t), this.roll, true, 1] },
            { what: 'feet', s: frames(T.feetFps, 6), at: t => ['push', Math.max(0, 5 - Math.floor(t * T.feetFps)), d.printer, this.roll, false, 0] },
            { what: 'turnk', s: frames(T.turnFps, 13), at: t => ['turnk', Math.min(12, Math.floor(t * T.turnFps)), d.printer, this.at, false, 0] },
            { what: 'sit', s: T.sit, at: () => ['turnk', 12, d.printer, this.at, false, 0] },
            { what: 'pushBack', s: frames(T.pushFps, n5), at: t => { const k = Math.min(n5, 1 + Math.floor(t * T.pushFps));
                return ['push-aft', k, d.printer - dx[k], this.at, true, -1]; } },
            // (Behind the printer's desk until his legs are out from under it, 24 px on; then over the stations.)
            { what: 'glideBack', s: TechRound.glideTime(back), at: t => { const x = d.printer - dx[n5] - TechRound.glided(back, t);
                return ['push-aft', 6, x, x > d.printer - 24 ? this.at : this.roll, true, -1]; } },
            { what: 'feetBack', s: frames(T.feetFps, 6), at: t => ['push-aft', Math.max(0, 5 - Math.floor(t * T.feetFps)), past, this.roll, false, 0] },
            { what: 'lift', s: frames(T.liftFps, 5), at: t => ['lift', Math.min(4, Math.floor(t * T.liftFps)), past, this.roll, false, 0] },
            { what: 'in', s: T.slide, at: t => ['type', 0, past + (d.desk - past) * Math.min(1, t / T.slide), this.at, false, 0] },
        ];
    }

    where(time) {
        let t = ((time / 1000 + (this.def.offset ?? 0)) % this.round + this.round) % this.round;
        for (const l of this.legs) {
            if (t < l.s) return [l, t];
            t -= l.s;
        }
        return [this.legs[0], 0];
    }

    // (Rolling, just ahead of a ride going `dir` at x: it ends there, `Trays.ride`.)
    inPath(x, dir, y) {
        const q = this.p;
        return !!q?.blocking && y === this.def.y && (q.x - x) * dir > 0 && Math.abs(q.x - x) < 30;
    }

    update(dt, time) {
        const s = this.scene, d = this.def, her = s.player, q = this.p, P = this.world.people;
        if (!q) return;
        const [l, t] = this.where(time);
        const [clip, k, cx, depth, block, way] = l.at(t);
        const fs = q.meta.anims[clip];
        q.sprite.anims.stop();
        q.sprite.setFrame(fs[Math.max(0, Math.min(fs.length - 1, k))]);
        q.sprite.setDepth(depth);
        q.x = cx - CHAIR;
        q.dir = 1;
        q.cx = cx;
        q.moving = block ? way * T.speed : 0;
        q.blocking = block;
        q.leg = l.what;
        P.place(q);
        if (!block || s.mode !== 'play' || s.route !== 'inside' || Math.abs(her.y - d.y) > 60) return;
        // Rolling in her way: over him a hop clears him (`over`); else run into, as the housekeeper, by his motion.
        if (Math.abs(her.x - cx) >= PLAYER.bodyWidth / 2 + T.reach || her.y <= d.y - T.over || time < (this.hitAt ?? 0)) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(cx, false, 'techroll');
        s.scareContact(cx, 'techroll', { vx: q.moving, dir: way, ride: { person: q } });
    }
}
