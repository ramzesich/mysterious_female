// The gym's man with the barbell (deck 11, 100.4 m; the user, 2026-12-17: "Let's make him an obstacle too", 11EK, his legs 11ET). He lifts a long barbell from the
// floor over his head and sets it down again, right across her way, on a plain round: on the floor `BARBELL.low` ms (its plates, knee-high, stop her; she can
// hop them), up by way of his shoulders, held over his head (she runs under it), down. **Run into on its way, she has it in both hands and goes up with it** (49),
// kicking; down again she lets go and sits down dizzy. He never notices. **Her cry** (with her dash, or "Excuse me!!!" with a load; the user): he starts and
// snatches it up from wherever it is. **A tangerine** (the user): the bar held up in one hand, he eats with the other, her way free meanwhile. Until the catch.
// His pictures, the bar's height in each and hers on it: tools/build_gym.py, assets/source/gym/README.md. The barbell is in his pictures.

import { PLAYER, BARBELL as C, GAGS } from '../config.js';
import { sfx } from '../sfx.js';

const up = n => Array.from({ length: n }, (_, i) => i), BITES = ['tangerine', 'tangerine-bit1', 'tangerine-bit2'];

export class Barbell {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH, m = s.cache.json.get('barbell-meta');
        this.world = world;
        this.scene = s;
        this.def = def;                     // { id, x: his middle, y }
        this.m = m;
        this.pic = s.add.sprite(def.x - m.w / 2, def.y - (m.h - 4), 'barbell', 0).setOrigin(0).setDepth(D.player - 0.02);
        world.add([this.pic]);
        s.behindShell(this.pic, def.x, def.y);
        this.now = ['lift', 0];
        this.left = 0;
        this.go('low', [[['lift', 0], C.low]]);
        this.hitAt = 0;
        this.gag = null;
        this.fruit = null;
        // Its plates on the floor: in her way, to hop.
        for (const side of [-1, 1]) {
            const zone = s.add.zone(def.x + side * C.plate[0], def.y, C.plate[1], C.plate[2]).setOrigin(0.5, 1);
            s.physics.add.existing(zone, true);
            world.solids.push({ id: `${def.id}-${side}`, route: 'inside', items: [], zone, through: true, open: () => this.gone || !!this.gag || this.mode !== 'low' });
        }
    }

    // --- His round: a list of [picture, ms], and what it is -------------------------------------------

    go(mode, list) {
        this.mode = mode;
        this.list = list;
        this.left = 0;
    }

    next() {
        const lift = (seq, ms) => seq.map(i => [['lift', i], Array.isArray(ms) ? ms[i] : ms]);
        const d = this.def;
        switch (this.mode) {
            case 'low':
                sfx.at(d.x, d.y).heave();
                return this.go('up', lift(up(9).slice(1), C.up));
            case 'up': case 'hoist': case 'snatch': case 'ate': {
                const kick = this.mode === 'hoist';
                if (this.fruit && !kick) return this.toHand();
                if (this.mode === 'ate') return this.go('down', lift([8, 7, 4, 3, 2, 1], C.down));
                return this.go(kick ? 'kick' : 'held', up(C.holds).map(i => [['hold', i % 8], C.holdMs]));
            }
            case 'shift':
                return this.go('eat', up(24).map(i => [['bite', i % 8], C.biteMs]));
            case 'eat':
                this.fruit.img.destroy();
                this.fruit = null;
                return this.go('ate', [3, 2, 1, 0].map(i => [['shift', i], C.shiftMs]));
            case 'held': case 'kick':
                // (With her on it, his dip at the shoulders, whose bar is where her hands have it.)
                return this.go(this.mode === 'kick' ? 'drop' : 'down', lift([8, 7, this.mode === 'kick' ? 5 : 4, 3, 2, 1], C.down));
            default:                        // down, drop: on the floor
                sfx.at(d.x, d.y).barDown();
                return this.go('low', [[['lift', 0], this.mode === 'drop' ? C.rest : C.low]]);
        }
    }

    // One hand to the bar's middle, the other down to his waist, palm up.
    toHand() {
        this.go('shift', up(5).slice(1).map(i => [['shift', i], C.shiftMs]));
    }

    step(ms) {
        this.left -= ms;
        while (this.left <= 0) {
            if (!this.list.length) this.next();
            const [pic, t] = this.list.shift();
            this.now = pic;
            this.left += t;
        }
        this.pic.setFrame(this.m.clips[this.now[0]][0] + this.now[1]);
    }

    // The bar's height over the floor now.
    get h() {
        return this.m.bar[this.now[0]][this.now[1]];
    }

    // Up from wherever it is (`quick`: past his shoulders with no dip).
    raise(mode, ms) {
        const i = this.now[0] === 'lift' ? this.now[1] : 8;
        this.go(mode, up(9).filter(k => k >= i && (mode === 'hoist' ? k !== 4 : k < 5 || k > 6)).map(k => [['lift', k], ms]));
    }

    // It is over his head, or on its way there at a cry: nothing of it is in her way.
    get free() {
        return this.mode === 'held' || this.mode === 'snatch' || this.mode === 'shift' || this.mode === 'eat' || this.mode === 'ate';
    }

    heard() {
        const d = this.def;
        if (this.gone || this.gag || !this.world.hears(d.x, d.y)) return;
        if (this.mode === 'held') return this.go('held', up(C.holds).map(i => [['hold', i % 8], C.holdMs]));
        if (this.free) return;
        sfx.at(d.x, d.y).heave();
        this.raise('snatch', C.snatchMs);
    }

    lunged(kind) {
        return kind === 'barbell';
    }

    update(dt, time) {
        const s = this.scene, d = this.def;
        if (this.world.cond('flag:catch')) {
            if (!this.gone) {
                this.gone = true;
                this.pic.setVisible(false);
                this.fruit?.img.destroy();
                this.fruit = null;
            }
            return;
        }
        if (Math.abs(s.player.x - d.x) > 900 || Math.abs(s.player.y - d.y) > 300) return;
        if (s.mode !== 'play' && !this.gag || s.route !== 'inside' || s.viewing) this.graceUntil = time + 1000;
        this.step(dt * 1000);
        if (this.fruit) this.hand(dt);
        if (this.gag) this.play(time);
        else this.meet(time);
    }

    // --- She and the bar --------------------------------------------------------------------------------

    meet(time) {
        const s = this.scene, her = s.player, d = this.def, h = this.h;
        if (this.free || this.mode === 'low' || h >= C.over) return;
        if (s.mode !== 'play' || s.route !== 'inside' || s.gagPending || s.holding || s.viewing || time < this.hitAt || time < (this.graceUntil ?? 0)) return;
        const feet = d.y - her.y, head = feet + (her.body?.height ?? PLAYER.bodyHeight), dx = her.x - d.x, off = Math.abs(dx);
        if (feet < -4 || feet > h + C.forgive || head < h - C.forgive || off > (feet > 10 && s.grounded ? C.reach + 10 : C.reach) || s.lungeSafe() || s.isSafe()) return;
        this.hitAt = time + 1500;
        const vx = her.body.velocity.x, dir = Math.abs(vx) > 10 ? Math.sign(vx) : her.flipX ? -1 : 1;
        if (this.world.carry) return this.world.carryBox.spill(her.x, false, 'barbell');
        s.scareContact(her.x + dir, 'barbell', { ride: { now: true, play: done => this.caught(off < 10 ? -dir : Math.sign(dx), done), show: () => this.tidy() } });
    }

    // Her gag (49, `thingGag`): the bar in both her hands on the side she came from, up with it and down again, everything from its height.
    caught(side, done) {
        const s = this.scene, her = s.player, d = this.def, A = s.cache.json.get('her-mishaps-meta').anims;
        const pic = s.add.sprite(her.x, her.y, 'her-mishaps', A['bar-up'][0]).setOrigin(0.5, 1).setDepth(her.depth).setFlipX(side > 0);
        s.worldLayer.add(pic);
        s.behindShell(pic, d.x, d.y);
        this.gag = { t0: s.time.now, x0: her.x, up0: Math.max(0, d.y - her.y), x: d.x + side * C.grip, pic, A, done };
        sfx.at(her.x, d.y).heave();
        this.raise('hoist', C.hoistMs);
        this.play(s.time.now);
    }

    play(time) {
        const s = this.scene, g = this.gag, d = this.def, G = GAGS.barbell, u = time - g.t0, h = this.h, H = this.m.her, e = Math.min(1, u / G.easeMs);
        const x = Math.round(g.x0 + (g.x - g.x0) * e);
        let y = d.y + PLAYER.sink, f;
        if (g.sat === undefined && this.mode === 'drop' && h <= H.up[0]) {
            g.sat = time;
            sfx.at(g.x, d.y).oh();
        }
        if (g.sat === undefined) {
            const kick = h > C.kickAt, i = kick ? Math.floor(u / G.kickMs) % 8 : H.up.reduce((b, v, k) => (Math.abs(v - h) < Math.abs(H.up[b] - h) ? k : b), 0);
            f = g.A[kick ? 'bar-kick' : 'bar-up'][i];
            y -= Math.max(0, h - H[kick ? 'kick' : 'up'][i], g.up0 * (1 - e));
            if (kick && !g.cried) {
                g.cried = true;
                sfx.yelp();
            }
        } else {
            const n = Math.floor((time - g.sat) / G.sitMs), last = g.A['bar-sit'].length - 1;
            f = g.A['bar-sit'][Math.min(n, last)];
            if (n >= 3 && !g.thumped) {
                g.thumped = true;
                sfx.at(g.x, d.y).thump();
            }
            // (On into her own dazed sit, whose picture its last frame is.)
            if (n > last && !g.dazed) {
                g.dazed = true;
                g.pic.setTexture('her').setOrigin(0.5, 1).play('her-dazed-sit-plain');
            }
            if (g.dazed) y = d.y + G.dazedPx;
            if (time - g.sat > G.sitMs * (last + 1) + G.dazedMs && !g.ended) {
                g.ended = true;
                g.done();
            }
        }
        if (!g.dazed) g.pic.setFrame(f);
        g.pic.setPosition(x, Math.round(y));
        const her = s.player;
        her.body.x += x - her.x;
        her.x = x;
    }

    tidy() {
        this.gag?.pic.destroy();
        this.gag = null;
    }

    // --- A tangerine --------------------------------------------------------------------------------------

    // Thrown at him or lying at his feet: his as soon as a hand of his is free.
    offered(t) {
        const s = this.scene, d = this.def;
        if (this.gone || this.gag || this.fruit || t.route !== 'inside' || Math.abs(s.player.y - d.y) > 200 || !s.loose.near(t, d.x, d.y - 29, C.take, 31, 'inside')) return false;
        const img = s.loose.claim(t).setDepth(this.pic.depth + 0.001);
        this.fruit = { img, vy: 0, k: 0 };
        sfx.at(d.x, d.y).take();
        // (Going up already, or his hand on its way back to the bar, it waits by him.)
        if (this.mode === 'held') this.toHand();
        else if (!this.free && this.mode !== 'up') this.raise('snatch', C.snatchMs);
        return true;
    }

    // Where it is: down to the floor by him until his hand is free, up into his palm, at his fist in each picture of his eating.
    hand(dt) {
        const q = this.fruit, d = this.def, at = i => [d.x - this.m.w / 2 + C.hand[i][0], d.y - (this.m.h - 4) + C.hand[i][1]];
        if (this.mode === 'shift') {
            q.from ??= [q.img.x, q.img.y];
            q.k = Math.min(1, q.k + dt * 1000 / (4 * C.shiftMs));
            const [x, y] = at(0);
            q.img.setPosition(q.from[0] + (x - q.from[0]) * q.k, q.from[1] + (y - q.from[1]) * q.k - 10 * 4 * q.k * (1 - q.k));
        } else if (this.mode === 'eat') {
            const n = 24 - this.list.length - 1, bite = Math.floor(n / 8), i = n % 8, eaten = bite + (i >= 4 ? 1 : 0), [x, y] = at(i);
            if (i === 3 && q.bite !== bite) {
                q.bite = bite;
                sfx.at(d.x, d.y).munch();
            }
            if (eaten < BITES.length) q.img.setTexture(BITES[eaten]);
            q.img.setVisible(eaten < BITES.length).setPosition(Math.round(x), Math.round(y));
        } else if (q.img.y < d.y - 4) {
            q.vy += 900 * dt;
            q.img.y = Math.min(d.y - 4, q.img.y + q.vy * dt);
        }
    }

    // (For the tests.)
    state() {
        const g = this.gag;
        return { mode: this.mode, pic: this.now, h: this.h, free: this.free, gone: !!this.gone, fruit: this.fruit && { x: this.fruit.img.x, y: this.fruit.img.y },
                 gag: g && { sat: g.sat !== undefined, dazed: !!g.dazed, x: g.pic.x, y: g.pic.y, sheet: g.pic.texture.key, frame: g.pic.frame.name } };
    }
}
