// Deck 10's girl at hide-and-seek (the atrium's gallery, its last two columns; the Refinement session, the user, 2026-12-13:
// 10AL "he hides behind her", 10AO the girl with pigtails; every picture and clip approved). Never in her way, never a hit.
// She stands behind a column, her face to the far side of it, so that her braid with its red bow sticks out on the side
// Bumbusik comes from; now and then she peeks round it. Once Bumbusik is past her column with her back to her she
// slips out and tiptoes along behind her, using her as cover; Bumbusik stopped, she stops, crouched on her toes; Bumbusik turned
// round to her, she stands still with a finger to her lips ("shh"); and at the other column she squeezes in behind it.
// Bumbusik gone back through her, she keeps behind her the other way. Her dash: her cover gone, a start, and she scurries to the
// nearer column; hidden, she only ducks in. A tangerine going by: she looks down after it, and it rolls on. Out of the
// picture she is at whichever column Bumbusik will reach first. Drawn behind the columns (the game's own pictures, DEPTH.decor
// + 0.02) and in front of the wall. Data: `HIDERS` in tools/population.py; her pictures: assets/source/people/hidegirl-raw/.

import { HIDEGIRL as C } from '../config.js';
import { sfx } from '../sfx.js';

const toward = (v, to, step) => (v < to ? Math.min(v + step, to) : Math.max(v - step, to));

export class HideGirl {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;              // { id, who, cols: [the forward column's middle, the aft one's] px, y }
        this.p = world.people.add({ id: def.id, who: def.who, x: def.cols[0], y: def.y, route: 'inside', face: 1, owned: true, dy: -1 });
        if (!this.p) return;
        this.p.sprite.setDepth(s.DEPTH.decor + 0.012);
        this.p.washOwn = C.wash;
        this.at = 0;                 // the column she is at, or last hid behind
        this.face = 1;               // the way she faces
        this.stage = 'hide';         // 'hide', 'peek', 'look' (at her column); 'follow', 'hush', 'start', 'scurry' (in the open)
        this.t0 = s.time.now;
        this.steps = 0;              // px sneaked, for her steps' frames
        this.peekAt = 0;             // (no peek before this)
        this.shushAt = 0;
        this.fruit = null;           // a tangerine going by: { x, until }
        this.x = this.tucked();
        this.show('stand');
    }

    col(i = this.at) {
        return this.def.cols[i];
    }

    // Where she stands behind her column, her braid out at her back.
    tucked(i = this.at, face = this.face) {
        return this.col(i) - C.tuck * face;
    }

    go(stage) {
        this.stage = stage;
        this.t0 = this.scene.time.now;
    }

    show(clip, i = 0, flip = this.face < 0) {
        const p = this.p, frames = p.meta.anims[clip];
        p.x = Math.round(this.x);
        p.dir = flip ? -1 : 1;
        this.world.people.place(p);
        p.sprite.anims.stop();
        p.sprite.setFrame(frames ? frames[Math.min(i, frames.length - 1)] : p.meta.stand);
    }

    nearer(x) {
        return Math.abs(x - this.col(0)) <= Math.abs(x - this.col(1)) ? 0 : 1;
    }

    // Behind that column, her back to where Bumbusik is.
    hideAt(i, from) {
        this.at = i;
        this.face = from < this.col(i) ? 1 : -1;
        this.x = this.tucked();
        this.go('hide');
        this.show('stand');
    }

    inView(x) {
        const v = this.scene.cameras.main.worldView;
        return x > v.x - 30 && x < v.right + 30;
    }

    // Sneaking to a place; true once there.
    sneak(to, v, dt) {
        const was = this.x;
        this.x = toward(this.x, to, v * dt);
        this.steps += Math.abs(this.x - was);
        this.show('sneak', Math.floor(this.steps / C.stride) % 8);
        return this.x === to;
    }

    // A tangerine near her, thrown or rolling: she looks after it, and it goes on (the user: "She only looks at it").
    offered(t) {
        const d = this.def;
        if (!this.p || t.resting || t.route !== 'inside' || Math.abs(t.img.y - d.y) > 70 || Math.abs(t.img.x - this.x) > C.notice) return false;
        this.fruit = { x: t.img.x, until: this.scene.time.now + 400 };
        return false;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.p;
        if (!p?.on) return;
        const here = s.route === 'inside' && Math.abs(her.y - d.y) < 100;
        const dx = her.x - this.x, t = time - this.t0;
        // (Out of the picture, or Bumbusik off this deck: at the column she will reach first.)
        if (!here || (!this.inView(this.x) && !this.inView(this.col(0)) && !this.inView(this.col(1)))) {
            const i = this.nearer(her.x), face = her.x < this.col(i) ? 1 : -1;
            if (this.stage !== 'hide' || this.at !== i || this.face !== face) this.hideAt(i, her.x);
            return;
        }
        const play = s.mode === 'play', vx = play ? her.body.velocity.x : 0, side = Math.sign(dx) || 1;
        const dashing = s.isLunging();
        const faces = her.flipX ? -1 : 1;               // (the way Bumbusik looks)
        const fruit = this.fruit && time < this.fruit.until ? this.fruit : null;
        if (['hide', 'peek', 'look'].includes(this.stage)) {
            const c = this.col(), from = Math.sign(her.x - c) || 1, gap = Math.abs(her.x - c);
            // She is past, her back to her (running on toward the other column, or stopped): out after her.
            const other = this.col(1 - this.at), way = Math.sign(other - c);
            if (play && !dashing && from === way && faces === way && vx * way > -20 && gap > C.slip && gap < C.lost && (other - her.x) * way > C.slip) {
                this.face = way;
                this.go('follow');
                return;
            }
            // A tangerine going by: out on its side of the column, her head bowed after it.
            if (fruit && !dashing && Math.abs(fruit.x - c) < C.notice) {
                if (this.stage !== 'look') this.go('look');
                const w = Math.sign(fruit.x - c) || 1;
                this.x = toward(this.x, c + w * C.lookOut, C.slide * dt);
                this.show('look', Math.floor((time - this.t0) * C.fps / 1000), w < 0);
                return;
            }
            if (this.stage === 'look') this.go('hide');
            if (this.stage === 'peek') {
                // Her face out past the column on Bumbusik's side, and back in as she comes near, or after a look.
                const out = !dashing && gap > C.duck && gap < C.peekFar && t < C.peekMs;
                this.x = toward(this.x, c + from * (out ? C.peekOut : 0), C.slide * dt);
                if (!out && Math.abs(this.x - c) < 1) {
                    this.peekAt = time + Phaser.Math.Between(...C.peekEvery);
                    this.face = -from;
                    this.go('hide');
                } else this.show('peek', Math.floor(t * C.fps / 1000), from < 0);
                return;
            }
            // Hidden, her braid out. (Bumbusik gone to the other side of the column and off it, the way there is no other: round
            // she turns; or come back looking at her.)
            if (this.face === from && gap > C.turn && (from !== way || faces !== way)) this.face = -from;
            this.x = toward(this.x, this.tucked(), C.slide * dt);
            this.show('stand');
            if (!dashing && time > this.peekAt && gap > C.duck + 24 && gap < C.peekFar - 20) this.go('peek');
            return;
        }
        if (this.stage === 'start') {
            const i = Math.floor(t * C.startFps / 1000);
            if (i < p.meta.anims.start.length) this.show('start', i);
            else {
                this.at = this.nearer(this.x);
                this.go('scurry');
            }
            return;
        }
        if (this.stage === 'scurry') {
            const c = this.col(), way = Math.sign(c - this.x) || this.face;
            this.face = way;
            if (this.sneak(this.tucked(), C.scurry, dt)) this.hidden(time);
            return;
        }
        // In the open behind her. Her dash, or she is off somewhere: to the nearer column.
        if (dashing && Math.abs(dx) < C.lost) return this.go('start');
        if (!play || Math.abs(dx) > C.lost) {
            this.at = this.nearer(this.x);
            return this.go('scurry');
        }
        // Bumbusik at (or past) the column she makes for: in behind it.
        const i = side > 0 ? 1 : 0, goal = this.col(i), done = (her.x - goal) * side > -C.tuckAt;
        if (faces !== side && !done) {
            // Turned round to her: still, a finger to her lips.
            if (this.stage !== 'hush') {
                this.go('hush');
                if (time > this.shushAt) {
                    this.shushAt = time + C.shushEvery;
                    sfx.at(this.x, d.y).shush();
                }
            }
            this.show('hush', 0, false);
            return;
        }
        if (this.stage === 'hush') this.go('follow');
        this.face = side;
        if (fruit && Math.abs(vx) < 20 && !done) {
            this.show('look', 2, fruit.x < this.x);
            return;
        }
        this.at = i;
        const to = done ? this.tucked(i, side) : her.x - side * C.behind;
        if (done) {
            if (this.sneak(to, C.speed, dt)) this.hidden(time);
        } else if ((to - this.x) * side > 1) this.sneak(to, C.speed, dt);
        else this.show('sneak', 0);
    }

    hidden(time) {
        this.peekAt = time + C.settleMs;
        this.go('hide');
        this.show('stand');
    }

    // (For the tests.)
    state() {
        const p = this.p;
        return { x: this.x, at: this.at, face: this.face, stage: this.stage, frame: p.sprite.frame.name, visible: p.sprite.visible,
                 depth: p.sprite.depth, looking: !!this.fruit && this.scene.time.now < this.fruit.until };
    }
}
