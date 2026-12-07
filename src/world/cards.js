// The casino's angry poker player (deck 7; part 11's third round, row 50 made over, the user, 2026-12-07: "an angry poker
// player spraying his cards in all directions", then "Let's try FY" and "all of the flying cards are harmful"). The cowboy
// at the card table (the people's `amb_player_cowboy`), his back to us at his game. As she comes he loses: his shoulders
// shake and steam comes from under his hat (the tell), he slams the table and his cards fly up and out both ways, down to
// the floor about 2.5 m either side; then, if she is within reach, he turns to her and throws up to three, one by one: a
// low one she hops (he stoops, his hand back by his knee) or a high one that passes over her head, which meets her only in
// a jump (he leans back, his arm up); then he turns back to his table and sighs. **A card in the air is a hit, whichever it
// is; lying on the floor it is nothing.** **It sticks where it hit her** (the user: "Make the card stick where it hit her,
// not always go to her face"): her head, chest, skirt or legs, and goes with them as she falls (`parts`, tools/build_cards.py).
// A thrown one on her face: she gropes about and sits down (36). Anywhere else, and any of the outburst's, throws her to the
// floor at once ("she should be thrown to the floor right away"): facing it onto her bottom (37a); from behind her, flat on
// her belly (37b). Down on the floor, it drops off her, straight down. He walks nowhere and she passes in front of him. One clock: his every frame a function of the round's (`round`). The cards: tools/build_cards.py.

import { CARDS as C, GAGS } from '../config.js';
import { sfx } from '../sfx.js';
import { TRIP_FEET } from './movers.js';

const rnd = (a, b) => a + Math.random() * (b - a);

export class CardSharp {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { who, x, y (the floor), fore, aft (where a thrown card comes down, px) }
        this.meta = s.cache.json.get('cards-meta');
        this.r = null;              // the round: { t0, stage, at, ... }
        this.cards = [];            // in the air and lying: { kind, img, ... }
        this.face = null;           // the card on her: { img, part, off: px from it (the way she faces), dropAt }
        this.pic = null;            // her gag's own picture
        this.coolUntil = 0;
        this.next = 0;
        this.hitAt = -1e9;
        this.hand = s.add.image(0, 0, 'cards', 0).setVisible(false);
        this.g = s.add.graphics();
        world.add([this.hand, this.g]);
    }

    person() { return this.world.people.byId[this.def.who]; }

    // --- The round ------------------------------------------------------------------------------

    start(time) {
        this.r = { t0: time, stage: 'boil', at: time, n: 0, dir: 1, kind: null, burst: false, turned: false };
        sfx.at(this.def.x, this.def.y - 40).grumble();
    }

    stage(name, time) {
        this.r.stage = name;
        this.r.at = time;
    }

    end(p, time) {
        this.r = null;
        this.hand.setVisible(false);
        this.g.clear();
        if (!p) return;
        p.dir = 1;
        this.world.people.idle(p);
        this.world.people.place(p);
        this.coolUntil = time + C.coolMs;
        this.next = time + C.periodMs;
    }

    // Where she is for a throw: on this floor, not beside him, within reach on her side.
    target() {
        const s = this.scene, d = this.def, dx = s.player.x - d.x;
        if (s.mode !== 'play' || Math.abs(dx) < C.tooNear) return 0;
        return dx < 0 ? (s.player.x > d.fore - 12 ? -1 : 0) : s.player.x < d.aft + 12 ? 1 : 0;
    }

    show(p, clip, i, dir) {
        const A = p.meta.anims[clip];
        p.state = 'acting';
        p.sprite.anims.stop();
        p.sprite.setFrame(clip === 'stand' ? p.meta.stand : clip === 'back' ? p.meta.back : A[Math.max(0, Math.min(A.length - 1, i))]);
        p.dir = dir;
        this.world.people.place(p);
    }

    round(time, p) {
        const r = this.r, d = this.def, A = p.meta.anims;
        let u = (time - r.at) / 1000;
        this.hand.setVisible(false);
        this.g.clear();
        if (r.stage === 'boil') {
            this.show(p, 'boil', u < 0.5 ? Math.floor(u * 12) : 2 + Math.floor(u * 16) % 3, 1);
            this.steam(u, p);
            if (u < C.boilS) return;
            this.stage('slam', time);
            u = 0;
        }
        if (r.stage === 'slam') {
            const k = Math.floor(u * C.slamFps);
            this.show(p, 'slam', k, 1);
            if (k >= C.outFrame && !r.burst) {
                r.burst = true;
                this.burst(time);
            }
            if (k < A.slam.length) return;
            this.choose(time);
        }
        u = (time - r.at) / 1000;
        if (r.stage === 'turn') {
            const k = Math.floor(u * C.turnFps);
            this.show(p, 'turn', k, r.dir);
            if (k < A.turn.length) return;
            this.stage('wind', time);
            u = 0;
        }
        const T = C.throws[r.kind];
        if (r.stage === 'wind') {
            // Up to the wind-up's hold, which lives on two of its frames; the low one's swing in the last moment.
            const k = Math.floor(u * 12), i = T.last && u > C.windS - 0.06 ? T.last : k <= T.hold[0] ? k : T.hold[Math.floor(u * 8) % 2];
            this.show(p, r.kind, i, r.dir);
            const [fx, fy] = T.fist[i] ?? T.fist.at(-1);
            this.hand.setVisible(true).setFrame(0).setDepth(p.sprite.depth - 0.001)
                .setPosition(Math.round(d.x + r.dir * (fx + T.grip[0])), Math.round(d.y - fy + T.grip[1]));
            if (u < C.windS) return;
            this.hand.setVisible(false);
            this.let(time);
            this.stage('follow', time);
            u = 0;
        }
        if (r.stage === 'follow') {
            const i = T.go + Math.floor(u * 12);
            this.show(p, i < A[r.kind].length ? r.kind : 'stand', i, r.dir);
            if (u < C.followS) return;
            this.choose(time);
        }
        u = (time - r.at) / 1000;
        if (r.stage === 'back') {
            const k = Math.floor(u * C.turnFps);
            this.show(p, 'turn', A.turn.length - 1 - k, r.dir);
            if (k < A.turn.length) return;
            this.stage('sigh', time);
            u = 0;
        }
        if (r.stage === 'sigh') {
            const k = Math.floor(u * 8);
            this.show(p, 'sigh', k, 1);
            if (k >= A.sigh.length) this.end(p, time);
        }
    }

    // After the slam and after each throw: another card at her, or his back to his table. The first two are never the
    // same kind.
    choose(time) {
        const r = this.r, to = this.target();
        if (!to || r.n >= C.most) return this.stage(r.turned ? 'back' : 'sigh', time);
        r.kind = r.n === 1 ? (r.kind === 'low' ? 'high' : 'low') : Math.random() < 0.5 ? 'low' : 'high';
        r.dir = to;
        r.n++;
        this.stage(r.turned ? 'wind' : 'turn', time);
        r.turned = true;
    }

    // Steam from under his hat, a puff either side in turn.
    steam(u, p) {
        if (u < 0.15) return;
        const g = this.g.setDepth(p.sprite.depth + 0.01);
        for (const [i, dx] of [[0, -10], [1, 10]]) {
            const q = (u * 2.5 + i * 0.5) % 1;
            g.fillStyle(0xc7dcd0, 1 - q * 0.5).fillCircle(Math.round(this.def.x + dx + dx * 0.8 * q), Math.round(this.def.y - 54 - 12 * q), 1 + Math.round(2 * q));
        }
    }

    // --- The cards ------------------------------------------------------------------------------

    card(kind, x, y, extra) {
        const s = this.scene, img = s.add.image(x, y, 'cards', 0).setDepth(s.DEPTH.player + 0.05);
        s.worldLayer.add(img);
        const c = { kind, img, x, y, t0: s.time.now, pip: Math.random() < 0.5 ? 0 : this.meta.turn, k0: Math.floor(rnd(0, 10)), rate: 18, ...extra };
        this.cards.push(c);
        return c;
    }

    burst(time) {
        const d = this.def, n = C.spray.n;
        sfx.at(d.x, d.y).thump();
        sfx.at(d.x, d.y - 40).page();
        sfx.at(d.x, d.y - 40).cloth();
        const depth = this.person().sprite.depth - 0.001;
        for (let i = 0; i < n; i++) {
            this.card('spray', d.x, d.y - C.spray.up, { vx: (i - (n - 1) / 2) * C.spray.gap + rnd(-6, 6), vy: -rnd(...C.spray.vy), rate: rnd(14, 23) })
                .img.setDepth(depth);      // (up from behind him, off the table; in front of everyone once they are in the air)
        }
    }

    let(time) {
        const r = this.r, d = this.def, T = C.throws[r.kind];
        sfx.at(d.x, d.y - 30).toss();
        this.card('throw', d.x + r.dir * T.out[0], d.y - T.out[1], { dir: r.dir, lane: T.lane, y0: d.y - T.out[1], x0: d.x + r.dir * T.out[0], rate: 22, k0: 0 });
    }

    move(c, time, dt) {
        const d = this.def, u = (time - c.t0) / 1000;
        if (c.kind === 'lying') {
            const left = C.lieS - u;
            c.img.setVisible(left > 0.6 || Math.floor(time / 70) % 2 === 0);
            return left > 0;
        }
        if (c.kind === 'throw') {
            const y1 = d.y - c.lane, k = Math.min(1, u / 0.25);
            c.x = c.x0 + c.dir * C.v * u;
            c.y = c.y0 + (y1 - c.y0) * k;
            if ((c.x - (c.dir < 0 ? d.fore : d.aft)) * c.dir >= 0) {
                c.kind = 'spray';                       // (at its end: it flutters down)
                c.vx = c.dir * C.v * 0.5;
                c.vy = 0;
            }
        } else {
            c.vy += C.spray.g * dt;
            c.x += c.vx * dt;
            c.y += c.vy * dt;
            if (u > 0.15) c.img.setDepth(this.scene.DEPTH.player + 0.05);
            if (c.y >= d.y - 3) return this.lay(c);
        }
        c.img.setPosition(Math.round(c.x), Math.round(c.y)).setFrame(c.pip + (c.k0 + Math.floor(u * c.rate)) % this.meta.turn);
        return true;
    }

    // Down: lying on the floor, harmless, a while.
    lay(c) {
        c.kind = 'lying';
        c.t0 = this.scene.time.now;
        const q = Math.round(Math.abs(c.x)) % 2;
        c.img.setFrame(this.meta.lying + q).setOrigin(0.5, 1).setPosition(Math.round(c.x), this.def.y + 1 + q).setDepth(this.scene.DEPTH.player - 0.01);     // (in front of the floor's edge, behind her)
        return true;
    }

    // --- On her ---------------------------------------------------------------------------------

    touches(time) {
        const s = this.scene, b = s.player.body;
        if (s.mode !== 'play' || !b || s.gagPending || time - this.hitAt < 1500) return;
        for (const c of this.cards) {
            if (c.kind === 'lying' || c.x < b.left - 3 || c.x > b.right + 3 || c.y < b.top - 3 || c.y > b.bottom + 2) continue;
            return this.hit(c, time);
        }
    }

    hit(c, time) {
        const s = this.scene, her = s.player, thrown = c.dir !== undefined, from = thrown ? c.x - c.dir * 8 : this.def.x;
        this.hitAt = time;
        if (this.world.carry) return this.world.carryBox.spill(from, false, thrown ? 'card' : 'cards');
        const face = her.flipX ? -1 : 1, front = (Math.sign(from - her.x) || face) === face;
        // Where it struck: the nearest of her head, chest, skirt and legs, and how far off its middle (kept on her).
        const on = this.where(c, her), seen = front && thrown && on.part === 'head';
        const ride = !front ? this.flat() : seen ? this.grope() : this.thrown();
        const id = s.scareContact(from, seen ? 'card' : 'cards', { vx: thrown ? c.dir * C.v : 0, ride });
        if (!id) return;
        sfx.page();
        this.cards = this.cards.filter(q => q !== c);
        this.face?.img.destroy();
        c.img.setFrame(c.pip).setDepth(her.depth + 0.002);
        this.face = { img: c.img, pip: c.pip, t0: time, dropAt: null, seen, ...on };
        if (s.gagPending) her.body.setVelocity(0, Math.max(0, her.body.velocity.y));
    }

    // Her part in the picture that shows her, in the world's px (as the popups find her head).
    part(sprite, name) {
        const t = this.meta.parts[sprite.texture.key]?.[sprite.frame.name]?.[name];
        if (!t) return null;
        const w = sprite.frame.width, x = sprite.flipX ? w - 1 - t[0] : t[0];
        return { x: sprite.x - sprite.originX * w + x + 0.5, y: sprite.y - sprite.originY * sprite.frame.height + t[1] + 0.5 };
    }

    where(c, her) {
        const face = her.flipX ? -1 : 1, at = {};
        let best = null;
        for (const n of ['head', 'chest', 'skirt', 'legs']) {
            at[n] = this.part(her, n) ?? { x: her.x + face * 2, y: her.y - { head: 49, chest: 36, skirt: 24, legs: 10 }[n] };
            const d = Math.hypot((at[n].x - c.x) * 0.4, at[n].y - c.y);
            if (!best || d < best.d) best = { n, d };
        }
        const q = at[best.n], clamp = (v, m) => Math.max(-m, Math.min(m, v));
        return { part: best.n, off: [clamp((c.x - q.x) * face, C.stick[0]), clamp(c.y - q.y, C.stick[1])] };
    }

    // The card on her each frame, where it struck; down on the floor, it drops off her.
    onHer() {
        const f = this.face, s = this.scene, her = s.player, time = s.time.now;
        if (!f) return;
        if (f.dropAt !== null && time >= f.dropAt) {
            // (Straight down from where it was stuck, turning over: the user, "Not go forward and then fall".)
            const floor = this.def.y, d = f.down ??= { x: f.img.x, y: f.img.y, ms: Math.max(150, 550 * Math.sqrt(Math.max(0, floor - f.img.y) / 40)) };
            const q = Math.min(1, (time - f.dropAt) / d.ms);
            if (q >= 1) f.img.setFrame(this.meta.lying).setOrigin(0.5, 1).setPosition(d.x, floor + 2);
            else f.img.setFrame(f.pip + Math.floor(q * 9) % this.meta.turn).setPosition(d.x, Math.round(d.y + (floor - 4 - d.y) * q * q));
            return;
        }
        const sprite = this.pic ?? her, q = this.part(sprite, f.part);
        if (!q) return;
        const flip = sprite.flipX ? -1 : 1;
        // (On her eyes in her groping, where the clip has it.)
        const [dx, dy] = f.seen ? (sprite.anims.currentAnim?.key === 'gag-card-grope' ? [0, 0] : [2, 0]) : f.off;
        f.img.setPosition(Math.round(q.x + flip * dx), Math.round(q.y + dy));
    }

    clearFace() {
        this.face?.img.destroy();
        this.face = null;
        this.pic?.destroy();
        this.pic = null;
    }

    // A thrown card (36): she gropes about with it on her face and sits down; it drops off.
    grope() {
        const s = this.scene, g = GAGS.cardFace;
        return {
            play: done => {
                const p = s.player, pic = this.pic = s.add.sprite(p.x, p.y, 'her-mishaps').setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth);
                s.worldLayer.add(pic);
                s.seated(pic, g);
                pic.play('gag-card-grope');
                pic.once('animationcomplete-gag-card-grope', () => s.time.delayedCall(g.sitMs, () => {
                    if (this.pic !== pic) return;
                    if (this.face) this.face.dropAt = s.time.now;
                    pic.play('her-dazed-sit-plain');
                    s.time.delayedCall(g.dazedMs, done);
                }));
            },
            show: () => this.clearFace(),
        };
    }

    // One of the outburst's, facing him (37a): thrown back onto her bottom, the jogger's own throw.
    thrown() {
        const s = this.scene, g = GAGS.cardsThrown;
        return {
            play: done => {
                const p = s.player, m = s.cache.json.get('gags-meta'), face = p.flipX ? -1 : 1;
                const ox = (face < 0 ? m.cell - 1 - m.jog.x : m.jog.x) / m.cell;
                const pic = this.pic = s.add.sprite(p.x, p.y, 'gags').setOrigin(ox, m.floor / m.cell).setFlipX(face < 0).setDepth(p.depth);
                s.worldLayer.add(pic);
                s.seated(pic, g);
                // (From its second frame: off her feet at once.)
                pic.play({ key: 'gags-jog-bowled', startFrame: 1 });
                pic.once('animationcomplete-gags-jog-bowled', () => {
                    if (this.pic !== pic) return;
                    // (Then her own sit, as every other ends: her head where the throw left it.)
                    pic.setOrigin(0.5, 1).setX(p.x - face * g.back).play('her-dazed-sit-plain');
                    s.time.delayedCall(g.sitMs, () => {
                        if (this.pic !== pic) return;
                        if (this.face) this.face.dropAt = s.time.now;
                        s.time.delayedCall(g.dazedMs, done);
                    });
                });
            },
            show: () => this.clearFace(),
        };
    }

    // From behind her (37b): flat on her belly, her built fall, her feet where they were.
    flat() {
        const s = this.scene, g = GAGS.cardsFlat;
        return {
            play: done => {
                const p = s.player, dir = p.flipX ? -1 : 1, x0 = p.x, y0 = p.y, reach = s.stopShort(x0, x0 + dir * 25, y0, 12);
                const pic = this.pic = s.add.sprite(x0, y0 + 1, 'her').setOrigin(0.5, 1).setFlipX(dir < 0).setDepth(p.depth);
                s.worldLayer.add(pic);
                pic.on('animationupdate', (a, f) => {
                    const k = TRIP_FEET[a.key]?.[f.index - 1] ?? 25;
                    pic.x = dir > 0 ? Math.min(x0 + k, reach) : Math.max(x0 - k, reach);
                    pic.y = y0 + (k >= 25 ? 2 : 1);
                });
                pic.play('her-tripfall');
                pic.once('animationcomplete-her-tripfall', () => {
                    pic.play('her-dazed-lie');
                    s.time.delayedCall(g.sitMs, () => { if (this.pic === pic && this.face) this.face.dropAt = s.time.now; });
                    s.time.delayedCall(g.dazedMs, done);
                });
            },
            show: () => this.clearFace(),
        };
    }

    // --- Each frame -----------------------------------------------------------------------------

    respawned() {
        this.clearFace();
        for (const c of this.cards) c.img.destroy();
        this.cards = [];
        if (this.r) this.end(this.person(), this.scene.time.now);
        this.coolUntil = this.next = this.scene.time.now + 1000;
    }

    update(dt, time) {
        const s = this.scene, d = this.def, her = s.player, p = this.person();
        if (!p || !p.on || !p.meta.anims.slam) return;
        // (On this deck: what is drawn over her is not drawn through the floors to the decks above and below.)
        const here = Math.abs(her.x - d.x) < 700 && her.y <= d.y + 4 && her.y > d.y - 140 && s.route === 'inside';
        if (!here) {
            if (this.r) this.end(p, time);
            for (const c of this.cards) c.img.destroy();
            this.cards = [];
            this.away = true;
            return;
        }
        if (this.away !== false) {
            this.away = false;
            this.next = Math.max(this.next, time + C.periodMs);
        }
        // She comes at him: he loses, once he is well in her picture; with her about and not coming, now and then.
        if (!this.r && time >= this.coolUntil && s.mode === 'play' && !s.holding) {
            const dx = her.x - d.x, gap = Math.abs(dx), v = her.body?.velocity.x ?? 0, coming = Math.abs(v) > 20 && v * dx < 0;
            if (coming && gap <= C.near && gap >= C.notNear) this.start(time);
            else if (Math.abs(v) <= 20 && gap <= C.near && time >= this.next) this.start(time);
        }
        if (this.r) this.round(time, p);
        this.cards = this.cards.filter(c => this.move(c, time, dt) || (c.img.destroy(), false));
        this.touches(time);
        if (this.face && !this.pic && !s.gagPending && time - this.face.t0 > 400) this.clearFace();     // (nothing came of it)
        this.onHer();
    }

    // (For the tests.)
    state() {
        const p = this.person();
        return { stage: this.r?.stage ?? null, kind: this.r?.kind ?? null, dir: this.r?.dir ?? 0, n: this.r?.n ?? 0, frame: p?.sprite.frame.name,
                 air: this.cards.filter(c => c.kind !== 'lying').map(c => [c.kind, Math.round(c.x), Math.round(c.y)]),
                 lying: this.cards.filter(c => c.kind === 'lying').length, face: this.face && [this.face.img.x, this.face.img.y, this.face.dropAt !== null],
                 pic: this.pic && [this.pic.x, this.pic.y, this.pic.anims.currentAnim?.key] };
    }
}
