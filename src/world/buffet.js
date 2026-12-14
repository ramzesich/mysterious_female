// The Garden Café's buffet on deck 11 (the user, 2026-12-14; part 11's row 34, docs/part-11-round-3-log.md: "Put various food stalls there, by the walls,
// and they would turn with their backs to the screen in order to inspect the stalls, pick up food dishes for their trays. This is to be implemented
// randomly, out of sync between them"; "One way, from the stalls to some place where they are dispersed to the sitting tables"). Its six passengers
// (`haz_queue`, tools/population.py `BUFFET`) come out from behind the forward lattice screen one by one, each with their tray, walk aft along the five
// stalls at 0.7 m/s and go in behind the aft screen, to the tables; a while later each is at the forward one again (aft to forward until the room was
// mirrored, the user, 2026-12-14, 11BA: she comes in from the pool, as they now go). At each stall each of them, six times in
// ten, turns their back to us for 2 to 4.5 s and reaches at it, then walks on: every draw their own. **At a stall they are out of her lane**, washed as the
// props, and she passes in front of them; **walking they hold her back**, the one line on board that only holds (the user), and she hops them one by one.
// Nobody walks through anybody: a walker passes in front of whoever stands at a stall and never stops at one that is taken; someone leaves a stall only
// when no walker is within a metre, nor she. Her cry, her dash and a load of hers as for every line (`Queue`); a tangerine turns the one it reaches, their
// hands full. And the café's four diners, each a loop of one picture at their table.

import { Queue } from './hazards.js';
import { BUFFET as C } from '../config.js';

const near = (s, d, px = 900) => Math.abs(s.player.x - d.x) < px && Math.abs(s.player.y - d.y) < 300;

export class Buffet extends Queue {
    constructor(world, def) {
        super(world, def);
        const D = this.scene.DEPTH;
        // Which way they walk (1: aft), the screens they come out from and go in behind, the stalls in that order.
        const way = this.way = def.way;
        [this.from, this.to] = way > 0 ? [def.x0, def.x1] : [def.x1, def.x0];
        this.stalls = [...def.buffet].sort((a, b) => (a - b) * way);
        this.walkAt = D.props + 0.04;               // (under the screens, which stand at + 0.045, and under a tangerine on the floor)
        this.stallAt = D.props + 0.03;
        // At first as if they had been at it a while: two at stalls, two on their way, two behind the first screen.
        this.people.forEach((p, i) => {
            p.dir = way;
            this.plan(p);
            if (i === 1 || i === 4) this.hide(p, 600 + i * 900);
            else if (i === 0 || i === 2) {
                const k = i ? 2 : 4;
                p.x = this.stalls[k];
                this.stand(p, k, Phaser.Math.Between(...C.stand));
                p.stops = p.stops.filter(q => q > k);
            } else {
                p.x = i === 3 ? (this.stalls[0] + this.stalls[1]) / 2 : (this.stalls[2] + this.stalls[3]) / 2;
                p.at = 'walk';
                p.stops = p.stops.filter(k => (this.stalls[k] - p.x) * way > 0);
            }
            world.people.place(p);
        });
    }

    // Which stalls they will stop at this time round.
    plan(p) {
        p.stops = this.stalls.map((_, k) => k).filter(() => Math.random() < C.stops);
    }

    // Behind the screen they come out from, out of sight, for `ms`.
    hide(p, ms) {
        Object.assign(p, { at: 'behind', x: this.from, left: ms });
    }

    stand(p, k, ms) {
        Object.assign(p, { at: 'stall', stall: k, left: ms, reachIn: Phaser.Math.Between(200, 700) });
        p.reaching = false;
    }

    // A tangerine reaches only someone who can be seen.
    offered(t) {
        const all = this.people;
        this.people = all.filter(p => p.at !== 'behind' && p.sprite.alpha > 0);
        const took = super.offered(t);
        this.people = all;
        return took;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, way = this.way;
        if (!near(s, d, 1300)) return;
        const ms = dt * 1000, here = s.route === 'inside' && s.mode === 'play' && Math.abs(her.y - d.y) < 100, level = here && Math.abs(her.y - d.y) < 60;
        // For a load of hers, at her cry or through a dash they turn aside and the walkers all stand still meanwhile, as they did (the user, 2026-11-19).
        const yieldsAt = p => p.at === 'walk' && ((!!this.world.carry && level && Math.abs(her.x - p.x) < 62) || time < (this.criedUntil ?? 0));
        const still = this.people.some(yieldsAt);
        const walkers = this.people.filter(p => p.at === 'walk');
        const clear = (x, by) => !walkers.some(q => Math.abs(q.x - x) < by);
        for (const p of this.people) {
            if (p.at !== 'behind' && this.busy(p, time)) {
                p.sprite.setAlpha(1).setDepth(this.stallAt);
                continue;
            }
            let walking = false;
            if (p.at === 'behind') {
                p.left -= ms;
                // (Out only with room ahead, and not into her standing right at the screen's edge.)
                if (p.left <= 0 && !still && clear(this.from + way * C.apart / 2, C.apart) && !(level && Math.abs(her.x - (this.from + way * 46)) < 22)) {
                    p.at = 'walk';
                    this.plan(p);
                    walkers.push(p);
                }
            } else if (p.at === 'stall') {
                p.left -= ms;
                if (p.left <= 0 && !still && clear(p.x, C.apart) && !(level && Math.abs(her.x - p.x) < 34)) {
                    p.at = 'walk';
                    walkers.push(p);
                }
            } else if (!still) {
                p.x += way * d.v * 48 * dt;
                walking = true;
                const k = p.stops[0];
                if (k !== undefined && (p.x - this.stalls[k]) * way >= 0) {
                    p.stops.shift();
                    if (!this.people.some(q => q !== p && q.at === 'stall' && q.stall === k)) {
                        p.x = this.stalls[k];
                        this.stand(p, k, Phaser.Math.Between(...C.stand));
                    }
                }
                if ((p.x - this.to) * way >= 0) this.hide(p, Phaser.Math.Between(...C.behind));
            }
            p.aside = yieldsAt(p);
            p.sprite.setAlpha(p.at === 'behind' ? 0 : 1).setDepth(p.at === 'stall' || p.aside ? this.stallAt : this.walkAt);
            if (p.at === 'stall') this.reach(p, ms);
            else if (p.aside) {
                p.sprite.anims.stop();
                p.sprite.setFrame(p.meta.back ?? p.meta.stand);
            } else if (!(walking && P.anim(p, 'walk'))) {
                p.sprite.anims.stop();
                p.sprite.setFrame(p.meta.stand);
            }
            p.moving = walking ? way * d.v * 48 : 0;
            P.place(p);
            // (Their back's pictures are never mirrored: the hand that reaches is the one the picture has.)
            if (p.at === 'stall' || p.aside) p.sprite.setFlipX(false);
            p.blocking = p.at === 'walk' && !p.aside && p.x < d.x1 - 34 && p.x > d.x0 + 34;
            this.hold(p, time);
        }
    }

    // At a stall, their back to us: now and then a reach at it, else still.
    reach(p, ms) {
        const A = p.meta.anims.reach, sp = p.sprite, back = p.meta.back ?? p.meta.stand;
        sp.anims.stop();
        if (p.reaching === false) {
            p.reachIn -= ms;
            sp.setFrame(back);
            // (Not begun when it could not be finished before they go.)
            if (p.reachIn <= 0 && A && p.left > C.reachMs * A.length) p.reaching = 0;
            return;
        }
        p.reaching += ms;
        const i = Math.floor(p.reaching / C.reachMs);
        if (i >= A.length) {
            p.reaching = false;
            p.reachIn = Phaser.Math.Between(...C.rest);
            sp.setFrame(back);
        } else sp.setFrame(A[i]);
    }

    // (For the playtests.)
    state() {
        return this.people.map(p => ({ id: p.id, at: p.at, x: Math.round(p.x), stall: p.at === 'stall' ? p.stall : null, aside: !!p.aside,
                                       blocking: !!p.blocking, shown: p.sprite.alpha > 0, reaching: p.at === 'stall' && p.reaching !== false }));
    }
}

// One of the café's four diners (the user, 2026-12-14: "Two contrasts", the big man and his heap, the thin elderly lady and her one leaf of lettuce; and by Washie's
// door "Dessert and the dieter", a boy and his sundae, a man in gym clothes and his one banana): a loop of one picture with the food, over the table they sit at,
// washed 12% (tools/build_cafe.py). In the background: nothing of hers reaches them.
export class Diner {
    constructor(world, def) {
        const s = this.scene = world.scene;
        this.def = def;
        const m = s.cache.json.get('cafe-meta').diners;
        this.steps = m[def.who];
        this.first = m.rows.indexOf(def.who) * m.cols;
        this.round = this.steps.reduce((sum, [, ms]) => sum + ms, 0);
        // (Their table's middle is their cell's, the floor on its row 72.)
        this.img = s.add.image(def.x, def.y + 8, 'cafe-diners', this.first).setOrigin(0.5, 1).setFlipX(!!def.flip).setDepth(s.DEPTH.decor + 0.18);
        world.add([this.img]);
    }

    update(dt, time) {
        if (!near(this.scene, this.def)) return;
        let t = time % this.round, i = 0;
        while (t >= this.steps[i][1]) t -= this.steps[i++][1];
        this.img.setFrame(this.first + this.steps[i][0]);
    }
}
