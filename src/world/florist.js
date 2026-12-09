// The florist of deck 7's forward lobby (deck 7's play-test, 3, GF; the user, 2026-12-07): **she cannot decide which of her two
// urns the bouquet belongs in.** She carries it from one to the other, so big that it hides her face and the way ahead; at
// each she sets it in, primps it, her hands on her hips, shakes her head, and takes it to the other. A `QUEUES` line of one
// (tools/population.py `haz_florist_7`, `florist`; her stops `stop` px short of the urns' middles). Walking she is in Bumbusik's
// way, too tall to hop; at an urn, her back to us, she is passable and **washed with her bouquet, "per our usual rule"** (the user).
// Run into head on (39): the bounce, the bouquet up out of her arms and down on Bumbusik's head, its stems and bow up, till her
// checkpoint, the florist's hands over her face; at her back (39b) the bounce alone. A tangerine: her hands full, she turns
// her back. Gone with the catch, the bouquet left in the forward urn. Her pictures: tools/build_florist.py.

import { Queue } from './hazards.js';
import { FLORIST as C, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const M = 48;                   // px a metre

// From a to b by k (0 to 1), up to `top` (the y of its highest) on the way, as a thing thrown.
function arc(a, b, top, k) {
    const up = Math.sqrt(Math.max(0, a.y - top)), down = Math.sqrt(Math.max(0, b.y - top)), u = k * (up + down) - up;
    return { x: a.x + (b.x - a.x) * k, y: top + u * u };
}

export class Florist extends Queue {
    constructor(world, def) {
        super(world, def);
        const s = world.scene, D = s.DEPTH, y = def.y, p = this.people[0];
        this.urns = [def.x0 - def.stop, def.x1 + def.stop];
        this.inUrn = s.add.image(0, y - C.rim, 'florist-bouquet').setOrigin(0.5, 0).setDepth(D.decor + 0.1).setVisible(false);
        const urns = this.urns.map(x => s.add.image(x, y, 'florist-urn').setOrigin(0.5, 1).setDepth(D.decor + 0.11));
        world.add([this.inUrn, ...urns]);
        // (A picture of hers for her wash, src/highlight.js's `restPeople`: the bouquet in the urn is washed as she is.)
        p.serveSprite = this.inUrn;
        this.at = 0;                // the urn she makes for or is at: 0 forward, 1 aft
        this.stage = 'walk';        // 'walk', 'set' (at the urn with it), 'fuss' (it is in the urn), 'take'
        this.nextAt = 0;
        // (In front of the lift's frame, as the wedding guests there.)
        p.depth0 = D.props + 0.15;
        p.sprite.setDepth(p.depth0);
        p.x = def.x1;
        p.dir = -1;
        p.until = def.until;        // (else the people's own refresh shows her again after the catch)
        world.people.place(p);
        this.gag = null;            // { t0, p, dir, img, petals, ... } while the bouquet is off her arms
        this.frozen = null;         // since when she stands, Bumbusik hit
    }

    // --- Her round -------------------------------------------------------------------------------

    browse(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.people[0];
        const level = s.route === 'inside' && Math.abs(her.y - d.y) < 60, near = level && Math.abs(her.x - p.x) < C.clear;
        if (this.stage === 'fuss') return this.fuss(p, time, near);
        if (this.busy(p, time)) return;
        p.aside = (!!this.world.carry && level && Math.abs(her.x - p.x) < 62) || time < (this.criedUntil ?? 0);
        let walking = false;
        if (p.aside) {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.back);
        } else if (this.stage === 'walk') walking = this.step(p, time, dt, level);
        else if (time >= this.nextAt) {
            if (this.stage === 'set') {
                this.stage = 'fuss';
                this.t0 = time;
                sfx.at(p.x, d.y).popcornRustle();
                return this.fuss(p, time, near);
            }
            this.stage = 'walk';
            this.at = 1 - this.at;
        }
        if (!p.aside && !(walking && P.anim(p, 'walk', { speed: this.pace(p) }))) {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.stand);
        }
        p.moving = walking ? p.dir * p.v * M : 0;
        P.place(p);
        p.blocking = !p.aside;
        this.hold(p, time);
    }

    // A step toward her urn; with Bumbusik stood in her way she goes back to the other one (never turned into her).
    step(p, time, dt, level) {
        const her = this.scene.player, d = this.def;
        if (time < this.nextAt) return false;
        const goal = this.at ? d.x1 : d.x0, to = Math.sign(goal - p.x) || (this.at ? 1 : -1), step = p.v * M * dt, ahead = (her.x - p.x) * to;
        if (level && ahead > 0 && ahead < C.stands && Math.abs(her.body.velocity.x) < 20) {
            this.at = 1 - this.at;
            this.nextAt = time + Phaser.Math.Between(700, 1300);
            return false;
        }
        p.dir = to;
        if (Math.abs(goal - p.x) > step) {
            p.x += to * step;
            return true;
        }
        p.x = goal;
        p.dir = this.at ? 1 : -1;
        this.stage = 'set';
        this.nextAt = time + C.handMs;
        return false;
    }

    // At an urn, her back to us: it is in the urn, she primps it, then her hands on her hips, shaking her head (on, while
    // Bumbusik is by her: she never takes it up into her).
    fuss(p, time, near) {
        const A = p.meta.anims.fuss, n = A.length - 1, t = time - this.t0, d = this.def;
        let k = 1 + Math.floor(t / C.fussMs * n);
        if (k >= n && near) k = C.shake[0] + Math.floor(t / C.fussMs * n) % (C.shake[1] - C.shake[0] + 1);
        if (k > n) {
            this.stage = 'take';
            this.nextAt = time + C.handMs;
            sfx.at(p.x, d.y).popcornRustle();
            return;
        }
        p.aside = false;
        p.moving = 0;
        p.blocking = false;
        p.sprite.anims.stop();
        p.sprite.setFrame(A[Math.min(k, n)]);
        this.world.people.place(p);
        p.sprite.setFlipX(this.at === 1);
    }

    // At an urn her back is turned already: it goes as it would for her turned back, and she fusses on.
    offered(t) {
        if (this.stage !== 'fuss' || this.gone) return super.offered(t);
        const s = this.scene, p = this.people[0], d = this.def;
        if (!p.on || t.route !== 'inside' || !s.loose.near(t, p.x, d.y - (p.dy ?? 0) - 29, 11, 31, 'inside')) return false;
        const img = s.loose.claim(t);
        s.tweens.add({ targets: img, alpha: 0, duration: 200, onComplete: () => img.destroy() });
        sfx.at(p.x, d.y).take();
        return true;
    }

    // --- Run into ----------------------------------------------------------------------------------

    // Her bouquet ahead of her, her back behind; both over the top of any hop.
    hold(p, time) {
        const s = this.scene, her = s.player, d = this.def, up = d.y - her.y;
        if (!p.blocking || s.mode !== 'play' || s.route !== 'inside' || up > C.over || up < -40) return;
        const dx = her.x - p.x, side = dx === 0 ? -p.dir : Math.sign(dx), front = side === p.dir, v = her.body.velocity.x;
        if (Math.abs(dx) >= (front ? C.meet.front : C.meet.back)) return;
        // (In her dash she is through: the line's own way of making way.)
        if (s.lungeSafe()) return this.dashed(p, time);
        if (v * -side > 20 && time > (this.graceUntil ?? 0) && time > (this.bouncedAt ?? 0)) {
            this.bouncedAt = time + 1500;
            if (this.bump(p, front)) return;
        }
        const reach = front ? C.press.front : C.press.back;
        if (Math.abs(dx) >= reach) return;
        const to = p.x + side * reach;
        her.body.x += to - her.x;
        her.x = to;
        if (her.body.velocity.x * side < 0) her.body.velocity.x = 0;
        if (time > (this.bumpAt ?? 0)) {
            this.bumpAt = time + 1500;
            sfx.at(p.x, d.y).grumble();
        }
    }

    bump(p, front) {
        const s = this.scene, ride = front ? { hide: () => this.fly(p), show: () => this.tidy() } : undefined;
        const id = s.scareContact(p.x, front ? 'florist' : 'floristBack', { vx: p.moving ?? 0, dir: p.dir, ride });
        if (id && !this.gag) this.frozen = s.time.now;
        return id;
    }

    // Out of her arms: up, over, and down on Bumbusik's head.
    fly(p) {
        this.tidy();
        const s = this.scene, her = s.player, d = this.def, face = her.flipX ? -1 : 1, dir = p.dir, depth = her.depth + 0.002;
        const img = s.add.sprite(0, 0, 'florist-bits', 0).setDepth(depth), petals = s.add.graphics().setDepth(depth + 0.001);
        s.worldLayer.add([img, petals]);
        this.gag = { t0: s.time.now, p, dir, img, petals, from: { x: p.x + dir * C.arms[0], y: d.y - C.arms[1] },
                     head: { x: her.x - face * C.head[0], y: her.y - C.head[1] }, landed: false };
        sfx.at(p.x, d.y).whoosh();
        sfx.at(p.x, d.y).gasp();
        this.show(s.time.now);
    }

    // Put away as Bumbusik is back at her checkpoint: the bouquet in her arms again.
    tidy() {
        const g = this.gag;
        this.frozen = null;
        if (!g) return;
        g.img.destroy();
        g.petals.destroy();
        this.gag = null;
        this.nextAt = this.scene.time.now + 600;
    }

    respawned() { this.tidy(); }

    show(time) {
        const g = this.gag, p = g.p, d = this.def, t = (time - g.t0) / 1000, A = p.meta.anims.gasp, k = Math.floor(t * C.gaspFps);
        p.sprite.anims.stop();
        p.sprite.setFrame(A[k < A.length ? k : C.gaspFrom + (k - C.gaspFrom) % (A.length - C.gaspFrom)]);
        if (t < C.landS) {
            const q = t / C.landS, to = { x: g.head.x, y: g.head.y - C.sits }, at = arc(g.from, to, d.y - C.top, q), turn = Math.floor(q * 2.999);
            g.img.setPosition(Math.round(at.x), Math.round(at.y)).setFrame(g.dir < 0 ? turn : (4 - turn) % 4);
            return;
        }
        if (!g.landed) {
            g.landed = true;
            g.img.setOrigin(0.5, 1).setFrame(4);
            sfx.at(g.head.x, g.head.y).flump();
            sfx.at(g.head.x, g.head.y).popcornRustle();
        }
        g.img.setPosition(Math.round(g.head.x), Math.round(g.head.y) + (t < C.landS + 0.1 ? 1 : 0));
        // A few petals, off it as it lands, down to the floor and lying there.
        g.petals.clear();
        for (let i = 0; i < 8; i++) {
            const v = t - C.landS - 0.05 * i;
            if (v <= 0) continue;
            const y = Math.min(g.head.y - 6 + 24 * v + 4 * (i % 3), d.y), x = g.head.x - 22 + i * 6 + 2 * (i % 2) + (y < d.y ? Math.round(2 * Math.sin(v * 7 + i)) : 0);
            g.petals.fillStyle(C.petals[i % 3], 1).fillRect(Math.round(x), Math.round(y), 2, 1);
        }
    }

    // --- Each frame ----------------------------------------------------------------------------------

    update(dt, time) {
        const s = this.scene, p = this.people[0];
        if (this.gag || this.frozen) {
            if (this.frozen && !this.gag && !s.gagPending && !s.scareFrom && time - this.frozen > 300) this.frozen = null;
            p.moving = 0;
            p.blocking = true;      // (in her colours; she is not held at her side, `hold` is not called)
            if (this.gag) this.show(time);
            else {
                p.sprite.anims.stop();
                p.sprite.setFrame(p.meta.stand);
            }
            this.world.people.place(p);
        } else super.update(dt, time);
        // The bouquet in the urn she is at; for good in the forward one once she has gone.
        if (this.gone && this.inUrn.texture.key !== 'florist-bouquet-w20') {
            p.serveSprite = null;
            this.world.add([this.inUrn = s.add.image(this.urns[0], this.def.y - C.rim, 'florist-bouquet-w20').setOrigin(0.5, 0).setDepth(s.DEPTH.decor + 0.1)]);
        }
        if (!this.gone) this.inUrn.setX(this.urns[this.at]).setVisible(this.stage === 'fuss');
    }

    // (For the tests.)
    state() {
        const p = this.people[0], g = this.gag;
        return { x: p.x, dir: p.dir, at: this.at, stage: this.stage, blocking: !!p.blocking, frame: +p.sprite.frame.name, washK: p.washK ?? 0, gone: !!this.gone,
                 inUrn: this.inUrn.visible && this.inUrn.x, urns: this.urns, gag: g && { landed: g.landed, at: [g.img.x, g.img.y], head: g.head } };
    }
}
