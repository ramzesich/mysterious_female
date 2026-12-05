// Magnum's champagne cork (part 11's third round, row 88; the user, 2026-12-05: docs/part-11-round-3-log.md, the section
// "88: the champagne cork"). As she comes, the barman behind his bar (the people's `amb_barman_mag`) reaches under the
// counter and comes up with a bottle, shakes it (the tell), his thumbs push and the cork flies out of its neck along the
// bottle's line, over the stools to the floor; the foam bursts out, dies away, the bottle goes back under the counter and
// he polishes his glass again. He faces the way she comes from (forward from the atrium, aft from the casino) and stays
// so. The cork is the bottle's own gold head (`thing:champagne-cork`, cut from his clip's last frame before the pop: the
// two hand over in the same frame); on her in the air, "Bonk!" and the built dizzy sit (33); it lies where it lands until
// she has left it behind. It answers her coming as the flares do, with a lull after.

import { CORK as C } from '../config.js';
import { sfx } from '../sfx.js';

const nearby = (s, d) => Math.abs(s.player.x - d.x) < 700 && Math.abs(s.player.y - d.y) < 300;
// (On this deck: what is drawn over her is not drawn through the floors to the decks above and below.)
const onDeck = (s, y) => s.player.y <= y + 4 && s.player.y > y - 140;

export class Cork {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { barman, x, y (the floor), fore, aft (where the cork lands, px), after }
        this.img = s.add.image(0, 0, 'things', 'champagne-cork').setOrigin(0.5).setDepth(D.player + 0.05).setVisible(false);
        world.add([this.img]);
        this.t = null;              // (the round's start, ms of the scene's clock; null between rounds)
        this.side = 0;
        this.coolUntil = 0;
        this.next = 0;
        this.hitAt = -1e9;
        this.lie = null;            // (the cork on the floor: { x, y })
        this.fall = null;           // (the cork dropping off her: { x, y, t })
        this.steps = null;
    }

    // The round's frames and times, from his sheet: [{ frame, at }], when the cork leaves, how long it all is.
    plan(p) {
        if (this.steps) return true;
        const A = p.meta.anims, steps = [];
        let at = 0, leave = null;
        for (const [clip, fps] of C.clips) {
            if (!A[clip]) return false;
            A[clip].forEach((frame, i) => {
                if (clip === C.leave[0] && i === C.leave[1]) leave = at;
                steps.push({ frame, at });
                at += 1000 / fps;
            });
        }
        this.steps = steps;
        this.leaveMs = leave;
        this.roundMs = at;
        return true;
    }

    // The cork's way for a side: out of the neck's mouth along the bottle's line (45 degrees up, the way he faces) to the
    // floor at its landing, in `fly` s.
    way(p, side) {
        const d = this.def, x0 = p.x + side * C.mouth[0], y0 = d.y - C.mouth[1];
        const x1 = side < 0 ? d.fore : d.aft, T = C.fly[side], dx = x1 - x0, dy = d.y - 2 - y0;
        const u = Math.abs(dx) / T, g = 2 * (dy + Math.abs(dx)) / (T * T);
        // (Where it comes down through her head's height, `meetPx` over the floor: the round is timed to that.)
        const h = y0 - (d.y - C.meetPx), meetT = (u + Math.sqrt(Math.max(0, u * u - 2 * g * h))) / g;
        return { x0, y0, x1, T, dir: Math.sign(dx), u, g, meet: x0 + Math.sign(dx) * u * Math.min(T, meetT), meetT: Math.min(T, meetT) };
    }

    start(time, side) {
        this.t = time;
        this.side = side;
        this.popped = false;
        this.fall = null;
    }

    end(p) {
        this.t = null;
        if (p) this.world.people.idle(p);
    }

    update(dt, time) {
        const s = this.scene, d = this.def, her = s.player, p = this.world.people.byId[d.barman];
        if (!p || !p.on || !this.plan(p)) return;
        const here = nearby(s, d) && onDeck(s, d.y) && s.route === 'inside' && (!d.after || this.world.cond(d.after));
        if (!here) {
            if (this.t !== null) this.end(p);
            this.img.setVisible(false);
            this.away = true;
            return;
        }
        // (Arrived: his clock's first round a period off, so that the one she meets is the one that answers her coming.)
        if (this.away !== false) {
            this.away = false;
            this.next = Math.max(this.next, time + C.periodMs);
        }
        // Between rounds: she runs at it, the round starts so that the cork comes down through her head's height as she is there;
        // with her near and not coming, one now and then, toward her.
        if (this.t === null && time >= this.coolUntil && s.mode === 'play') {
            const side = her.x < p.x ? -1 : 1, w = this.way(p, side), v = her.body?.velocity.x ?? 0;
            const lead = this.leaveMs / 1000 + w.meetT, gap = Math.abs(her.x - w.meet);
            const coming = Math.abs(v) > 20 && Math.sign(v) === Math.sign(w.meet - her.x);
            if (coming && gap <= Math.abs(v) * lead && gap >= Math.abs(v) * lead * C.nearK) this.start(time, side);
            else if (!coming && time >= this.next) this.start(time, side);
        }
        this.drawCork(time, p);
        if (this.t === null) return;
        const k = time - this.t;
        if (k >= this.roundMs) {
            this.end(p);
            this.coolUntil = time + C.coolMs;
            this.next = time + C.periodMs;
            return;
        }
        // His frame from the round's clock, turned the way she came from.
        let i = this.steps.length - 1;
        while (i > 0 && this.steps[i].at > k) i--;
        p.state = 'acting';
        p.sprite.anims.stop();
        p.sprite.setFrame(this.steps[i].frame);
        p.dir = this.side;
        this.world.people.place(p);
    }

    // The cork: in the air from the frame the bottle loses it, then its bounce, then lying; on her it drops off her.
    drawCork(time, p) {
        const s = this.scene, d = this.def, img = this.img, her = s.player;
        let x, y, turn = 0;
        const c = this.t === null ? null : (time - this.t - this.leaveMs) / 1000;
        if (c !== null && c >= 0 && !this.fall && !(this.popped && this.landed)) {
            const w = this.way(p, this.side);
            if (!this.popped) {
                this.popped = true;
                this.landed = false;
                this.lie = null;
                sfx.at(w.x0, w.y0).corkPop();
            }
            if (c < w.T) {
                x = w.x0 + w.dir * w.u * c;
                y = w.y0 - w.u * c + w.g * c * c / 2;
                turn = Math.floor(c * 1000 / C.tumbleMs);
                // On her, as it flies: "Bonk!", and it drops off her.
                const b = her.body;
                if (b && s.mode === 'play' && time - this.hitAt > 1500 && x > b.left - 1 && x < b.right + 1 && y > b.top && y < b.bottom) {
                    this.hitAt = time;
                    this.fall = { x, y, t: time };
                    if (this.world.carry) this.world.carryBox.spill(her.x, false, 'cork');
                    else s.scareContact(x - w.dir * 8, 'cork');
                }
            } else if (c < w.T + C.bounceS) {
                const b = (c - w.T) / C.bounceS;
                x = w.x1 + w.dir * C.bouncePx * b;
                y = d.y - 2 - C.bounceUp * 4 * b * (1 - b);
                turn = Math.floor(c * 1000 / C.tumbleMs);
                if (!this.ticked) sfx.at(x, d.y).corkTick();
                this.ticked = true;
            } else {
                this.landed = true;
                this.ticked = false;
                this.lie = { x: w.x1 + w.dir * C.bouncePx, y: d.y - 2, flip: this.side < 0 };
            }
        }
        if (this.fall) {
            const f = this.fall, t = (time - f.t) / 1000;
            x = f.x;
            y = Math.min(d.y - 2, f.y + 600 * t * t);
            turn = Math.floor(t * 1000 / C.tumbleMs);
            if (y >= d.y - 2) {
                this.lie = { x, y: d.y - 2, flip: this.side < 0 };
                this.fall = null;
                this.landed = true;
            }
        }
        if (x === undefined && this.lie) {
            // (Lying until she has left it behind: out of the picture, it is cleared.)
            const v = s.cameras.main.worldView;
            if (this.lie.x < v.x - 8 || this.lie.x > v.right + 8) this.lie = null;
            else ({ x, y } = this.lie);
            turn = 0;
        }
        if (x === undefined) return img.setVisible(false);
        img.setVisible(true).setPosition(Math.round(x), Math.round(y)).setAngle(-90 * (turn % 4)).setFlipX(this.side < 0);
    }
}
