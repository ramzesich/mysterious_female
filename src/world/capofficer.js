// Deck 10's officer who tosses his cap (the officers' corridor, 54 to 70 m; the Refinement session, the user, 2026-12-13: 10AT, he
// bald under it, 10BA; every picture and clip approved). He strolls, stops, takes his cap off and tosses it up: once he catches it on
// his head, the next time he misses, by turns, whoever is there (the user: "Let's not overthink and overcomplicate the logic. Make him
// drop it every second time he throws it up"): it drops and rolls off ahead of him on its side ("The
// cap cannot roll like this. It should roll on its side"), he after it, bent; a hop clears the one and the other. The cap
// reaching her feet, she trips over it (25a, 25b) and it stops there; he bounces her as anyone on a round (10f). Come to
// rest it tips over; he picks it up, brushes it, puts it on and begins again. Her dash: caught at it, he salutes. A
// tangerine while he has the cap on his head or in his hand: caught in the cap, eaten with the cap on again, out of her way; while the cap is
// off him it only bounces off him, either way, and on the rolling cap: it bounces off a bit and the cap stops (the
// user's). A load near, or "Excuse me!", his back to her a while. His frames are set from one clock; the cap is the game's from his hand to his head or the floor
// (assets/ship/officer-cap.png, its data where it flies in his clips). A `QUEUES` line of one (tools/population.py
// `haz_capofficer_10`, `capofficer`); his pictures: assets/source/people/officer_10-raw/ (README.md, setup.py).

import { Queue } from './hazards.js';
import { CAPOFFICER as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const OUT_OF_HER_WAY = ['back', 'salute', 'take', 'dig', 'eat', 'after'];
// What he finishes though she has run into him: the cap off his head, its flight, its picking up (the user, 2026-12-15: "he was in the
// middle of throwing up his cap, and he just froze mid action").
const FINISHES = ['off', 'toss', 'miss', 'pickup'];
const HAS_CAP = ['stroll', 'stop', 'on', 'off', 'ready'];      // on his head or in his hand

export class CapOfficer extends Queue {
    constructor(world, def) {
        super(world, { ...def, reach: C.reach, over: C.over });
        const s = world.scene, p = this.people[0];
        this.caps = s.cache.json.get('officer-cap-data');
        this.capImg = s.add.image(0, 0, 'officer-cap', 0).setOrigin(0.5).setDepth(p.sprite.depth + 0.001).setVisible(false);
        world.add([this.capImg]);
        this.cap = null;             // rolling, tipping or lying: { x0, dir, t, x, ... }; in the air it is his clip's
        this.throws = 0;             // every second one he drops
        p.x = def.x0 + (def.x1 - def.x0) * C.startAt;
        p.dir = 1;
        this.go('stroll', s.time.now);
        this.show(p.meta.stand);
    }

    get A() {
        return this.people[0].meta.anims;
    }

    show(frame) {
        const p = this.people[0];
        this.world.people.place(p);
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
        this.from = this.people[0].x;
        this.walkFor = Phaser.Math.Between(...C.strollMs);
        this.walked = 0;             // (ms of this stroll: turned back by her, he walks on, and it counts on)
        this.sounded = 0;
    }

    // Frames once, `ms` each (a number, or one for each), then `then`.
    play(stage, frames, ms, time, then) {
        this.go(stage, time);
        this.frames = frames;
        this.ends = [];
        frames.reduce((t, _, i) => (this.ends[i] = t + (Array.isArray(ms) ? ms[i] : ms)), 0);
        this.then = then;
    }

    // Which of them is on now; null once they are over.
    step(t) {
        const i = this.ends.findIndex(e => t < e);
        return i < 0 ? null : i;
    }

    // She stands in his way.
    blockedBy(side, near) {
        const s = this.scene, her = s.player, d = this.def, ahead = (her.x - this.people[0].x) * side;
        return s.mode === 'play' && s.route === (d.route ?? 'inside') && Math.abs(her.y - d.y) < 60 && ahead > 0 && ahead < near
            && Math.abs(her.body.velocity.x) < 20;
    }

    browse(dt, time) {
        const s = this.scene, p = this.people[0], d = this.def, her = s.player, A = this.A;
        // (Far off he stands still: on from where he was.)
        if (this.last && time - this.last > 400) {
            const gone = time - this.last;
            this.t0 += gone;
            if (this.struck) this.struck += gone;
        }
        this.last = time;
        p.moving = 0;
        p.washBy = ['take', 'dig', 'after'].includes(this.stage) ? C.fedWash : undefined;
        this.rolls(dt, time);
        // (She ran into him or fell over his cap: he finishes what he is at (`FINISHES`; after his cap, if she is not in front of
        // him), then stands until she is gone.)
        if (this.struck) {
            if (time < this.struck + 300 || s.mode !== 'play' || s.gagPending || s.respawning || s.scareFrom) {
                const chasing = this.stage === 'chase';
                if (!(FINISHES.includes(this.stage) || chasing && (her.x - p.x) * this.cap.dir < 0)) {
                    this.t0 += dt * 1000;
                    if (chasing) this.show(A.miss[A.miss.length - 1]);
                    else if (this.stage === 'stroll') this.show(p.meta.stand);
                    p.blocking = true;
                    return;
                }
            } else {
                this.struck = 0;
                if (this.stage === 'chase') this.from = p.x;
            }
        }
        if (this.stage === 'eat') {
            p.blocking = false;
            return;
        }
        const loaded = !!this.world.carry && s.mode === 'play' && s.route === (d.route ?? 'inside')
            && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < C.load;
        if ((loaded || time < (this.criedUntil ?? 0)) && HAS_CAP.includes(this.stage)) this.go('back', time);
        let t = time - this.t0;
        this.capImg.setVisible(!!this.cap);
        if (this.stage === 'stroll') {
            this.walked += dt * 1000;
            if (this.walked >= this.walkFor && p.x > d.x0 + C.room && p.x < d.x1 - C.room) {
                this.go('stop', time);
                this.show(p.meta.stand);
            } else if (this.blockedBy(p.dir, C.ahead)) {
                p.dir = -p.dir;
                this.from = p.x;
                this.show(p.meta.stand);
            } else {
                p.x = Phaser.Math.Clamp(p.x + p.dir * C.walk * dt, d.x0, d.x1);
                p.moving = p.dir * C.walk;
                this.show(A.walk[Math.floor(Math.abs(p.x - this.from) / C.walkPx) % A.walk.length]);
                if ((p.x >= d.x1 && p.dir > 0) || (p.x <= d.x0 && p.dir < 0)) {
                    p.dir = -p.dir;
                    this.from = p.x;
                }
            }
        } else if (this.stage === 'stop') {
            this.show(p.meta.stand);
            if (t >= C.stopMs) this.play('off', A.off, C.frameMs, time, 'ready');
        } else if (this.stage === 'ready') {
            this.show(A.off[A.off.length - 1]);
            if (t >= C.readyMs) {
                const miss = ++this.throws % 2 === 0;
                this.play(miss ? 'miss' : 'toss', miss ? A.miss.slice(0, -1) : A.toss, C.frameMs, time, miss ? 'chase' : 'on');
                sfx.at(p.x, d.y).whip();
                this.flying(0);
            }
        } else if (this.stage === 'on') {
            this.show(p.meta.stand);
            if (t >= C.onMs) this.go('stroll', time);
        } else if (this.stage === 'chase') {
            this.chases(dt, time, t);
        } else if (this.stage === 'back') {
            this.show(p.meta.back);
            if (!loaded && time >= (this.criedUntil ?? 0) && t > C.turnedMs) this.go('on', time);
        } else {
            // ('off', 'toss', 'miss', 'pickup', 'salute', 'take', 'dig', 'after': their frames once.)
            if (this.stage === 'take') this.flies(t);
            const i = this.step(t);
            if (i !== null) {
                this.show(this.frames[i]);
                if (this.stage === 'toss' || this.stage === 'miss') this.flying(i);
                if (this.stage === 'dig') this.holds(i);
                if (this.stage === 'toss' && i >= 13 && !this.sounded) {
                    this.sounded = 1;        // (onto his head)
                    sfx.at(p.x, d.y).cloth();
                }
            } else if (this.stage === 'miss') {
                this.drops(time);
            } else if (this.stage === 'take') {
                this.fruit.img.setVisible(false);
                sfx.at(p.x, d.y).plop();
                this.play('dig', A.dig, C.digMs, time, 'eat');
                this.show(this.frames[0]);
            } else if (this.stage === 'dig') {
                this.eats(time);
            } else {
                this.go(this.then, time);
            }
        }
        p.blocking = !OUT_OF_HER_WAY.includes(this.stage) && !this.through;
        if (p.blocking && !this.struck) this.hold(p, time);
    }

    // The cap in the air, where his clip has it at its frame `i`.
    flying(i) {
        const p = this.people[0], at = this.caps[this.stage]?.[i], img = this.capImg;
        img.setVisible(!!at);
        if (at) img.setFrame(at[0]).setFlipX(p.dir < 0).setAngle(0).setPosition(p.sprite.x + p.dir * at[1], this.def.y + 1 - at[2]);
    }

    // Past his hands: the cap is the floor's. It drops, bounces once and rolls off ahead of him, slowing to a stop.
    drops(time) {
        const s = this.scene, p = this.people[0], d = this.def, A = this.A;
        const last = Object.values(this.caps.miss).pop(), x0 = p.x + p.dir * last[1];
        const far = C.rolls, lo = d.x0 - C.past, hi = d.x1 + C.past;
        // (Short of any door across the deck, and not much past his round.)
        const to = s.stopShort(x0, Phaser.Math.Clamp(x0 + p.dir * far, Math.min(lo, x0), Math.max(hi, x0)), d.y, 10);
        this.cap = { x0, dir: p.dir, x: x0, up: last[2], t: 0, far: Math.abs(to - x0), state: 'roll', v: 0 };
        this.through = false;
        this.rolls(0, time);         // (shown in its place from this very frame)
        sfx.at(p.x, d.y).oh();
        this.go('chase', time);
        this.show(A.miss[A.miss.length - 1]);
    }

    // How far of its way the cap has come, 0 to 1, `t` s from his hands: at one speed, then slowing evenly to a stop.
    roll(t) {
        const a = C.evenS, b = C.slowS, u = t - a, all = a + b / 2;
        return t < a ? t / all : u < b ? (a + u - u * u / (2 * b)) / all : 1;
    }

    rolls(dt, time) {
        const c = this.cap, d = this.def, K = this.caps, img = this.capImg, s = this.scene, her = s.player;
        if (!c) return;
        const floor = d.y + 1;
        c.t += dt;
        if (c.state === 'roll') {
            const k = this.roll(c.t), x = c.x0 + c.dir * c.far * k;
            c.v = dt > 0 ? Math.abs(x - c.x) / dt : 0;
            c.x = x;
            // (Its turns are whole from the start to the stop, so that it stands on its rim, the visor ahead, as it tips.)
            const turns = Math.max(1, Math.round(c.far / (2 * Math.PI * C.r))), n = ((Math.round((k * turns) * 16) % 16) + 16) % 16;
            // (Down from where it left him, a bounce, the floor.)
            const f = C.fallS, b = C.bounceS;
            const up = c.t < f ? (c.up - K.wheel[n]) * (1 - (c.t / f) ** 2) : c.t < f + b ? C.bounce * Math.sin(Math.PI * (c.t - f) / b) : 0;
            if (c.t >= f && !c.landed) { c.landed = true; sfx.at(c.x, d.y).knock(); }
            img.setFrame(n).setFlipX(c.dir < 0).setPosition(c.x, floor - K.wheel[n] - Math.max(0, up));
            if (k >= 1) this.stopCap();
            else this.meets(time);
        } else {
            // Over onto its brim, and lying.
            const i = c.state === 'tip' ? Math.floor(c.t / C.tipS) : 99;
            if (i < K.tip.length) img.setFrame(K.tip[i]).setPosition(c.x, floor - K.low[K.tip[i]]);
            else {
                c.state = 'lying';
                img.setFrame(K.lying).setPosition(c.x, floor - K.low[K.lying]);
            }
            img.setFlipX(c.dir < 0);
        }
        img.setVisible(true);
    }

    stopCap() {
        Object.assign(this.cap, { state: 'tip', t: 0, v: 0 });
    }

    // The rolling cap at her feet: her trip. In her dash it goes by under her; with a load, a spill.
    meets(time) {
        const s = this.scene, c = this.cap, d = this.def, her = s.player;
        if (s.mode !== 'play' || s.route !== (d.route ?? 'inside') || c.t < C.fallS || c.v < C.harmless || time < (c.hitAt ?? 0)) return;
        if (Math.abs(her.x - c.x) > PLAYER.bodyWidth / 2 + C.capHalf || her.y <= d.y - C.capHop || Math.abs(her.y - d.y) > 60) return;
        if (s.lungeSafe()) return;
        c.hitAt = time + 1500;
        const vx = c.dir * c.v;
        this.stopCap();
        if (this.world.carry) this.world.carryBox.spill(c.x, false, 'cap', { vx });
        else if (s.scareContact(c.x, 'cap', { vx })) this.struck = time;
    }

    // After it, bent, to a step short of where it lies; she standing in his way, he waits, then goes round her.
    chases(dt, time, t) {
        const p = this.people[0], A = this.A, c = this.cap, loop = A.chase.slice(2), stooped = A.miss[A.miss.length - 1];
        const goal = c.x - c.dir * C.pickAt, left = (goal - p.x) * c.dir;
        if (t < C.startleMs) return this.show(stooped);
        if (left <= 0.5) {
            this.through = false;
            this.show(stooped);
            if (c.state === 'lying') {
                p.x = goal;
                this.cap = null;
                this.capImg.setVisible(false);
                this.play('pickup', A.pickup, C.pickMs, time, 'on');
                this.show(this.frames[0]);
            }
            return;
        }
        if (!this.through && this.blockedBy(c.dir, C.ahead)) {
            this.waits = (this.waits ?? 0) + dt * 1000;
            if (this.waits < C.waitMs) return this.show(stooped);
            this.through = true;
        } else if (!this.through) this.waits = 0;
        if (this.through && (this.scene.player.x - p.x) * c.dir < -C.ahead) this.through = false;
        const go = Math.min(left, C.chase * dt);
        p.x += c.dir * go;
        p.moving = c.dir * C.chase;
        const n = Math.floor(Math.abs(p.x - this.from) / C.chasePx);
        this.show(n < 2 ? A.chase[n] : loop[(n - 2) % loop.length]);
    }

    // What she meets of him: bent, he is lower and his head and hands are ahead of his feet.
    hold(p, time) {
        const bent = this.stage === 'chase', x = p.x;
        this.def.over = bent ? C.bentOver : C.over;
        p.x = x + (bent ? p.dir * C.bentAhead : 0);
        super.hold(p, time);
        p.x = x;
    }

    bump(p) {
        const hit = super.bump(p);
        if (hit) this.struck = this.scene.time.now;
        return hit;
    }

    // In her dash she is through him: caught at it, he salutes; with the cap in his hand, it is on his head first. With the cap off
    // him he has no hand for it.
    dashed(p, time) {
        if (!HAS_CAP.includes(this.stage)) return;
        const A = this.A, up = A.salute, on = this.stage === 'off' || this.stage === 'ready' ? A.pickup.slice(16, 19) : [];
        p.dir = Math.sign(this.scene.player.body.velocity.x) || p.dir;
        this.play('salute', [...on, up[0], up[1], up[2], up[1], up[0]], [...on.map(() => 60), 50, 50, C.saluteMs, 60, 70], time, 'on');
        p.blocking = false;
        this.show(this.frames[0]);
        sfx.at(p.x, this.def.y).oh();
    }

    // Her cry: only "Excuse me!" with a load turns his back; her D with her hands free is her dash (`dashed`).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine thrown: on the rolling cap it bounces off a bit and the cap stops; while the cap is off him it bounces off him; else he
    // sees it coming and has his cap under it. One lying on the floor he does not notice.
    offered(t) {
        const s = this.scene, d = this.def, p = this.people[0], img = t.img, time = s.time.now, route = d.route ?? 'inside';
        if (this.gone || this.struck || t.resting || t.route !== route || time < (t.bouncedUntil ?? 0)) return false;
        const c = this.cap, v = img.body?.velocity;
        if (c?.state === 'roll' && c.t >= C.fallS && s.loose.near(t, c.x, d.y - 7, 13, 12, route)) {
            this.off(t, c.x);
            this.stopCap();
            return false;
        }
        if (['miss', 'toss', 'chase', 'pickup'].includes(this.stage)) {
            const bent = this.stage === 'chase';
            if (s.loose.near(t, p.x + (bent ? p.dir * 8 : 0), d.y - (bent ? 22 : 29), bent ? 17 : 11, bent ? 25 : 31, route)) this.off(t, p.x);
            return false;
        }
        if (!HAS_CAP.includes(this.stage) || !v) return false;
        const dx = p.x - img.x;
        if (Math.abs(dx) > C.sees || img.y > d.y - C.catchLow || img.y < d.y - 130 || (Math.abs(dx) > 8 && v.x * dx <= 0)) return false;
        const A = this.A, held = this.stage === 'off' || this.stage === 'ready', ms = Phaser.Math.Clamp(Math.abs(dx) / Math.max(60, Math.abs(v.x)) * 1000, C.catchMs, C.catchMs * 1.6);
        p.dir = Math.sign(img.x - p.x) || p.dir;
        s.loose.claim(t);
        this.fruit = { img, x: img.x, y: img.y, ms };
        p.eatImg = img.setDepth(p.sprite.depth - 0.001).setFlipX(false);
        const frames = [...(held ? [] : A.off.slice(2, 6)), ...A.flip];
        this.play('take', frames, ms / frames.length, time, 'dig');
        this.show(frames[0]);
        p.blocking = false;
        return true;
    }

    // Off what it met at `x`, back the way it came, a little up.
    off(t, x) {
        const b = t.img.body, way = Math.sign(t.img.x - x) || -Math.sign(b.velocity.x) || 1;
        b.setVelocity(way * Math.max(C.offV[0], Math.abs(b.velocity.x) * 0.4), -C.offV[1]);
        t.bouncedUntil = this.scene.time.now + 350;
        sfx.at(t.img.x, this.def.y).plop();
    }

    // The fruit in its arc, `t` ms into it, down into the cap he holds under it.
    flies(t) {
        const p = this.people[0], f = this.fruit, u = Math.min(1, t / f.ms), T = f.ms / 1000, sec = u * T;
        const x1 = p.x + p.dir * C.bowl[0], y1 = this.def.y + 1 - C.bowl[1], v = (y1 - f.y) / T - C.weight * T / 2;
        f.img.setPosition(f.x + (x1 - f.x) * u, f.y + v * sec + C.weight * sec * sec / 2);
    }

    // Out of the cap in his far hand, then on his palm as the cap goes back on (`C.held`: px ahead of his middle and over his feet).
    holds(i) {
        const p = this.people[0], at = C.held[i], img = this.fruit.img;
        img.setVisible(!!at);
        if (at) img.setPosition(p.sprite.x + p.dir * at[0], this.def.y + 1 - at[1]).setFlipX(p.dir < 0).setDepth(p.sprite.depth + 0.001);
        if (at && !this.sounded) {
            this.sounded = 1;
            sfx.at(p.x, p.y).take();
        }
    }

    eats(time) {
        const s = this.scene, p = this.people[0], img = this.fruit.img, A = this.A;
        this.go('eat', time);
        this.fruit = null;
        p.sprite.anims.timeScale = 1;
        this.world.people.eat(p, img, () => {
            this.play('after', [A.bite[0], A.off[0]], 110, s.time.now, 'on');
        });
    }

    // (For the tests.)
    state() {
        const p = this.people[0], c = this.cap;
        return { x: p.x, dir: p.dir, stage: this.stage, blocking: !!p.blocking, eating: !!p.eating, struck: !!this.struck,
                 cap: c && { x: c.x, state: c.state, dir: c.dir, v: c.v }, capShown: this.capImg.visible, frame: p.sprite.frame.name, visible: p.sprite.visible };
    }
}
