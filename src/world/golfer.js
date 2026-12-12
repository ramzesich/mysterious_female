// Deck 9's golfer in the midship stairs' lobby, in place of the man with the deck plan (part 11's deck 9, item 6; the user,
// 2026-12-12: "Let's think what we can place there instead of him. Something more unique and interesting"; OU the classic
// golfer, PO his look: a tartan cap, a yellow polo, tartan trousers). A `QUEUES` line of one (tools/population.py
// `haz_golfer_9`): he stands at 103.4 m facing aft and putts a ball along the carpet into a paper cup lying on its side at
// 105.8 m (PK: one ball, fetched): his putt, the ball's roll into the cup's mouth, up to carrying the putter, his walk to
// the cup, his bend for the ball, his walk back, down to address with the ball dropped at his feet; one clock, each frame set
// from it. In her way (PB): run into, he bounces her (10f); a hop clears him; with a load near, or at her "Excuse me!", his
// back to her, the round held. His ball rolling is her slip (OY, scenario 1: `golfball`); a hop clears it. Her dash (PD):
// startled, his putter up, fumbled, caught (`juggle`). A tangerine (PH, the user: "She can slip on the rolling tangerine.
// The tangerine stays there for her to pick up (not when rolling). This doesn't make him passable"; and "He could putt the
// ball and the tangerine one after the other, no need to bend and take it into his hands"): reaching him at his spot, it
// drops at his putter's head beside his ball, a little nearer us; he putts his ball, lines up again and putts the
// tangerine; it rolls short of the cup, her slip while it rolls, and lies there, hers again; then he fetches his ball. His
// pictures: assets/source/people/golfer-raw/ (the ball and cup: build_golf.py).

import { Queue } from './hazards.js';
import { GOLFER as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const here = (s, d) => s.route === 'inside' && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 900 && Math.abs(s.player.y - d.y) < 300;

export class Golfer extends Queue {
    constructor(world, def) {
        super(world, def);
        const s = this.scene, p = this.people[0];
        this.home = def.x0;
        this.cupX = def.x1 - 1;                     // the cup's left edge (its mouth) at the line's aft end
        this.ballEnd = this.cupX + C.band;            // the ball's left edge there: wholly behind the cup's wall
        this.ballRest = this.home + C.ballAt;       // its left edge at his putter's head, at address
        const depth = p ? p.depth0 : s.DEPTH.props;
        // (The cup 1 px into the floor's edge: the user, 2026-12-12, "Move the cup 1px down". Its mouth under the ball, its
        // body over it, so the ball rolls into the opening; both under him, whose hand goes into it.)
        this.mouth = s.add.image(this.cupX, def.y + 2, 'golf-cup-mouth').setOrigin(0, 1).setDepth(depth - 0.003);
        this.body = s.add.image(this.cupX, def.y + 2, 'golf-cup-body').setOrigin(0, 1).setDepth(depth - 0.001);
        this.ball = s.add.image(this.ballRest, def.y + 1, 'golf-ball').setOrigin(0, 1).setDepth(depth - 0.002);
        world.add([this.mouth, this.ball, this.body]);
        this.ballState = 'rest';                    // rest (at his feet), rolling, in (the cup), held (his hand)
        this.phase = 'address';
        this.k = 0;
        if (p) {
            p.dir = 1;
            p.x = this.home;
            world.people.place(p);
        }
    }

    // Her cry: only "Excuse me!" with a load turns him (her D with her hands free is her dash: `dashed`).
    heard() {
        if (!this.world.carry || !this.world.hears(this.home, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // In her dash she is through him: his juggle (once a dash; not again until it is over).
    dashed(p, time) {
        if (this.jug !== undefined || time < (this.jugAgain ?? 0)) return;
        this.jug = 0;
        sfx.at(p.x, this.def.y).oh();
    }

    // A tangerine at his feet or thrown into his reach, while he stands at his spot (at address, putting, watching his ball
    // go): his, to putt after his ball (PH).
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0];
        if (!p || !nearby(s, d) || t.route !== 'inside' || this.fruit || !['address', 'putt', 'watch'].includes(this.phase)) return false;
        if (!s.loose.near(t, p.x + C.reachX, d.y - 30, C.reachW, 31, 'inside')) return false;
        const img = s.loose.claim(t);
        img.setDepth(p.depth0 - 0.0015);
        // (Thrown, it reaches him in the air: it glances off him and drops at his putter's head (it hung in the air where
        // it reached him at first: the user's screenshot, 2026-12-12). Lying, it rolls there.)
        this.fruit = { img, state: 'falling', vy: 0, bounced: false };
        sfx.at(p.x, d.y).take();
        return true;
    }

    // The frame of a clip at `k` ms (its fps the cast's), or null once it is over.
    clipFrame(clip, k, back = false) {
        const p = this.people[0], A = p.meta.anims[clip], fps = p.meta.fps?.[clip] ?? 10;
        const i = Math.floor(k * fps / 1000);
        if (i >= A.length) return null;
        return { frame: A[back ? A.length - 1 - i : i], i };
    }

    // The fruit's picture lying on his floor: 1 px lower than a loose one lies elsewhere, its lowest row on the row of his
    // soles and his ball (he is 1 px lower than his sheet; the user, 2026-12-12: "Why is tangerine hovering above the
    // ground level?").
    fruitY() {
        const h = this.scene.textures.get('tangerine').getSourceImage().height;
        return this.def.y - 10 + 0.6 * h + 1;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.people[0];
        if (!p || !nearby(s, d)) return;
        if (s.mode !== 'play' || s.route !== 'inside' || s.viewing) this.graceUntil = time + 1000;
        const ms = dt * 1000;
        this.roll(ms, time);
        let frame = p.meta.stand;
        p.moving = 0;
        // Her dash: his juggle, the round held.
        if (this.jug !== undefined) {
            const f = this.clipFrame('juggle', this.jug);
            this.jug += ms;
            if (f) {
                this.show(p, f.frame, false);
                return;
            }
            delete this.jug;
            this.jugAgain = time + C.againMs;
        }
        // A load near, or "Excuse me!": his back to her, the round held.
        const yields = (this.world.carry && here(s, d) && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < 62)
            || time < (this.criedUntil ?? 0);
        p.aside = yields;
        if (yields) {
            this.show(p, p.meta.back ?? p.meta.stand, false);
            return;
        }
        this.k += ms;
        frame = this.step(p, time, ms) ?? frame;
        this.show(p, frame, true, time);
    }

    show(p, frame, blocking, time) {
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
        p.blocking = blocking;
        if (blocking) this.hold(p, time);
    }

    // His round, one phase at a time; the frame now.
    step(p, time, ms) {
        const d = this.def, s = this.scene, k = this.k, A = p.meta.anims;
        const next = (phase) => { this.phase = phase; this.k = 0; };
        switch (this.phase) {
            case 'address':
                p.dir = 1;
                if (k >= C.address) next('putt');
                return p.meta.stand;
            case 'putt':
            case 'tPutt': {
                const f = this.clipFrame('putt', k);
                // (The ball, or the tangerine, off his putter's head as it comes through: `hit`, the clip's frame.)
                if (f && f.i >= C.hit && !this.struck) {
                    this.struck = true;
                    sfx.at(p.x, d.y).knock();
                    if (this.phase === 'putt') Object.assign(this, { ballState: 'rolling', rollT: 0 });
                    else Object.assign(this.fruit, { state: 'rolling', rollT: 0 });
                }
                if (f) return f.frame;
                this.struck = false;
                next(this.phase === 'putt' ? 'watch' : 'tWatch');
                return p.meta.stand;
            }
            case 'watch':
                // He watches his ball go, then a beat; a tangerine at his putter's head he putts next, before he goes.
                if (this.fruit) {
                    if (this.fruit.state !== 'lying') this.k = 0;
                    else if (k >= C.watch) next('tPutt');
                } else if (this.ballState !== 'in') this.k = 0;
                else if (k >= C.watch) next('up');
                return p.meta.stand;
            case 'tWatch':
                // It comes to rest short of the cup and is hers; then his ball, as ever.
                if (!this.fruit) next('watch');
                return p.meta.stand;
            case 'up': {
                const f = this.clipFrame('up', k);
                if (f) return f.frame;
                next('walkOut');
                return A.up[A.up.length - 1];
            }
            case 'walkOut':
            case 'walkBack': {
                const out = this.phase === 'walkOut', to = out ? this.cupX + C.fetch : this.home;
                p.dir = out ? 1 : -1;
                const v = d.v * 48, her = s.player;
                // (He never walks into her standing in his way: he waits, 40 px short; people-rules 19.)
                const ahead = (her.x - p.x) * p.dir;
                const blocked = here(s, d) && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < 40 && Math.abs(her.body.velocity.x) < 20;
                const step = blocked ? 0 : Math.min(Math.abs(to - p.x), v * this.k / 1000);
                this.k = 0;
                if (blocked) return A.walk[0];
                p.x += Math.sign(to - p.x) * step;
                p.moving = p.dir * v;
                this.walked = (this.walked ?? 0) + step;
                if (Math.abs(to - p.x) < 0.5) {
                    p.x = to;
                    next(out ? 'pick' : 'down');
                    if (!out) p.dir = 1;
                    return A.walk[0];
                }
                // (Paced by his planted foot: a frame each `slide` px walked, so his shoes never slide.)
                return A.walk[Math.floor(this.walked / C.slide) % A.walk.length];
            }
            case 'pick': {
                const f = this.clipFrame('pick', k);
                if (f && f.i >= C.take && this.ballState === 'in') this.ballState = 'held';
                if (f) return f.frame;
                next('walkBack');
                return A.walk[0];
            }
            case 'down': {
                // Back to address, the ball let go at his putter's head.
                const f = this.clipFrame('up', k, true);
                if (f && f.i >= C.drop && this.ballState === 'held') {
                    this.ballState = 'rest';
                    sfx.at(p.x, d.y).plop();
                }
                if (f) return f.frame;
                next('address');
                return p.meta.stand;
            }
        }
        return p.meta.stand;
    }

    // The ball and the tangerine on the floor: their roll, the cup, her slip on them while they roll.
    roll(ms, time) {
        const s = this.scene, d = this.def;
        const ball = this.ball;
        ball.setVisible(this.ballState === 'rest' || this.ballState === 'rolling' || this.ballState === 'in');
        if (this.ballState === 'rest') ball.setPosition(this.ballRest, d.y + 1);
        if (this.ballState === 'rolling') {
            this.rollT += ms;
            const u = Math.min(1, this.rollT / C.roll);
            // (Slowing, still rolling as it reaches the rim: in, not crept up to.)
            const x = this.ballRest + (this.ballEnd - this.ballRest) * (u - 0.3 * u * u) / 0.7;
            ball.setPosition(Math.round(x), d.y + 1);
            this.slip(x + 3, (this.ballEnd - this.ballRest) * (1 - 0.6 * u) / 0.7 / C.roll * 1000);
            if (u >= 1) {
                this.ballState = 'in';
                sfx.at(this.cupX, d.y).plop();
            }
        }
        const f = this.fruit;
        if (!f) return;
        const img = f.img;
        if (f.state === 'falling') {
            // Down to the floor, glancing off him to his putter's head beside his ball (it fell at his heels, behind him,
            // at first), a little bounce, and it lies there.
            const tx = this.ballRest + 3;
            img.setX(img.x + (tx - img.x) * Math.min(1, 8 * ms / 1000));
            f.vy += C.fall * ms / 1000;
            const y = img.y + f.vy * ms / 1000;
            if (y >= this.fruitY()) {
                img.setY(this.fruitY());
                if (!f.bounced && f.vy > 120) {
                    f.bounced = true;
                    f.vy = -f.vy * 0.3;
                    sfx.at(img.x, d.y).plop();
                } else {
                    f.state = 'lying';
                    img.setX(tx);
                }
            } else img.setY(y);
            return;
        }
        if (f.state === 'lying') return;
        if (f.state === 'held') {
            img.setVisible(false);
            return;
        }
        img.setVisible(true);
        if (f.state === 'rolling') {
            f.rollT += ms;
            const u = Math.min(1, f.rollT / C.fruitRoll);
            // (It rolls badly, a tangerine: slows to a stop well short of the cup.)
            const dx = C.fruitGoes * (1 - (1 - u) * (1 - u));
            const x = this.ballRest + 3 + dx;
            img.setPosition(Math.round(x), this.fruitY()).setAngle(dx / 4 * 180 / Math.PI);
            this.slip(x, C.fruitGoes * 2 * (1 - u) / C.fruitRoll * 1000);
            if (u >= 1) {
                // At rest: a loose tangerine like any other, hers to pick up.
                const at = { x: Math.round(x), y: Math.round(this.fruitY()), route: 'inside' };
                img.destroy();
                this.fruit = null;
                s.loose.make(at, true);
            }
        }
    }

    // Running onto it while it rolls, she slips (scenario 1), as on the casino's chips; with a load, a spill.
    slip(x, speed) {
        const s = this.scene, her = s.player, d = this.def;
        if (s.mode !== 'play' || s.route !== 'inside' || speed < 2) return;
        const onFloor = her.body.blocked.down || her.body.touching.down;
        if (!onFloor || Math.abs(her.y - d.y) >= 3 || Math.abs(her.x - x) >= PLAYER.bodyWidth / 2 + 3) return;
        if (this.scene.time.now < (this.slipAgain ?? 0)) return;
        this.slipAgain = this.scene.time.now + 1500;
        if (this.world.carry) this.world.carryBox.spill(x, false, 'golfball');
        else if (s.lungeSafe()) this.world.lunged('golfball', x);
        else {
            sfx.slip();
            s.scareContact(her.x - Math.sign(her.body.velocity.x || 1) * 10, 'golfball');
        }
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, phase: this.phase, blocking: !!p.blocking, aside: !!p.aside, juggling: this.jug !== undefined,
                 ball: this.ballState, ballX: this.ball.x, cupX: this.cupX, fruit: this.fruit?.state ?? null,
                 fruitX: this.fruit?.img.x ?? null, frame: p.sprite.frame.name };
    }
}
