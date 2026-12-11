// Deck 8's steward polishing the corridor's handrail on his knees (part 11's fill, the user, 2026-12-10: "Let's put something
// here as well"; KL, KP he works his way along it, KR a tangerine he eats, KU her dash a start, KX the cabin stewards' uniform,
// LL the young one). His round: the rail between two cabin doors, 140.45 to 142.75 m (LM: crossing a doorway with his cloth
// raised he read as "cleaning the middle of the door"; his body clear of both doors whichever way he faces); a stop each few
// shuffles where his cloth is on the rail (`onRail` keeps it off any door still), a few rounds of his `polish`, then on by
// `shuffle`s on his knees; at his stretch's ends, and short of her standing in his way, he turns back. His frames are set from one
// clock, as the Arcade's girl's. In her way he bounces her (10f, the base's `hold`); a hop with her feet over his 50 px clears
// him. Her dash or her cry, or a load in her hands within `load` px: his `start`, out of her way meanwhile (rules 21, 29, 30). A tangerine: eaten where he kneels (the base's
// `offered`, his `bite`). A `QUEUES` line of one (tools/population.py `haz_polisher_8`, `polisher`); his pictures:
// assets/source/people/polisher-raw/ (setup.py, README.md).

import { Queue } from './hazards.js';
import { POLISHER as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

export class Polisher extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.stage = 'polish';       // 'polish', 'shuffle', 'start'
        this.t0 = world.scene.time.now;
        this.loops = C.loops[0];
        this.moved = 0;              // shuffles since the last stop
        p.x = def.x0 + C.step * 3;
        p.dir = 1;
        world.people.place(p);
    }

    // The doorways of his stretch, as the corridor drew them: [from, to] px, his cloth kept off them.
    doors() {
        const s = this.scene, d = this.def;
        return this.doorSpans ??= (s.cabinDoorsDrawn ?? []).filter(c => Math.abs(c.y - d.y) < 4 && c.x > d.x0 - 60 && c.x < d.x1 + 60)
            .map(c => [c.img.x - C.doorPad, c.img.x + c.img.width + C.doorPad]);
    }

    onRail(x, dir) {
        const cloth = x + dir * C.cloth;
        return !this.doors().some(([a, b]) => cloth >= a && cloth <= b);
    }

    set(frame) {
        const p = this.people[0];
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
    }

    // She stands in his way, this near ahead of him on his deck.
    inWay(p) {
        const s = this.scene, her = s.player, d = this.def, ahead = (her.x - p.x) * p.dir;
        return s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < C.near && Math.abs(her.body.velocity.x) < 20;
    }

    browse(dt, time) {
        const p = this.people[0], A = p.meta.anims, d = this.def;
        // (Far off he kneels still: on from where he was.)
        if (this.last && time - this.last > 400) this.t0 += time - this.last;
        this.last = time;
        p.moving = 0;
        if (this.busy(p, time)) {
            this.ate = true;
            return;
        }
        if (this.ate) {
            this.ate = false;
            this.go('polish', time);
        }
        // (A load in her hands coming near him: his start, and out of her way while it is near and `loadMs` after (rule 21;
        // the user, 2026-12-11, ND with his own start: she could not get past him with the vase, her hop with a load too low).)
        const s = this.scene, her = s.player;
        if (this.world.carry && s.route === 'inside' && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < C.load) {
            if (time >= (this.criedUntil ?? 0)) sfx.at(p.x, d.y).oh();
            this.criedUntil = Math.max(this.criedUntil ?? 0, time + C.loadMs);
        }
        // (Her cry, or her dash through him: his start, once, out of her way.)
        const cried = time < (this.criedUntil ?? 0);
        if (cried && !this.started) {
            this.started = true;
            // (Caught mid-shuffle: as far on as its frame had him, no snap back.)
            if (this.stage === 'shuffle') {
                const j = Math.min(A.shuffle.length, Math.floor((time - this.t0) * C.shuffleFps / 1000));
                p.x += p.dir * Math.round(C.step * j / A.shuffle.length);
            }
            this.after = this.stage === 'start' ? this.after : this.stage;
            this.go('start', time);
        }
        if (!cried) this.started = false;
        const t = time - this.t0;
        if (this.stage === 'start') {
            const j = Math.floor(t * C.startFps / 1000);
            if (j < A.start.length) this.set(A.start[j]);
            else {
                this.go(this.after === 'shuffle' ? 'shuffle' : 'polish', time);
                this.set(p.meta.stand);
            }
        } else if (this.stage === 'polish') {
            const n = A.polish.length, j = Math.floor(t * C.polishFps / 1000);
            if (j < n * this.loops) this.set(A.polish[j % n]);
            else this.next(p, time);
        } else if (this.stage === 'shuffle') {
            const j = Math.floor(t * C.shuffleFps / 1000);
            if (j < A.shuffle.length) {
                this.set(A.shuffle[j]);
                p.moving = p.dir * C.step * C.shuffleFps / A.shuffle.length;
            } else {
                // (Its last frame is his kneel a step on: there now.)
                p.x += p.dir * C.step;
                this.moved++;
                this.set(p.meta.stand);
                if (this.moved >= C.every && this.onRail(p.x, p.dir)) {
                    this.moved = 0;
                    this.loops = Phaser.Math.Between(C.loops[0], C.loops[1]);
                    this.go('polish', time);
                } else this.next(p, time, true);
            }
        }
        p.blocking = this.stage !== 'start' && !cried;
        if (p.blocking) this.hold(p, time);
    }

    // On from a stop (or a shuffle that did not end at one): turned back at his stretch's end or short of her standing.
    next(p, time, going = false) {
        const d = this.def, to = p.x + p.dir * C.step;
        if (to < d.x0 || to > d.x1 || this.inWay(p)) {
            p.dir = -p.dir;
            this.moved = C.every;           // (a stop as soon as his cloth is on the rail the other way)
            this.world.people.place(p);
            if (!going && this.onRail(p.x, p.dir)) {
                this.loops = C.loops[0];
                return this.go('polish', time);
            }
        }
        this.go('shuffle', time);
    }

    // Her cry: a start, out of her way a while (as the lines make way).
    heard() {
        if (!this.world.hears(this.people[0].x, this.def.y) || this.people[0].eating) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // In her dash she is through him: his start (rule 30, KU).
    dashed(p, time) {
        if (time < (this.criedUntil ?? 0)) return;
        this.criedUntil = time + CRY.startleMs;
        sfx.at(p.x, this.def.y).oh();
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, stage: this.stage, blocking: !!p.blocking, eating: !!p.eating, onRail: this.onRail(p.x, p.dir),
                 doors: this.doors(), frame: p.sprite.frame.name };
    }
}
