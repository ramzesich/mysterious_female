// Deck 8's older gent filming the atrium from the gallery's railing (part 11's fill, the user, 2026-12-10: in the place of
// row 72's carpet fitter, "I don't want two carpet fitters in the game"; KO, KZ facing us filming down over the rail, LC a
// tangerine he films, LE her dash he films her going, LI an older gent, B his tablet held upright). Facing us the whole time,
// never turned: his `film`, a while, then a side step (`step-r`, `step-l`) along the rail, back at his stretch's ends and short
// of her standing in his way. His frames are set from one clock, as the Arcade's girl's. In her way he bounces her (10f, the
// base's `hold`); a hop clears him as anyone standing. A tangerine near him: his tablet turned to it a moment (`look-l`,
// `look-r`), once, and it rolls on. Her dash or her cry: he films her going the way she runs, out of her way meanwhile. A
// `QUEUES` line of one (tools/population.py `haz_filmer_8`, `filmer`); his pictures: assets/source/people/filmer-raw/.

import { Queue } from './hazards.js';
import { FILMER as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

export class Filmer extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.stage = 'film';          // 'film', 'step', 'look'
        this.t0 = world.scene.time.now;
        this.filmMs = C.filmMs[0];
        this.way = 1;
        this.look = 'look-r';
        p.x = def.x0 + C.step;
        p.dir = 1;
        world.people.place(p);
    }

    set(frame) {
        const p = this.people[0];
        p.dir = 1;                   // (facing us: never mirrored)
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
    }

    lookTo(side, time) {
        this.look = side > 0 ? 'look-r' : 'look-l';
        if (this.stage === 'step') this.people[0].x += this.way * this.stepped(time);
        this.go('look', time);
    }

    // How far into a side step its frame has him, px.
    stepped(time) {
        const A = this.people[0].meta.anims, n = A['step-r'].length;
        const j = Math.min(n, Math.floor((time - this.t0) * C.stepFps / 1000));
        return Math.round(C.step * j / n);
    }

    inWay(p) {
        const s = this.scene, her = s.player, d = this.def, ahead = (her.x - p.x) * this.way;
        return s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < C.near && Math.abs(her.body.velocity.x) < 20;
    }

    browse(dt, time) {
        const p = this.people[0], A = p.meta.anims, d = this.def;
        if (this.last && time - this.last > 400) this.t0 += time - this.last;
        this.last = time;
        p.moving = 0;
        const t = time - this.t0;
        if (this.stage === 'look') {
            const L = A[this.look], j = Math.floor(t * C.lookFps / 1000);
            if (j < L.length) this.set(L[j]);
            else {
                this.filmMs = Phaser.Math.Between(C.filmMs[0], C.filmMs[1]);
                this.go('film', time);
                this.set(p.meta.stand);
            }
        } else if (this.stage === 'film') {
            const F = A.film;
            this.set(F[Math.floor(t * C.filmFps / 1000) % F.length]);
            if (t >= this.filmMs) {
                // (On along the rail, or back at an end or short of her.)
                const to = p.x + this.way * C.step;
                if (to < d.x0 || to > d.x1 || this.inWay(p)) this.way = -this.way;
                const again = p.x + this.way * C.step;
                if (again >= d.x0 && again <= d.x1 && !this.inWay(p)) this.go('step', time);
                else this.filmMs += 1000;
            }
        } else if (this.stage === 'step') {
            const S = A[this.way > 0 ? 'step-r' : 'step-l'], j = Math.floor(t * C.stepFps / 1000);
            if (j < S.length) {
                this.set(S[j]);
                p.moving = this.way * C.step * C.stepFps / S.length;
            } else {
                p.x += this.way * C.step;
                this.filmMs = Phaser.Math.Between(C.filmMs[0], C.filmMs[1]);
                this.go('film', time);
                this.set(p.meta.stand);
            }
        }
        const cried = time < (this.criedUntil ?? 0);
        p.blocking = !cried;
        if (p.blocking) this.hold(p, time);
    }

    // A tangerine near him: he films it a moment (LC), once; it rolls on.
    offered(t) {
        const s = this.scene, p = this.people[0], d = this.def, time = s.time.now;
        if (this.gone || !p.on || t.filmed || t.route !== 'inside' || this.stage === 'look') return false;
        if (!s.loose.near(t, p.x, d.y - 29, C.reach, 31, 'inside')) return false;
        t.filmed = true;
        // (Where it is going: a tangerine thrown past him from one side rolls on to the other, and he followed it the wrong
        // way, the user, 2026-12-10: "He turns the wrong way". Still rolling, the way it rolls; else the side it lies on.)
        const vx = t.img.body?.velocity.x ?? 0;
        this.lookTo(Math.abs(vx) > 20 ? Math.sign(vx) : Math.sign(t.img.x - p.x) || 1, time);
        return false;
    }

    // Her cry: he films her going, out of her way a while.
    heard() {
        const s = this.scene, time = s.time.now;
        if (!this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = time + CRY.startleMs;
        if (this.stage !== 'look') this.lookTo(Math.sign(s.player.body.velocity.x) || (s.player.flipX ? -1 : 1), time);
    }

    // In her dash she is through him: he films her going the way she runs (LE).
    dashed(p, time) {
        if (time < (this.criedUntil ?? 0)) return;
        this.criedUntil = time + CRY.startleMs;
        const her = this.scene.player;
        if (this.stage !== 'look') this.lookTo(Math.sign(her.body.velocity.x) || (her.flipX ? -1 : 1), time);
        sfx.at(p.x, this.def.y).oh();
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, way: this.way, stage: this.stage, look: this.look, blocking: !!p.blocking, flip: p.sprite.flipX,
                 frame: p.sprite.frame.name };
    }
}
