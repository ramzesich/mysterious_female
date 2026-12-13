// Deck 10 aft's two brothers in swim goggles (part 11's row 66, the Refinement session; the user, 2026-12-12, 10P to 10S, every
// picture and clip approved): the little one with orange armbands (about 5) and the older one with a snorkel (about 10) run
// between their family's two cabins (227.6 and 231.6 m), taking turns, one out at a time (the user's round: armbands A to B,
// snorkel B to A, armbands B to A, snorkel A to B, and again). Each door opens a little as a kid comes out or goes in (the
// corridor's own doors, as the housekeeper's in a hurry on deck 4, `Hurry` in src/world/movers.js); at the door he is in
// with his back to us a moment; the next one is out 0.5 s after (the user: "The wait is 0.5 seconds"). Running, he is in
// her way: a hop clears him (`over`), run into he is the kids' tag (27: on her bottom, dazed). Her dash: he stops dead, arms
// up, then runs on (10Q; `startle`, 1 px lower: "When they startle, move them 1px down"). A tangerine lying on his way he
// scoops up on the run without stopping (10R; `scoop`, its hand on the floor at `grab`) and carries into the cabin, gone
// (`FISTS` below: the fruit at his front fist in every frame after the grab, behind him). No load comes there. Their frames
// are set from one clock (as the flamingo dad's). Population: `SHUTTLES` in tools/population.py; their pictures:
// assets/source/people/goggles-raw/ (README.md).

import { GOGGLES as C, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

// The fruit at his fist, per frame: [px ahead of his middle, px up from his feet] (measured on the built sheet's cells, the
// fruit's middle on his front hand; `null` before the grab, where it still lies on the floor). (The fruit's picture hangs at
// 0.6 of its height, a row under its middle: + 1.)
const FISTS = {
    goggles_arm: { run: [[8, 15], [6, 14], [5, 11], [9, 14], [9, 15], [9, 14], [5, 12], [6, 14]],
                   scoop: [null, null, null, null, null, [8, 10], [8, 12], [6, 13], [8, 15]] },
    goggles_sno: { run: [[9, 28], [6, 24], [6, 23], [8, 27], [12, 28], [10, 25], [4, 23], [7, 27]],
                   scoop: [null, null, null, null, null, [9, 8], [5, 16], [7, 24], [9, 28]] },
};

export class Shuttle {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { a, b: the two doors' middles (px), y, kids: [{ who, v, over, reach }], open, turn, gap }
        this.kids = def.kids.map((k, i) => {
            const p = world.people.add({ id: `${def.id}_${i + 1}`, who: k.who, x: i === 0 ? def.a : def.b, y: def.y, route: 'inside',
                                         face: 1, owned: true, layer: 'back', inWay: true });
            if (p) p.kid = k;
            return p;
        });
        // The round: whose leg, from which door to which (the user's order).
        const [A, B] = [def.a, def.b];
        this.legs = [[0, A, B], [1, B, A], [0, B, A], [1, A, B]];
        this.leg = 0;
        this.stage = 'open';         // 'open' (his door opening, he not out yet), 'run', 'turn' (at the door, his back to us), 'in'
        this.t = 0;                  // s into the stage
        this.run = 0;                // px of the leg run so far
        this.ajar = new Set();
        for (const p of this.kids) if (p) p.sprite.setVisible(false);
    }

    kid() {
        return this.kids[this.legs[this.leg][0]];
    }

    door(x, on) {
        if (on === this.ajar.has(x)) return;
        if (on) this.ajar.add(x); else this.ajar.delete(x);
        this.world.ajarDoor(x, this.def.y, on);
        if (!on) sfx.at(x, this.def.y).doorShut();
    }

    frame(p, clip, i) {
        const A = p.meta.anims[clip];
        p.sprite.anims.stop();
        p.sprite.setFrame(A[Math.min(i, A.length - 1)]);
    }

    // His fruit at his fist in this frame of `clip` (behind him, turned his way).
    holdFruit(p, clip, i) {
        const img = this.fruit;
        if (!img || this.fruitOn !== p) return;
        const f = FISTS[p.who]?.[clip]?.[i];
        if (!f) return;
        img.setPosition(p.x + p.dir * f[0], this.def.y - f[1] + 1).setFlipX(p.dir < 0).setDepth(p.sprite.depth - 0.001).setVisible(true);
    }

    update(dt, time) {
        const s = this.scene, d = this.def, her = s.player, P = this.world.people;
        const [who, from, to] = this.legs[this.leg], p = this.kids[who];
        if (!p) return;
        const k = p.kid, dir = Math.sign(to - from);
        this.t += dt;
        let out = false;
        p.moving = 0;
        if (this.stage === 'open') {
            p.x = from;
            p.dir = dir;
            if (this.t >= d.open) this.next('run');
        }
        if (this.stage === 'run') {
            out = true;
            p.dir = dir;
            // Her dash: he stops dead, arms up, then runs on.
            if (this.startle !== undefined) {
                const i = Math.floor((time - this.startle) * p.meta.fps.startle / 1000);
                if (i < p.meta.anims.startle.length) {
                    this.frame(p, 'startle', i);
                    p.sprite.y = d.y + C.startleDy;
                    if (this.fruitOn === p) this.fruit.setVisible(false);
                } else {
                    delete this.startle;
                    this.runT = 0;
                }
            }
            if (this.startle === undefined) {
                p.sprite.y = d.y;
                this.run += k.v * dt;
                this.runT = (this.runT ?? 0) + dt;
                p.x = from + dir * Math.min(this.run, Math.abs(to - from));
                p.moving = dir * k.v;
                if (this.scoop !== undefined) {
                    // The scoop on the run: its hand on the floor at `grab`, the fruit his from then on.
                    const i = Math.floor((time - this.scoop) * p.meta.fps.scoop / 1000);
                    if (i < p.meta.anims.scoop.length) {
                        this.frame(p, 'scoop', i);
                        // (One that reached him in the air or rolling drops to where his hand comes down for it.)
                        const f = this.drop;
                        if (f && i < C.grab) {
                            const u = Math.min(1, (time - this.scoop) / f.ms);
                            this.fruit.setPosition(f.x0 + (f.x1 - f.x0) * u, f.y0 + (f.y1 - f.y0) * u * u);
                        }
                        if (i >= C.grab && this.fruitOn !== p) {
                            this.fruitOn = p;
                            sfx.at(p.x, d.y).take();
                        }
                        this.holdFruit(p, 'scoop', i);
                    } else {
                        delete this.scoop;
                        this.runT = 0;
                    }
                }
                if (this.scoop === undefined) {
                    const i = Math.floor(this.runT * p.meta.fps.run) % p.meta.anims.run.length;
                    this.frame(p, 'run', i);
                    this.holdFruit(p, 'run', i);
                }
                if (this.run >= Math.abs(to - from)) this.next('turn');
            }
        }
        if (this.stage === 'turn') {
            out = true;
            p.x = to;
            p.sprite.y = d.y;
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.back);
            // (At his door before his hand had it, close by: in with him all the same.)
            if (this.fruit) this.fruit.setVisible(false);
            if (this.t >= d.turn) {
                // In: what he carried goes in with him.
                if (this.fruit) {
                    this.fruit.destroy();
                    this.fruit = this.fruitOn = this.drop = null;
                }
                this.next('in');
            }
        }
        // (The next one is out `gap` s after this one is in, his door's opening the last `open` s of it.)
        if (this.stage === 'in' && this.t >= d.gap - d.open) {
            this.leg = (this.leg + 1) % this.legs.length;
            this.next('open');
        }
        // His doors: the one he comes out of while he opens it and his first moments out; the one he goes in at from his last
        // moments out until he is in and a moment after.
        const open = new Set();
        if (this.stage === 'open' || (this.stage === 'run' && this.run < C.ajarPx)) open.add(from);
        if ((this.stage === 'run' && Math.abs(to - from) - this.run < C.ajarPx) || this.stage === 'turn' || (this.stage === 'in' && this.t < C.shutAfter)) open.add(to);
        for (const x of [d.a, d.b]) this.door(x, open.has(x));
        for (const q of this.kids) if (q) q.sprite.setVisible(q === p && out);
        p.blocking = out && this.stage === 'run' && this.startle === undefined;
        P.place(p);
        if (!p.blocking || s.mode !== 'play' || s.route !== 'inside' || Math.abs(her.y - d.y) > 60) return;
        // In her way: a hop clears him (`over`, by his size); else run into, the kids' tag (27). In her dash she is through
        // him, and he startles.
        if (Math.abs(her.x - p.x) >= PLAYER.bodyWidth / 2 + k.reach || her.y <= d.y - k.over) return;
        if (s.lungeSafe()) return this.dashed(p, time);
        if (time < (this.hitAt ?? 0)) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(p.x, false, 'kid');
        s.scareContact(p.x, 'kid', { vx: p.moving, dir: p.dir });
    }

    next(stage) {
        this.stage = stage;
        this.t = 0;
        if (stage === 'run') {
            this.run = 0;
            this.runT = 0;
        }
    }

    // Her dash through him: he stops dead, arms up (once a dash).
    dashed(p, time) {
        if (this.startle !== undefined || this.scoop !== undefined || time < (this.startleAgain ?? 0)) return;
        this.startle = time;
        this.startleAgain = time + C.againMs;
        sfx.at(p.x, this.def.y).gasp();
    }

    // A tangerine that reaches the one running (thrown, in the air or rolling: it drops to where his hand comes down for it,
    // the user, 2026-12-12: 10R "a tangerine that reaches one of the two running kids"), or one lying on the floor just ahead
    // of him (`reach` px ahead, at his run's pace, so that his hand is on it at the scoop's `grab`): his, scooped up on the run.
    offered(t) {
        const s = this.scene, d = this.def;
        if (this.stage !== 'run' || this.startle !== undefined || this.scoop !== undefined || this.fruit || t.route !== 'inside') return false;
        const [who, , to] = this.legs[this.leg], p = this.kids[who];
        if (!p) return false;
        const lead = C.reach + p.kid.v * C.grab / p.meta.fps.scoop;
        if (!t.resting) {
            // (On him: within his body's width, from his feet to his head.)
            if (Math.abs(t.img.x - p.x) > C.catchPx || t.img.y > d.y + 2 || t.img.y < d.y - p.kid.h) return false;
            this.fruit = s.loose.claim(t);
            this.scoop = s.time.now;
            this.drop = { x0: t.img.x, y0: t.img.y, x1: p.x + p.dir * lead, y1: d.y - 4, ms: C.grab * 1000 / p.meta.fps.scoop };
            return true;
        }
        if (!s.loose.near(t, t.img.x, d.y, 1, 6, 'inside')) return false;
        const ahead = (t.img.x - p.x) * p.dir;
        // (Not one lying at his door: his hand would not reach it before he is in.)
        if (ahead < lead - 8 || ahead > lead + 8 || (to - t.img.x) * p.dir < C.reach + 4) return false;
        this.fruit = s.loose.claim(t);
        this.scoop = s.time.now;
        this.drop = null;
        return true;
    }

    // (For the tests.)
    state() {
        const [who, from, to] = this.legs[this.leg], p = this.kids[who];
        return { leg: this.leg, who: p?.who, from, to, stage: this.stage, x: p?.x, dir: p?.dir, blocking: !!p?.blocking,
                 startle: this.startle !== undefined, scoop: this.scoop !== undefined, fruit: !!this.fruit, carrying: !!this.fruitOn,
                 visible: this.kids.map(q => !!q?.sprite.visible), ajar: [...this.ajar], y: p?.sprite.y };
    }
}
