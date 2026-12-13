// Deck 10's man photographing the dome (the atrium's gallery, 84.5 to 89.5 m; the Refinement session, the user, 2026-12-13:
// 10AE "the plan, made to read", 10AJ the long lens; every picture and clip approved). Facing the dome (aft) the whole time,
// never mirrored: at his aft end he raises the camera, leans back and shuffles backwards, not looking where he goes; at his
// forward end he holds still, takes the picture (a click, no flash), lowers the camera to his belt and walks back, and
// begins again. Run into, he bounces her (10f, the line's own); a hop clears him. She standing in his way: he never backs
// into her, a step short of her he stops, takes his picture there and walks back; walking back he stops and raises the camera
// where he is. Her dash: through him, and he nearly topples, an arm circling, then on as he was. A tangerine thrown at him
// bounces up off him, he drops the camera to his belt, catches it and eats it, out of her way meanwhile. A load near, or "Excuse me!", his
// back to her a while. His frames are set from one clock, as the guest of 10230's. A `QUEUES` line of one
// (tools/population.py `haz_domeman_10`, `domeman`); his pictures: assets/source/people/domeman-raw/ (README.md, setup.py).

import { Queue } from './hazards.js';
import { DOMEMAN as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

// (Where he is in her way; the camera at his eye, or on its way to it.)
const IN_WAY = ['raise', 'shuffle', 'aim', 'lower', 'walk'];
const UP = ['raise', 'shuffle', 'aim'];

export class DomeMan extends Queue {
    constructor(world, def) {
        super(world, { ...def, reach: C.reach, over: C.over });
        const p = this.people[0];
        this.stage = 'shuffle';      // 'raise', 'shuffle', 'aim' (still, the click), 'lower', 'walk'; 'topple' (her dash), 'back' (a
                                     // load, her cry), 'take' (a tangerine: the camera down, his hand out), 'eat', 'after'
        this.t0 = world.scene.time.now;
        p.x = def.x1;
        p.dir = 1;
        this.from = p.x;
        this.show(this.lean());
    }

    show(frame) {
        const p = this.people[0];
        p.dir = 1;                   // (the dome is aft of him: never mirrored)
        this.world.people.place(p);
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    anims() {
        return this.people[0].meta.anims;
    }

    // His lean, the camera up: the shuffle's first frame.
    lean() {
        return this.anims().shuffle[0];
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
        this.from = this.people[0].x;
        this.clicked = false;
    }

    // Some frames once, then `then`.
    play(stage, frames, fps, time, then) {
        this.go(stage, time);
        this.frames = frames;
        this.fps = fps;
        this.then = then;
    }

    raise(time) {
        this.play('raise', [...this.anims().lower].reverse(), C.lowerFps, time, 'shuffle');
    }

    // She stands in his way, this near on the side he goes to.
    blockedBy(side, near) {
        const s = this.scene, her = s.player, d = this.def, ahead = (her.x - this.people[0].x) * side;
        return s.mode === 'play' && s.route === (d.route ?? 'inside') && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < near
            && Math.abs(her.body.velocity.x) < 20;
    }

    browse(dt, time) {
        const s = this.scene, p = this.people[0], d = this.def, her = s.player, A = this.anims();
        // (Far off he stands still: on from where he was.)
        if (this.last && time - this.last > 400) {
            this.t0 += time - this.last;
            if (this.struck) this.struck += time - this.last;
        }
        this.last = time;
        p.moving = 0;
        // (With a tangerine washed evenly from its reaching him until the camera is up again, as he is while he eats.)
        p.washBy = ['take', 'after'].includes(this.stage) ? C.fedWash : undefined;
        // (She ran into him: he stands until she is gone.)
        if (this.struck) {
            if (time < this.struck + 300 || s.mode !== 'play' || s.gagPending || s.respawning || s.scareFrom) {
                this.show(UP.includes(this.stage) ? this.lean() : p.meta.stand);
                p.blocking = true;
                return;
            }
            this.struck = 0;
            if (this.stage === 'lower' || this.stage === 'walk') this.go('walk', time);
            else this.go('shuffle', time);
        }
        if (this.stage === 'eat') {
            p.blocking = false;
            return;
        }
        // A load near him, or her "Excuse me!" with one: his back to her a while.
        const loaded = !!this.world.carry && s.mode === 'play' && s.route === (d.route ?? 'inside')
            && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < C.load;
        if ((loaded || time < (this.criedUntil ?? 0)) && IN_WAY.includes(this.stage)) this.go('back', time);
        const t = time - this.t0;
        if (this.stage === 'back') {
            this.show(p.meta.back);
            if (!loaded && time >= (this.criedUntil ?? 0) && t > C.turnedMs) this.raise(time);
        } else if (this.stage === 'shuffle') {
            if (this.blockedBy(-1, C.behind)) {
                // (His picture from here; but once only: she still there after it, he waits, the camera up.)
                if (this.from - p.x >= C.shuffle * 8) this.go('aim', time);
                else this.go('shuffle', time);
                this.show(this.lean());
            } else {
                p.x = Math.max(d.x0, this.from - C.shuffle * C.shuffleFps * t / 1000);
                p.moving = -C.shuffle * C.shuffleFps;
                this.show(A.shuffle[Math.floor(t * C.shuffleFps / 1000) % A.shuffle.length]);
                if (p.x <= d.x0) {
                    p.moving = 0;
                    this.go('aim', time);
                    this.show(this.lean());
                }
            }
        } else if (this.stage === 'aim') {
            this.show(this.lean());
            if (!this.clicked && t >= C.aimMs) {
                this.clicked = true;
                sfx.at(p.x, d.y).shutter();
            }
            if (t >= C.aimMs + C.shotMs) this.play('lower', A.lower, C.lowerFps, time, 'walk');
        } else if (this.stage === 'walk') {
            if (this.blockedBy(1, C.ahead)) {
                // (She is in his way: up with the camera where he is; with no room behind him he waits.)
                if (p.x - d.x0 > C.shuffle * 8) this.raise(time);
                else this.go('walk', time);
                this.show(p.meta.stand);
            } else {
                p.x = Math.min(d.x1, this.from + C.walk * C.walkFps * t / 1000);
                p.moving = C.walk * C.walkFps;
                this.show(A.walk[Math.floor(t * C.walkFps / 1000) % A.walk.length]);
                if (p.x >= d.x1) {
                    p.moving = 0;
                    this.show(p.meta.stand);
                    this.raise(time);
                }
            }
        } else {
            // ('raise', 'lower', 'topple', 'take', 'after': their frames once.)
            if (this.stage === 'take') this.flies(t);
            const j = Math.floor(t * this.fps / 1000);
            if (j < this.frames.length) this.show(this.frames[j]);
            else if (this.stage === 'take') this.eats(time);
            else this.go(this.then, time);
        }
        p.blocking = IN_WAY.includes(this.stage);
        if (p.blocking) this.hold(p, time);
    }

    // What she meets of him is a little forward of his feet: his backpack reaches 20 px behind them.
    hold(p, time) {
        const x = p.x;
        p.x = x - C.middle;
        super.hold(p, time);
        p.x = x;
    }

    bump(p) {
        const hit = super.bump(p);
        if (hit) this.struck = this.scene.time.now;
        return hit;
    }

    // In her dash she is through him: he nearly topples. The camera at his belt, he starts from where his arm goes up and
    // ends with it lowered again.
    dashed(p, time) {
        if (!IN_WAY.includes(this.stage)) return;
        const A = this.anims();
        if (UP.includes(this.stage)) this.play('topple', A.topple, C.toppleFps, time, 'shuffle');
        else this.play('topple', [...A.topple.slice(2, 9), ...A.lower.slice(3)], C.toppleFps, time, 'walk');
        p.blocking = false;
        this.show(this.frames[0]);
        sfx.at(p.x, this.def.y).oh();
    }

    // Her cry: only "Excuse me!" with a load turns his back; her D with her hands free is her dash (`dashed`).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine thrown at him: it bounces up off him in a small arc (off his backpack, over his hat) while he drops the camera
    // to his belt and holds his hand out, and lands in it (the user, 2026-12-13, of one that dropped at his feet and rose into
    // his hand: "the only thing I dislike is how the tangerine flies up into his hand from the ground"; "It bounces off him and
    // he catches it"). One on the floor, lying or rolling, he does not notice.
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0];
        if (this.gone || this.struck || !IN_WAY.includes(this.stage) || t.resting || t.route !== (d.route ?? 'inside')) return false;
        if (t.img.y > d.y - C.catchLow || !s.loose.near(t, p.x, d.y - (p.dy ?? 0) - 29, 11, 31, d.route ?? 'inside')) return false;
        const img = s.loose.claim(t), A = this.anims(), behind = img.x < p.x - 2, ms = behind ? C.overMs : C.catchMs;
        this.fruit = { img, x: img.x, y: img.y, ms, over: behind };
        // (From behind him it goes up behind his back and comes down in front of him: `flies`.)
        img.setDepth(p.sprite.depth + (behind ? -0.001 : 0.001)).setFlipX(false);
        p.eatImg = img;
        // (The camera down quickly: its frames and his hand's over the fruit's time in the air.)
        const frames = [...(UP.includes(this.stage) ? A.lower.slice(1, 6) : [p.meta.stand]), ...A.offer.slice(0, 2)];
        this.play('take', frames, frames.length * 1000 / ms, s.time.now, 'after');
        p.blocking = false;
        sfx.at(p.x, d.y).plop();
        return true;
    }

    // The fruit in its arc, `t` ms into it: from where it met him to his palm, under its own weight.
    flies(t) {
        const p = this.people[0], f = this.fruit, u = Math.min(1, t / f.ms), [fx, fy] = this.world.people.handAt(p);
        const x1 = p.x + fx, y1 = p.y - (p.dy ?? 0) - fy, T = f.ms / 1000, sec = u * T;
        const v = (y1 - f.y) / T - C.weight * T / 2;
        f.img.setPosition(f.x + (x1 - f.x) * u, f.y + v * sec + C.weight * sec * sec / 2);
        if (f.over && v + C.weight * sec > 0) {
            f.over = false;
            f.img.setDepth(p.sprite.depth + 0.001);
        }
    }

    // In his hand: eaten as everyone who eats one; then the camera up again and on backwards, or, with no room behind him,
    // back to his start.
    eats(time) {
        const s = this.scene, p = this.people[0], img = this.fruit.img, A = this.anims();
        this.go('eat', time);
        this.fruit = null;
        p.sprite.anims.timeScale = 1;
        sfx.at(p.x, p.y).take();
        this.world.people.eat(p, img, () => {
            const now = s.time.now, back = [...A.offer].reverse();
            if (p.x - this.def.x0 > C.shuffle * 8) this.play('after', [...back, ...[...A.lower].reverse()], C.offerFps, now, 'shuffle');
            else this.play('after', back, C.offerFps, now, 'walk');
        });
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, stage: this.stage, blocking: !!p.blocking, eating: !!p.eating, struck: !!this.struck, clicked: !!this.clicked,
                 frame: p.sprite.frame.name, visible: p.sprite.visible };
    }
}
