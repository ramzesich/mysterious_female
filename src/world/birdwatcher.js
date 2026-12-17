// Deck 12's birdwatcher on the sun deck (part 11's deck 12, 69; the user, 2026-12-17: an old gentleman, 12AA; "Follow the real gull"). He walks under
// the pool's gull (`gull_pool`, src/world/hazards.js) with his binoculars up, not looking where he goes: in her way, a passenger as any (10f; a hop
// clears him). At each end of his stretch he stands at the rail, his back to us, out of her way, until the gull is on its way back (`BIRD.lead` px short of
// its round's middle). Her cry or her dash past him: the binoculars down from the sky, he looks after her (`level`). A tangerine: he holds it up
// on his palm (`offer`), the gull comes down for it and is off with it, he is delighted (`joy`). Out of her way through both. With the wedding cake he
// carries on as ever (the user's A). A `QUEUES` line of one (tools/population.py `haz_bird_12`, `bird`); his pictures:
// assets/source/people/birdwatcher-raw/.

import { Queue } from './hazards.js';
import { BIRD as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

export class Birdwatcher extends Queue {
    constructor(world, def) {
        super(world, def);
        this.stage = 'rail';            // 'rail', 'walk', 'look', 'offer', 'joy'
        this.way = 1;                   // (the way of his next walk)
        this.t0 = world.scene.time.now;
        this.walked = 0;
        const p = this.people[0];
        p.x = def.x0;
        this.show(p, 'back');
    }

    get gulls() { return this.world.foodGulls?.gull_pool; }

    show(p, clip, i = 0) {
        p.sprite.anims.stop();
        p.sprite.setFrame(clip === 'back' ? p.meta.back : clip === 'stand' ? p.meta.stand : p.meta.anims[clip][i]);
        this.world.people.place(p);
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
    }

    // The gull he follows: where its round has it and the way it flies (its round's, also while it is down for something: his pace is never upset).
    gull(time) {
        const g = this.gulls, h = g.home(g.birds[0], time);
        return { past: (h.x - g.def.x) * this.way, with: h.dir * this.way > 0 };
    }

    browse(dt, time) {
        const s = this.scene, her = s.player, p = this.people[0], d = this.def;
        if (this.last && time - this.last > 400) {
            this.t0 += time - this.last;
            this.watch = null;
        }
        this.last = time;
        p.moving = 0;
        const t = time - this.t0;
        // (Her cry: he looks once she is by him, the way she goes; she never came by, at her.)
        if (this.watch && ['rail', 'walk'].includes(this.stage)) {
            const by = (her.x - p.x) * this.watch.dir > -C.by;
            if (by || time > this.watch.until) {
                p.dir = by ? this.watch.dir : Math.sign(her.x - p.x) || this.way;
                this.watch = null;
                this.go('look', time);
            }
        }
        if (this.stage === 'walk' && time < (this.bouncedAt ?? 0) && s.mode !== 'play') {
            // (She has just bounced off him: he stands where he is while she is down.)
            this.show(p, 'stand');
        } else if (this.stage === 'walk') {
            const to = this.way, end = to > 0 ? d.x1 : d.x0, step = d.v * 48 * dt, ahead = (her.x - p.x) * to;
            const met = s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < C.near && Math.abs(her.body.velocity.x) < 20;
            if (met || (end - p.x) * to <= step) {
                // (His stretch's end; or she stands in his way: to the rail there, and back with the gull.)
                if (!met) p.x = end;
                this.way = -to;
                this.go('rail', time);
            } else {
                p.x += to * step;
                p.dir = to;
                p.moving = to * d.v * 48;
                this.walked += step;
                const W = p.meta.anims.walk;
                this.show(p, 'walk', Math.floor(this.walked / C.stride) % W.length);
            }
        } else if (this.stage === 'look') {
            const n = p.meta.anims.level.length, down = n * 1000 / C.lookFps, i = t < down ? Math.floor(t * C.lookFps / 1000)
                : t < down + C.lookMs ? n - 1 : n - 1 - Math.floor((t - down - C.lookMs) * C.lookFps / 1000);
            if (i >= 0) this.show(p, 'level', Math.min(n - 1, i));
            else this.go(this.after ?? 'walk', time);
        } else if (this.stage === 'offer') this.offering(p, time, t);
        else if (this.stage === 'joy') {
            const n = p.meta.anims.joy.length, i = Math.floor((t - C.pause) * C.joyFps / 1000);
            if (i < 0) this.show(p, 'offer', p.meta.anims.offer.length - 1);
            else if (i < n) this.show(p, 'joy', i);
            else this.go('walk', time);
        }
        if (this.stage === 'rail') {
            p.dir = 1;
            this.show(p, 'back');
            const g = this.gull(time);
            if (t > C.railMs && g.with && g.past > -C.lead) this.go('walk', time);
        }
        p.blocking = this.stage === 'walk' && time >= (this.criedUntil ?? 0);
        if (p.blocking) this.hold(p, time);
    }

    // His palm, from where he stands and the way he faces.
    palm(p) { return { x: p.x + p.dir * C.palm[0], y: this.def.y - C.palm[1] }; }

    // The tangerine to his palm as his hand goes up; there until the gull has come for it.
    offering(p, time, t) {
        const A = p.meta.anims.offer, to = this.palm(p), f = this.fruit;
        this.show(p, 'offer', Math.min(A.length - 1, Math.floor(t * C.offerFps / 1000)));
        const k = Math.min(1, t / C.flyMs);
        if (f.img) f.img.setPosition(f.x + (to.x - f.x) * k, f.y + (to.y - f.y) * k - C.rise * 4 * k * (1 - k));
        if (k === 1 && !f.held) {
            f.held = true;
            sfx.at(p.x, this.def.y).take();
        }
        if (t < C.callMs || f.called) return;
        const g = this.gulls;
        f.called = g.grab(f.img, 'tangerine', g.def.y, C.reach, { up: g.def.y - to.y + C.over, asked: true, took: () => {
            f.img.destroy();
            f.img = null;
            this.go('joy', this.scene.time.now);
        } });
    }

    // A tangerine that reaches him, thrown or at his feet (the user: "Offers it to the gull").
    offered(t) {
        const s = this.scene, p = this.people[0], d = this.def;
        if (this.gone || !p.on || !['walk', 'rail', 'look'].includes(this.stage) || t.route !== 'inside' || !nearHim(s, d)) return false;
        if (!s.loose.near(t, p.x, d.y - 29, 11, 31, 'inside')) return false;
        const img = s.loose.claim(t);
        img.setDepth(p.sprite.depth + 0.01);
        this.fruit = { img, x: img.x, y: img.y };
        if (this.stage !== 'look') p.dir = this.way;
        this.watch = null;
        this.go('offer', s.time.now);
        return true;
    }

    // Her cry, with her dash or with a load ("Excuse me!"): out of her way a while, and he looks after her.
    heard() {
        const s = this.scene, time = s.time.now, p = this.people[0];
        if (!p.on || !this.world.hears(p.x, this.def.y)) return;
        this.criedUntil = time + CRY.startleMs;
        if (!['walk', 'rail'].includes(this.stage) || this.watch) return;
        const her = s.player, load = !!this.world.carry;
        this.after = this.stage;
        this.watch = { dir: load ? Math.sign(her.x - p.x) || 1 : her.flipX ? -1 : 1, until: time + C.wait };
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, way: this.way, stage: this.stage, blocking: !!p.blocking, on: p.on, frame: p.sprite.frame.name,
                 fruit: !!this.fruit?.img, called: !!this.fruit?.called };
    }
}

const nearHim = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;
