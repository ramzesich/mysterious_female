// Deck 9's waltzing couple (part 11's deck 9, item 8, P; the user, 2026-12-12: "Let's think of unique and fun NPC's to put
// there"; RZ): an officer in dress whites and his wife in a royal blue gown rehearsing a waltz for the captain's gala in the
// officers' corridor, 31 to 40 m (SD; 43 until the user, 2026-12-13: more space before the cadets). One picture of the two (the people's `waltz`: assets/source/people/waltz-raw/). They
// glide up and down their stretch turning (TL), a whole turn of the clip by the px they glide; at each end the kneeling dip
// (SI, TO): he goes down on one knee and she lies back across it, held 1.5 s, then up and back the other way. Standing they
// are too tall to hop; their dip is the moment they are passed, walked or hopped through (the user, 2026-12-13). Run or jumped into, she is
// pulled into their turn: round them with it, let go, she sits dizzy, and they dance on (45; the user, 2026-12-13, in place of
// the spin, 9a: `ride`, `WALTZ.round`). Her dash passes; they miss a step, he glances after her, and on
// (SN). With a load near or at her "Excuse me!", they hold still, out of her way. A tangerine that reaches them waist high
// and up goes into her raised hands and they share it in their hold, her bite, his, hers (SQ, TV, TY); one on the floor
// stays there for Bumbusik (the user: "If it ends up on the floor, then it stays there, and is pickable").

import { Queue } from './hazards.js';
import { WALTZ as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const here = (s, d) => s.route === 'inside' && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;
const BITES = ['tangerine', 'tangerine-bit1', 'tangerine-bit2'];

export class Waltz extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.lo = def.x0;
        this.hi = def.x1;
        this.dir = 1;                   // the way they glide (the picture is never turned: they turn as they dance)
        this.phase = 'glide';
        this.k = 0;
        this.walked = 0;
        // A whole number of turns a leg, so that they reach its end on their standing frame.
        const turns = Math.max(1, Math.round((this.hi - this.lo) / C.turnPx));
        this.slide = (this.hi - this.lo) / (turns * 16);
        if (p) {
            p.dir = 1;
            p.x = this.lo;
            world.people.place(p);
        }
    }

    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0]?.x ?? this.lo, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // Her dash passes them; dancing, they miss a step and he glances after her (SN).
    dashed(p, time) {
        if (this.phase !== 'glide') return;
        this.miss();
        sfx.at(p.x, this.def.y).oh();
    }

    miss() {
        this.phase = 'miss';
        this.k = 0;
    }

    // Run into, she is pulled into their turn (45); they dance on.
    bump(p) {
        return this.scene.scareContact(p.x, 'waltz', { vx: (this.phase === 'glide' ? this.dir * this.def.v * 48 : 0), dir: this.dir, ride: this.ride() });
    }

    // In her way, standing (the queue's `hold`, but looking as high as `over`: its 60 px let her feet over them at the top of
    // her jump (65), and they are too tall to hop, SI). Met in the air or come at, she is pulled into their round; else held
    // at their side.
    hold(p, time) {
        const s = this.scene, her = s.player, d = this.def;
        if (!p.blocking || !here(s, d)) return;
        const dx = her.x - p.x, reach = PLAYER.bodyWidth / 2 + C.reach;
        if (Math.abs(dx) >= reach || her.y <= d.y - C.over || her.y >= d.y + 60) return;
        if (s.lungeSafe()) return this.dashed(p, time);
        const toward = her.body.velocity.x * -dx > 0 && Math.abs(her.body.velocity.x) > 20;
        if ((toward || !s.grounded) && time > (this.graceUntil ?? 0) && time > (this.bouncedAt ?? 0)) {
            this.bouncedAt = time + 1500;
            if (this.bump(p)) return;
        }
        const side = dx === 0 ? (her.flipX ? 1 : -1) : Math.sign(dx), to = p.x + side * reach;
        her.body.x += to - her.x;
        her.x = to;
        if (her.body.velocity.x * side < 0) her.body.velocity.x = 0;
    }

    // Their round with her (45; the user's preview, docs/part-11-round-3/deck9/r8-pull.gif): played at once, on the floor or in
    // the air (`now`); her picture the jogger's spin's frames on the gags sheet, her own sprite hidden and carried along for the
    // camera and her word.
    ride() {
        return {
            now: true,
            play: done => this.pullIn(done),
            show: () => this.letGo(),
        };
    }

    pullIn(done) {
        const s = this.scene, her = s.player, q = this.people[0], R = C.round, m = s.cache.json.get('gags-meta');
        const side = her.x < q.x ? -1 : 1;
        // Head on she goes round once and a half, from their trailing side once: she is let go where they dance away from her.
        const trailing = this.phase !== 'glide' || side === -this.dir;
        const clip = m.anims['jog-spin1'], [x0, x1] = m.jog.spin;
        const v = this.def.v * 48, turnMs = v > 0 ? 16 * this.slide / v * 1000 : 1600;
        const pic = s.add.sprite(her.x, her.y + 1, 'gags', clip[R.byAngle[side < 0 ? 0 : 2]])
            .setOrigin(x0 / m.cell, m.floor / m.cell).setDepth(q.sprite.depth + 0.001);
        s.worldLayer.add(pic);
        this.round = { stage: 'round', t0: s.time.now, a0: side < 0 ? 0 : Math.PI, rounds: trailing ? R.behind : R.rounds, turnMs,
                       clip, end: x1 - x0, pic, done, from: { x: her.x, y: her.y }, idx: -1 };
        sfx.at(q.x, this.def.y).spin();
    }

    letGo() {
        this.round?.pic.destroy();
        this.round = null;
    }

    // A frame of the round: going round them, spinning out, sat dizzy.
    turnRound(time) {
        const s = this.scene, her = s.player, q = this.people[0], d = this.def, R = C.round, g = this.round, L = g.clip.length;
        if (g.stage === 'round') {
            const u = (time - g.t0) / g.turnMs, a = g.a0 + 2 * Math.PI * Math.min(u, g.rounds);
            const e = Math.min(1, (time - g.t0) / R.easeMs), k = e * e * (3 - 2 * e);
            const x = g.from.x + (q.x - R.r * Math.cos(a) - g.from.x) * k, y = g.from.y + (d.y - g.from.y) * k;
            const turn = ((a / (2 * Math.PI)) % 1 + 1) % 1;
            g.idx = Math.round(turn * 5 - 0.01) % 5;
            g.pic.setFrame(g.clip[R.byAngle[g.idx]]).setPosition(Math.round(x), Math.round(y) + 1)
                .setDepth(q.sprite.depth + (Math.sin(a) > 0.2 ? -0.001 : 0.001));
            her.body.x += x - her.x;
            her.x = x;
            if (u >= g.rounds) {
                // Let go: on round with her own spin to its last turning frame, then its sit.
                const seq = [];
                for (let i = g.idx + 1; ; i++) {
                    const f = R.byAngle[i % 5];
                    seq.push(f);
                    if (f === 6) break;
                }
                for (let f = 7; f < L - 1; f++) seq.push(f);
                Object.assign(g, { stage: 'out', t1: time, seq, x: Math.round(x), k: -1 });
            }
            return;
        }
        if (g.stage === 'out') {
            const k = Math.floor((time - g.t1) * R.outFps / 1000);
            if (k < g.seq.length) {
                if (k === g.k) return;
                g.k = k;
                const f = g.seq[k];
                g.pic.setFrame(g.clip[f]).setPosition(g.x, d.y + (f >= L - 3 ? R.sitPx : 1)).setDepth(q.sprite.depth + 0.001);
                if (f === 2) sfx.at(g.x, d.y).spin();
                if (f === L - 3) sfx.at(g.x, d.y).thump();
                return;
            }
            g.stage = 'dazed';
            g.t2 = time;
            g.pic.setTexture('her').setOrigin(0.5, 1).setPosition(g.x + g.end, d.y + R.dazedPx).play('her-dazed-sit');
            return;
        }
        if (g.stage === 'dazed' && time - g.t2 > R.dazedMs) {
            g.stage = 'over';
            g.done();
        }
    }

    // A tangerine thrown at them that reaches them waist high and up: into her hands (the user, 2026-12-12). One lying on the
    // floor, or rolling along it, stays where it is.
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0];
        if (!p || !nearby(s, d) || t.route !== 'inside' || t.resting || this.phase === 'eat') return false;
        if (!['glide', 'miss', 'down', 'up', 'held'].includes(this.phase)) return false;
        // Under their waists, in the air: off them and down at their feet, where it stays (the user, 2026-12-13: a throw
        // "had no effect", it went through them).
        const vx = t.img.body?.velocity?.x ?? 0, h = d.y - t.img.y;
        if (!t.offThem && h > 2 && h < C.catchLow && Math.abs(t.img.x - p.x) < C.catchX && vx * (p.x - t.img.x) > 0) {
            t.offThem = true;
            t.img.body.setVelocity(-vx * C.offThem, t.img.body.velocity.y);
            sfx.at(p.x, d.y).thump?.();
            return false;
        }
        const mid = (C.catchLow + C.catchHigh) / 2, half = (C.catchHigh - C.catchLow) / 2;
        if (!s.loose.near(t, p.x, d.y - mid, C.catchX, half, 'inside')) return false;
        const img = s.loose.claim(t);
        this.fruit = img;
        this.bite = 0;
        this.phase = 'eat';
        this.k = 0;
        this.was = this.phase;
        p.eating = true;
        p.eatImg = img;
        img.setOrigin(0.5, 0.6).setTexture(BITES[0]).setFlipX(false).setDepth(p.sprite.depth + 0.001);
        sfx.at(p.x, d.y).take();
        return true;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.people[0];
        if (!p || !nearby(s, d)) return;
        if (this.round) this.turnRound(time);
        if (s.mode !== 'play' || s.route !== 'inside' || s.viewing) this.graceUntil = time + 1000;
        const ms = dt * 1000;
        const load = (this.world.carry && here(s, d) && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < 62)
            || time < (this.criedUntil ?? 0);
        if (load && this.phase !== 'eat') {
            p.aside = true;
            this.show(p, p.sprite.frame.name, false, time);
            return;
        }
        p.aside = false;
        this.k += ms;
        p.moving = 0;
        const frame = this.step(p, ms);
        p.aside = this.phase === 'eat';
        // Standing, too tall to hop (`over`); in the dip, passed.
        this.def.over = C.over;
        this.def.reach = C.reach;
        // (Their bend, going down, held and coming up: the moment they are passed, the user, 2026-12-13, "It was meant to be
        // the moment that they can be passed": out of her way from its first frame to its last, washed as such, walked
        // or hopped through.)
        const bend = this.phase === 'down' || this.phase === 'held' || this.phase === 'up';
        this.show(p, frame, !p.aside && !bend, time);
        if (this.phase === 'eat') this.placeFruit(p);
    }

    show(p, frame, blocking, time) {
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
        p.blocking = blocking;
        if (blocking) this.hold(p, time);
    }

    // Their round, a phase at a time; the frame now.
    step(p, ms) {
        const A = p.meta.anims, s = this.scene, her = s.player, d = this.def;
        const next = (phase) => { this.phase = phase; this.k = 0; };
        const turn = () => A.waltz[Math.floor(this.walked / this.slide) % A.waltz.length];
        switch (this.phase) {
            case 'glide': {
                const to = this.dir > 0 ? this.hi : this.lo;
                // (They never glide into her standing in their way: they turn on the spot until she moves; people-rules 19.)
                const ahead = (her.x - p.x) * this.dir;
                if (here(s, d) && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < 40 + C.reach && Math.abs(her.body.velocity.x) < 20) {
                    this.walked += (this.def.v * 48 * ms / 1000);
                    return turn();
                }
                const go = Math.min(Math.abs(to - p.x), this.def.v * 48 * ms / 1000);
                p.x += Math.sign(to - p.x) * go;
                p.moving = this.dir * this.def.v * 48;
                if (Math.abs(to - p.x) < 0.5) {
                    p.x = to;
                    // At the end on their standing frame: the dip; else they turn on the spot until it comes round.
                    const i = Math.floor(this.walked / this.slide) % A.waltz.length;
                    if (i === 0) {
                        this.walked = 0;
                        next('down');
                        return A.dip[0];
                    }
                    p.moving = 0;
                }
                this.walked += go || (this.def.v * 48 * ms / 1000);
                return turn();
            }
            case 'down': {
                const i = Math.floor(this.k * C.dipFps / 1000);
                if (i < A.dip.length) return A.dip[i];
                next('held');
                return A.dip[A.dip.length - 1];
            }
            case 'held':
                if (this.k >= C.holdMs) next('up');
                return A.dip[A.dip.length - 1];
            case 'up': {
                const i = Math.floor(this.k * C.dipFps / 1000);
                if (i < A.dip.length) return A.dip[A.dip.length - 1 - i];
                this.dir = -this.dir;
                this.walked = 0;
                next('glide');
                return A.waltz[0];
            }
            case 'miss': {
                const i = Math.floor(this.k * C.missFps / 1000);
                if (i < A.miss.length) return A.miss[i];
                this.walked = 0;
                next('glide');
                return A.waltz[0];
            }
            case 'eat': {
                // Her bite, his, then hers on the clip's first half and back: three bites (BITES), the fruit gone after.
                const seq = this.eatSeq ??= [...Array(16).keys(), 1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1, 0];
                const n = Math.floor(this.k * C.biteFps / 1000);
                if (n >= seq.length) {
                    this.fruit?.destroy();
                    this.fruit = null;
                    p.eating = false;
                    p.eatImg = null;
                    this.walked = 0;
                    next('glide');
                    return A.waltz[0];
                }
                // (A bite at her mouth and his: the fruit's next picture two frames on, as her hand comes away.)
                if (n !== this.lastN) {
                    this.lastN = n;
                    if (C.bites.includes(seq[n]) && n > 0) sfx.at(p.x, d.y).munch();
                    const bitten = seq.slice(0, n + 1).filter((f, j) => C.bites.includes(f) && j + 2 <= n).length;
                    if (this.fruit) {
                        if (bitten >= 3) this.fruit.setVisible(false);
                        else this.fruit.setTexture(BITES[bitten]);
                    }
                }
                this.eatFrame = seq[n];
                return A.bite[seq[n]];
            }
        }
        return p.meta.stand;
    }

    // The tangerine in her fingers, frame by frame (`WALTZ.fists`).
    placeFruit(p) {
        if (!this.fruit) return;
        const [fx, fy] = C.fists[this.eatFrame ?? 0];
        this.fruit.setPosition(p.x + fx, p.y - (p.dy ?? 0) - fy);
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: this.dir, phase: this.phase, blocking: !!p.blocking, aside: !!p.aside, eating: !!p.eating,
                 frame: p.sprite.frame.name, bite: this.fruit?.texture?.key ?? null, fruitVisible: !!this.fruit?.visible,
                 round: this.round ? { stage: this.round.stage, rounds: this.round.rounds, x: this.round.pic.x, depth: this.round.pic.depth - p.sprite.depth } : null };
    }
}
