// Champs Bar's people (`beside`: its two guests and its bartender, the user, 2026-12-18) and its fan with the foam finger (part 11's deck 12, 56; the user, 2026-12-18: 12AF, "generate all the animations properly"). One clock for her, the match on the
// bar's screen and the two guests at the counter: she watches, her back to us, out of her way and washed as the bar's props (`FAN.watch` s); as the ball nears the
// goal she crouches, in full colour (`tell` s); the goal, the screen's flash and its sign, a roar; she leaps, spinning round to us, and from her landing on she is in
// Bumbusik's way (10f; a hop clears her), bouncing on the spot, arms up (`cheer` s from the landing); then she turns back to the screen, out of the way from `freeAt`
// frames into the turn. Never down on top of her: whoever stands where she lands is let by first. Dashed through while she is in the way, she points the foam
// finger after Bumbusik; a tangerine that comes at her then she bats back the way it came ("only when she is an obstacle. When she is passable, the tangerine
// moves unaffected"). With the cake she carries on as ever (the user's A for this deck); "Excuse me!" lets her by. A `QUEUES` line (tools/population.py
// `haz_fan_12`, `fan`); her pictures: assets/source/people/champs_fan-raw/. The screen is part of the room's one picture (tools/build_champs.py): what
// moves on it is drawn over it here.

import { Queue } from './hazards.js';
import { FAN as C, CRY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const LETTERS = { G: ['01110', '10000', '10011', '10001', '01110'], O: ['01110', '10001', '10001', '10001', '01110'], A: ['01110', '10001', '11111', '10001', '10001'],
                  L: ['10000', '10000', '10000', '10000', '11111'], '!': ['00100', '00100', '00100', '00000', '00100'] };

export class Fan extends Queue {
    constructor(world, def) {
        super(world, def);
        this.p = this.people[0];
        this.t = 0;                                             // s into the round, from her watching on
        const s = this.scene, [x, y, w, h] = C.screen, at = s.DEPTH.decor + 0.008;
        this.ball = s.add.rectangle(x, y, 2, 2, 0xffffff).setOrigin(0).setDepth(at);
        this.flash = s.add.rectangle(x, y, w, h, 0xfffac8, 0.66).setOrigin(0).setDepth(at + 0.0001).setVisible(false);
        this.sign = s.add.image(x + Math.round(w / 2), y + 8, this.goalSign()).setOrigin(0.5, 0).setDepth(at + 0.0002).setVisible(false);
        // (The counter again over the bartender, from its top down: it is part of the room's one picture, behind him.)
        const room = s.cache.json.get('champs'), [a, b] = C.bar.span;
        this.counter = s.add.image(Math.round(def.roomX), def.y - room.height, 'champs-room').setOrigin(0).setDepth(s.DEPTH.decor + 0.11).setCrop(a, C.bar.counter, b - a, room.height - C.bar.counter);
        world.add([this.ball, this.flash, this.sign, this.counter]);
        if (this.p) this.show('watch', 0);
    }

    goalSign() {
        const key = 'champs-goal', s = this.scene;
        if (s.textures.exists(key)) return key;
        const c = s.textures.createCanvas(key, 66, 17), g = c.getContext();
        g.fillStyle = '#1c2854';
        g.fillRect(0, 0, 66, 17);
        g.fillStyle = '#fae26e';
        [...'GOAL!'].forEach((ch, i) => LETTERS[ch].forEach((row, r) => [...row].forEach((v, k) => { if (v === '1') g.fillRect(4 + i * 12 + k * 2, 3 + r * 2, 2, 2); })));
        c.refresh();
        return key;
    }

    show(clip, i, up = 0) {
        const p = this.p;
        p.dir = 1;
        p.moving = 0;
        p.sprite.anims.stop();
        p.sprite.setFrame(p.meta.anims[clip][i]);
        p.sprite.y = p.y - (p.dy ?? 0) - up;
        this.world.people.place(p);
    }

    // The round's marks, s: the tell, the goal (she leaves the floor), the landing, the turn, the end.
    get marks() {
        const n = this.p.meta.anims.leap.length, goal = C.watch + C.tell, land = goal + (C.landAt - C.offAt) / C.fps;
        const turn = land + C.cheer, up = land + (n - C.landAt) / C.fps;
        return { tell: C.watch, goal, land, up, turn, free: turn + C.freeAt / C.fps, end: turn + this.p.meta.anims.turn.length / C.fps };
    }

    get stage() {
        const m = this.marks;
        return this.t < m.tell ? 'watch' : this.t < m.goal ? 'tell' : this.t < m.land ? 'leap' : this.t < m.turn ? 'cheer' : 'turn';
    }

    get solid() { const m = this.marks; return this.t >= m.land && this.t < m.free; }

    standing(dt, time) {
        const s = this.scene, her = s.player, d = this.def, p = this.p;
        if (!p || !(dt > 0)) return;
        const m = this.marks, was = this.t, A = p.meta.anims;
        // (She cheers on while she points or bats, and while whoever has just bounced off her is down.)
        if (this.act) {
            this.act.t += dt;
            if (this.act.t >= A[this.act.clip].length / (this.act.fps ?? C.fps)) this.act = null;
        }
        const down = time < (this.bouncedAt ?? 0) && s.mode !== 'play';
        const stay = this.stage === 'cheer' && (this.act || down);
        this.t = stay ? Math.min(this.t + dt, m.turn - 0.001) : this.t + dt;
        this.cheered = this.stage === 'cheer' ? (this.cheered ?? 0) + dt : 0;
        if (this.t >= m.end) this.t -= m.end;
        if (was < m.goal && this.t >= m.goal) this.goal();
        const stage = this.stage, t = this.t, n = A.leap.length, frame = (from, count, fps = C.fps) => Math.min(count - 1, Math.max(0, Math.floor((t - from) * fps)));
        if (this.act) {
            const a = this.act;
            this.show(a.clip, Math.min(A[a.clip].length - 1, Math.floor(a.t * (a.fps ?? C.fps))));
            if (a.way) this.bat(a, time);
        } else if (stage === 'watch') this.show('watch', Math.floor(t * C.watchFps) % A.watch.length);
        else if (stage === 'tell') this.show('leap', 1 + Math.min(C.offAt - 2, Math.floor((t - m.tell) / C.tell * (C.offAt - 1))));
        else if (stage === 'leap') { const i = C.offAt + frame(m.goal, C.landAt - C.offAt); this.show('leap', i, C.rise[i - C.offAt]); }
        else if (stage === 'cheer') t < m.up && !this.acted ? this.show('leap', C.landAt + frame(m.land, n - C.landAt)) : this.show('cheer', Math.floor(this.cheered * C.fps) % A.cheer.length);
        else this.show('turn', frame(m.turn, A.turn.length));
        if (stage !== 'cheer') this.acted = false;
        // (Her colours come back with the tell, before she is in the way.)
        p.washBy = stage === 'tell' || stage === 'leap' ? 0 : undefined;
        const solid = this.solid, near = Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < PLAYER.bodyWidth / 2 + C.reach + 2;
        if (!solid) p.lets = near;
        else if (p.lets && !near) p.lets = false;
        p.blocking = solid && !p.lets && time >= (this.criedUntil ?? 0);
        // (At her feet on the floor; over her or past her only her body counts.)
        const onFloor = her.body.blocked.down || her.body.touching.down;
        d.reach = onFloor && her.body.velocity.x * (p.x - her.x) > 0 ? C.reach : C.body;
        this.match();
        this.beside(dt);
        if (p.blocking) this.hold(p, time);
    }

    update(dt, time) {
        super.update(dt, time);
        if (!this.gone || !this.p) return;
        // (The match over, after the catch: the bar's others go on as between goals.)
        for (const o of [this.ball, this.flash, this.sign]) o.setVisible(false);
        this.t = (this.t + dt) % C.watch;
        this.beside(dt);
    }

    goal() {
        this.goals = (this.goals ?? 0) + 1;
        const [x, y, w, h] = C.screen;
        sfx.at(x + w / 2, y + h).goal();
    }

    // The screen: the ball by its way to the goal; the goal's three flashes and its sign.
    match() {
        const t = this.t, m = this.marks, [x, y, w] = C.screen, k = t - m.goal, W = C.way;
        const on = k >= 0 && k < C.signS;
        this.sign.setVisible(on && this.p.on);
        this.flash.setVisible(on && this.p.on && (k < 0.12 || (k > 0.24 && k < 0.36) || (k > 0.48 && k < 0.6)));
        this.ball.setVisible(!on && this.p.on);
        if (on) return;
        // (From the kick-off again once the sign is gone.)
        const u = k >= 0 ? 0 : t / m.goal, i = Math.max(0, W.findIndex((q, j) => j < W.length - 1 && u < W[j + 1][0])), a = W[i], b = W[i + 1], f = (u - a[0]) / (b[0] - a[0]);
        this.ball.setPosition(x + Math.round(a[1] + (b[1] - a[1]) * f), y + Math.round(a[2] + (b[2] - a[2]) * f));
    }

    // The bar's others, out of her way: the two guests on the match's clock, the bartender on his own (he takes no notice of the goals).
    beside(dt) {
        const t = this.t, goal = this.marks.goal, B = C.bar, P = this.world.people;
        const set = (id, frames) => {
            const p = P.byId[id];
            if (!p?.on) return;
            if (p.state !== 'acting') { p.state = 'acting'; p.owned = true; }
            const [clip, i] = frames(p.meta.fps, p.meta.anims), A = p.meta.anims[clip];
            p.sprite.anims.stop();
            p.sprite.setFrame(A[Math.max(0, Math.min(A.length - 1, Math.floor(i)))]);
        };
        // (A wing from the basket while the match goes on; at the goal his fist.)
        set('amb_champs_c', (fps, A) => {
            const u = t - goal - B.fist;
            return u >= 0 && u < B.fistS ? ['cheer', u / B.fistS * A.cheer.length] : ['eat', t < goal ? (t - B.eat) * fps.eat : 0];
        });
        // (A sip; at the goal her beer up, a little to and fro at its highest, and down.)
        set('amb_champs_d', (fps, A) => {
            const u = t - goal - B.beer, n = Math.floor(u * fps.raise), down = Math.floor(B.beerS * fps.raise) - (A.raise.length - B.held - 2);
            if (u >= 0 && u < B.beerS) return ['raise', n < B.held ? n : n < down ? B.held + (n - B.held) % 2 : B.held + 2 + n - down];
            const v = (t - B.sip) * fps.sip;
            return ['sip', v < A.sip.length ? v : 0];
        });
        set('amb_barman_champs', (fps, A) => {
            const rub = B.rubs * A.rub.length / fps.rub, look = A.look.length / fps.look, top = (A.look.length / 2 - 0.5) / fps.look;
            this.mugT = ((this.mugT ?? 0) + dt) % (rub + look + B.light);
            const v = this.mugT - rub;
            return v < 0 ? ['rub', (this.mugT * fps.rub) % A.rub.length] : ['look', (v < top ? v : Math.max(top, v - B.light)) * fps.look];
        });
    }

    // Dashed through while she is in the way: the foam finger after her.
    dashed(p) {
        if (this.act || !this.solid || this.stage !== 'cheer') return;
        const s = this.scene;
        this.acted = true;
        this.act = { clip: (s.player.body.velocity.x || (s.player.flipX ? -1 : 1)) < 0 ? 'pointl' : 'pointr', t: 0 };
        sfx.at(p.x, this.def.y).aah();
    }

    // "Excuse me!" with a load: she is let by a while. Her cry alone is lost in the roar.
    heard() {
        if (!this.world.carry || !this.world.hears(this.p.x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine on its way to her while she is in the way: her swing begins so that the foam finger is there as it comes. One she could be walked by with flies by.
    offered(t) {
        const p = this.p, d = this.def, b = t.img.body, time = this.scene.time.now;
        if (this.gone || !p?.on || this.act || t.resting || !b || t.route !== 'inside' || !p.blocking || this.stage !== 'cheer' || time < (t.battedUntil ?? 0)) return false;
        const dx = t.img.x - p.x, side = Math.sign(dx) || 1, v = -b.velocity.x * side;       // (px/s toward her)
        if (v < 20 || Math.abs(dx) < 4) return false;
        const eta = Math.max(0, (Math.abs(dx) - C.glove) / v);
        if (eta > C.batAt[1] / C.batFps) return false;
        // (How high it will be there: over her head it flies on over her; at the arm's level as it comes round, or low, down by her knee.)
        const g = this.scene.physics.world.gravity.y + b.gravity.y, high = Math.max(4, d.y - t.img.y - b.velocity.y * eta - g * eta * eta / 2);
        if (high > C.batHigh) return false;
        const at = C.batAt[high > C.armHigh ? 0 : 1] / C.batFps;
        this.acted = true;
        this.act = { clip: side < 0 ? 'batl' : 'batr', t: Math.max(0, at - eta), fps: C.batFps, way: side, at, ball: t };
        return false;
    }

    bat(a, time) {
        if (a.done || a.t < a.at) return;
        a.done = true;
        const t = a.ball, b = t.img?.body;
        if (!b || !t.img.active || Math.abs(t.img.x - this.p.x) > C.glove + 30) return;
        b.setVelocity(a.way * C.batV[0], -C.batV[1]);
        t.battedUntil = time + 600;
        sfx.at(t.img.x, this.def.y).thump();
    }

    state() {
        return { stage: this.stage, t: this.t, marks: this.p && this.marks, blocking: !!this.p?.blocking, act: this.act?.clip ?? null, goals: this.goals ?? 0, frame: this.p?.sprite.frame.name,
                 y: this.p?.sprite.y, sign: this.sign.visible, flash: this.flash.visible, ball: [this.ball.x, this.ball.y, this.ball.visible] };
    }
}
