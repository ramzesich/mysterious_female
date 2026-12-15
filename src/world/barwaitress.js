// The Sports Bar's waitress while it is closed (deck 11, row 67; the user, 2026-12-15: 11BY, 11CG, 11CM): in a referee's shirt, she gets it ready, four clean mugs
// in a column from the crate by the big screen to the counter, her hands empty on the way back. A `QUEUES` line of one (tools/population.py `haz_barwaitress_11`,
// `barwaitress`): at the crate and at the counter her back is to us and Bumbusik passes; walking she bounces her (the line's own 10f); a load turns her back.
// **The dash** ("On dash let her look back (if we ran towards her, otherwise irrelevant), the cups wobble a little bit, and then she resumes her walk. If she isn't
// carrying anything she just looks back (if relevant)"): through her from the front she stops and looks back after her, from behind the mugs alone wobble.
// **A tangerine**: she stops it with her foot and passes it back along the floor, the mugs wobbling; out of Bumbusik's way meanwhile. Gone as the bar opens: she
// is behind its counter then (src/world/sportsbar.js). Every frame set from one clock. Her pictures: assets/source/people/barwaitress-raw/.

import { Queue } from './hazards.js';
import { BARWAITRESS as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

const M = 48;                   // px a metre

export class BarWaitress extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.mugs = false;
        this.goal = 1;              // where she makes for or is: 0 the counter, 1 the crate
        this.stage = 'hands';       // 'hands' (at a stop), 'walk'
        this.t0 = world.scene.time.now;
        this.walked = 0;
        this.act = null;            // { kind: 'look', 'wobble' or 'kick', t0, clip, img, ... }
        this.waitUntil = 0;
        this.letBe = 0;
        this.struck = 0;
        p.x = def.x1;
        world.people.place(p);
    }

    set(frame, dir) {
        const p = this.people[0];
        if (dir) p.dir = dir;
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
    }

    browse(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.people[0], A = p.meta.anims;
        // (Away from her the clock stood still: on from where she was.)
        if (this.last && time - this.last > 400) {
            this.t0 += time - this.last;
            if (this.act) this.act.t0 += time - this.last;
        }
        this.last = time;
        p.moving = 0;
        // Bumbusik on the floor: she stands till she is gone.
        if (this.struck) {
            if (!s.gagPending && !s.scareFrom && time - this.struck > 300) this.struck = 0;
            p.blocking = true;
            return this.set(this.mugs ? A.lookmugs[0] : p.meta.stand);
        }
        if (this.act) return this.acting(p, A, time);
        const level = s.route === 'inside' && Math.abs(her.y - d.y) < 60;
        if (this.stage === 'hands') {
            const k = Math.floor((time - this.t0) * C.handsFps / 1000);
            p.blocking = false;
            if (k < A.counter.length) return this.set(A.counter[k], 1);
            this.mugs = this.goal === 1;
            this.goal = 1 - this.goal;
            this.stage = 'walk';
            this.walked = 0;
        }
        p.aside = (!!this.world.carry && level && Math.abs(her.x - p.x) < 62) || time < (this.criedUntil ?? 0);
        if (p.aside) {
            p.blocking = false;
            return this.set(p.meta.back);
        }
        const goal = this.goal ? d.x1 : d.x0, to = Math.sign(goal - p.x) || 1, ahead = (her.x - p.x) * to, step = p.v * M * dt;
        let walking = time >= this.waitUntil;
        if (walking && level && ahead > 0 && ahead < C.stands && Math.abs(her.body.velocity.x) < 20) {
            // (Never into her standing there: a moment, and back the other way.)
            this.goal = 1 - this.goal;
            this.waitUntil = time + Phaser.Math.Between(...C.waitMs);
            walking = false;
        }
        if (walking) {
            if (Math.abs(goal - p.x) <= step) {
                p.x = goal;
                this.stage = 'hands';
                this.t0 = time;
                p.blocking = false;
                return this.set(A.counter[0], 1);
            }
            p.x += to * step;
            this.walked += step;
            p.moving = to * p.v * M;
            const W = this.mugs ? A.walkmugs : A.walk;
            this.set(W[Math.floor(this.walked / C.stride) % W.length], to);
        } else this.set(this.mugs ? A.lookmugs[0] : p.meta.stand);
        p.blocking = true;
        this.hold(p, time);
    }

    start(kind, clip, time, more = {}) {
        this.act = { kind, clip, t0: time, k: -1, ...more };
        this.people[0].blocking = false;
    }

    acting(p, A, time) {
        const a = this.act, F = A[a.clip], k = Math.floor((time - a.t0) * (a.kind === 'kick' ? C.kickFps : C.lookFps) / 1000), d = this.def;
        p.blocking = false;
        if (k >= F.length) {
            this.act = null;
            return this.set(this.mugs ? A.lookmugs[0] : p.meta.stand);
        }
        if (a.kind !== 'kick' && this.mugs && a.k < C.clinkAt && k >= C.clinkAt) sfx.at(p.x, d.y).clink();
        if (a.kind === 'kick') this.ball(p, a, k, time);
        a.k = k;
        this.set(F[k]);
    }

    // The tangerine in her kick: down to the floor ahead of her foot by the time it comes down on it, there until she swings, then the game's own again, off
    // along the floor the way it came.
    ball(p, a, k, time) {
        if (!a.img) return;
        const s = this.scene, d = this.def, x = p.x + p.dir * a.foot, y = d.y - 3;
        if (k >= C.kickAt) {
            const t = s.loose.make({ x, y: y - 2, route: d.route ?? 'inside', found: a.found }, false);
            t.img.body.setVelocity(p.dir * C.kickV[0], C.kickV[1]);
            t.thrown = true;
            a.img.destroy();
            a.img = null;
            this.letBe = time + C.letBe;
            sfx.at(p.x, d.y).bounce();
            if (this.mugs) sfx.at(p.x, d.y).clink();
            return;
        }
        const u = Math.min(1, (time - a.t0) * C.kickFps / 1000 / C.trap);
        a.img.setPosition(Math.round(a.x + (x - a.x) * u), Math.round(a.y + (y - a.y) * Math.min(1, u * u * 1.6))).setDepth(p.sprite.depth - 0.01);
    }

    // At a stop, her back to us, it rolls by her (or lies there till she comes off it and finds it at her feet).
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0], time = s.time.now, route = d.route ?? 'inside';
        if (this.gone || !p.on || this.act || this.struck || this.stage !== 'walk' || p.aside || time < this.letBe || t.route !== route) return false;
        if (!s.loose.near(t, p.x, d.y - 29, 18, 33, route)) return false;
        p.dir = Math.sign(t.img.x - p.x) || p.dir;
        const found = t.found, img = s.loose.claim(t);
        this.start('kick', this.mugs ? 'kickmugs' : 'kick', time, { img, found, x: img.x, y: img.y, foot: this.mugs ? C.foot.mugs : C.foot.free });
        return true;
    }

    dashed(p, time) {
        // (One answer a dash: through her from behind, Bumbusik is in front of her a moment later.)
        const again = time - (this.dashAt ?? -1000) < 400;
        this.dashAt = time;
        if (this.act || again) return;
        const front = (this.scene.player.x - p.x) * p.dir >= 0;
        if (front) this.start('look', this.mugs ? 'lookmugs' : 'look', time);
        else if (this.mugs) this.start('wobble', 'wobble', time);
    }

    // Her cry: only "Excuse me!" with a load turns her back; her D with her hands free is her dash (`dashed`).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    bump(p) {
        const hit = super.bump(p);
        if (hit) this.struck = this.scene.time.now;
        return hit;
    }

    // (For the tests.)
    state() {
        const p = this.people[0], a = this.act;
        return { x: p.x, dir: p.dir, mugs: this.mugs, goal: this.goal, stage: this.stage, act: a && { kind: a.kind, k: a.k, ball: a.img ? [a.img.x, a.img.y] : null }, blocking: !!p.blocking,
                 frame: Number(p.sprite.frame.name), visible: p.sprite.visible, struck: !!this.struck, gone: !!this.gone };
    }
}
