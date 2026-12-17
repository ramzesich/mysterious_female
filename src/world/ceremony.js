// The ceremony in the Chapel (region 9; 12V, the user, 2026-12-17: docs/part-11-round-3-log.md, "The ceremony"), mixed into the Story: the first time she steps in after the party. The kiss, hearts and
// confetti, the player free all through ("don't take the controls from us"), everyone clapping; the bride turns her back and throws her bouquet over her shoulder: a jump at it catches it, three chances,
// the guests batting it on between. Caught: a leap of joy, a cheer, its close-up; a secret (`sec_bouquet`; the flag `bouquet`: a vase with it in cabin 8206 at the end). Missed: the old man has it, they
// laugh, he tosses it back to the bride and she throws again, round after round until it is caught ("What if they continue tossing them until we catch them?"): so it can always be had, on coming back too,
// and after the ending. The cake stands on the side table. One clock `T` from the kiss, and in it the round's own, `cerR()`, the storyboard's (docs/part-11-round-3/deck12/ceremony_board.py): every
// figure's frame a function of them; their clips tools/build_ceremony.py (assets/ship/ceremony.png). While it runs the people's own pictures are unseen; after it the bride keeps her own here (no bouquet).

import { CEREMONY, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const C = CEREMONY, HALF = PLAYER.height / 2;
const WHO = { planner: 'amb_cer_planner', old: 'amb_cer_a', young: 'amb_cer_d', mint: 'amb_cer_c', groom: 'amb_cer_groom', bride: 'amb_cer_bride', hat: 'amb_cer_b' };
const CONFETTI = [0xe83b3b, 0xf9c22b, 0x4d9be6, 0x1ebc73, 0x905ea9, 0xf68181];
const length = seq => seq.reduce((t, [, d]) => t + d, 0);
const at = (seq, t) => { for (const [f, d] of seq) { if (t < d) return f; t -= d; } return null; };
const RELEASE = C.throwAt + length(C.toss.slice(0, C.releaseAt)), OVER = length(C.legs.map(l => [0, l.s]));
const BACK = OVER + C.laughS, AGAIN = BACK + C.back.s + C.againS;      // (the old man's toss back to the bride; her next throw begun)

export const ceremony = {
    setupCeremony() {
        const s = this.scene, w = this.world, B = this.B?.wedding;
        const room = s.rooms.find(r => r.route === 'chapel')?.room;
        if (!B || !room) return;
        const depth = this.who(WHO.bride)?.sprite.depth ?? s.DEPTH.player - 0.5;
        const pic = key => s.add.sprite(0, B.y, key, 0).setDepth(depth).setVisible(false);
        const q = this.cer = { x0: room.x, y: B.y, meta: s.cache.json.get('ceremony-meta'), figures: {}, T: null, shift: 0, caught: null, hearts: [], bits: [], played: {} };
        for (const id of [...Object.keys(WHO), 'couple']) q.figures[id] = pic('ceremony');
        q.her = pic('ceremony').setDepth(s.DEPTH.player);
        q.bouquet = pic('bouquet').setDepth(s.DEPTH.player + 0.02);
        q.tray = s.add.image(room.x + C.cake.x, B.y - C.cake.up, 'tray-cake').setOrigin(0.5, 1).setDepth(room.depth + 0.003).setVisible(false);       // (over the room's own picture, its table and candle; under everyone)
        q.cake = s.add.image(room.x + C.cake.x, B.y - C.cake.up - 5, 'things', 'wedding-cake').setOrigin(0.5, 1).setDepth(room.depth + 0.004).setVisible(false);
        w.add([...Object.values(q.figures), q.her, q.bouquet, q.tray, q.cake]);
        s.events.on('postupdate', () => { if (q.lead > 0.2) s.cameras.main.followOffset.x = -q.lead; });
        // (In full colour here, the couple and their guests: it is their day. They were paler than the flowers.)
        for (const id of Object.values(WHO)) { const p = this.who(id); if (p) p.washBy = 0; }
    },

    // A clip's frame at a place in the room (px from its left), `up` over the floor.
    cerShow(img, clip, k, x, { flip = false, up = 0 } = {}) {
        const q = this.cer, c = q.meta.clips[clip], [w, h] = q.meta.cell;
        img.setFrame(c[((k % c.length) + c.length) % c.length]).setOrigin(0.5, q.meta.line / h).setFlipX(flip).setPosition(q.x0 + x, q.y - up).setVisible(true);
        return w;
    },

    updateCeremony(dt, time) {
        const q = this.cer, s = this.scene, P = this.P;
        if (!q) return;
        const here = s.route === 'chapel';
        // (The picture a little aft of her while it runs, the cake in it; given back as it ends. Set after the world's update, each frame: the shaft's own rule, later in it, sets it back.)
        const want = here && q.T !== null ? C.lead : 0;
        q.lead = here ? (q.lead ?? 0) + (want - (q.lead ?? 0)) * Math.min(1, dt * 4) : 0;
        // (In by the door she faces the room, the altar to her right: the user, 2026-12-17: "I appeared standing with my back towards the ceremony".)
        if (here && !q.here) s.player.setFlipX(false);
        q.here = here;
        const cake = here && P.has('wedding');
        q.tray.setVisible(cake);
        q.cake.setVisible(cake);
        if (here && s.mode === 'play' && P.has('wedding') && !P.has('bouquet') && q.T === null) this.ceremony();
        if (!here) {
            if (q.T !== null) this.cerOver();      // (Out of the door: the kiss begins anew when she is back, or the throw, the kiss once seen.)
            Object.values(q.figures).forEach(i => i.setVisible(false));
            q.bouquet.setVisible(false);
            return;
        }
        if (q.T === null) return this.cerAfter(time);
        q.T += dt;
        this.cerDraw(q.T, time);
        if (q.T >= C.throwAt && !P.has('ceremony')) P.setFlag('ceremony');
        if (q.caught !== null) return;
        // (Nobody has caught it: the bride has it again, and throws.)
        if (this.cerR() - RELEASE >= AGAIN) {
            q.shift += this.cerR() - C.throwAt;
            for (const k of ['throw', 'bat1', 'bat2', 'old', 'back']) q.played[k] = false;
        }
        this.cerCatch();
    },

    // The round's own clock: the kiss and the throw, the throw again in each round after.
    cerR() { return this.cer.T - this.cer.shift; },

    // After it: the bride with her hands empty.
    cerAfter(time) {
        const q = this.cer, done = this.P.has('bouquet');
        for (const [id, name] of Object.entries(WHO)) {
            const p = this.who(name), img = q.figures[id];
            const own = done && p?.on && id === 'bride';
            p?.sprite.setAlpha(own ? 0 : 1);
            if (!own) { img.setVisible(false); continue; }
            this.cerShow(img, 'bride', Math.floor(time / C.idleMs), C.at.couple + C.apart);
        }
        q.figures.couple.setVisible(false);
    },

    ceremony() {
        const s = this.scene, q = this.cer;
        // (With Bumbot in her arms, on the way home, the guests are on deck 7: nothing to come in on.)
        if (s.holding || !Object.values(WHO).every(id => this.who(id)?.on)) return;
        // (The kiss once seen, she comes in on the bride about to throw: past the kiss and its hearts on the clock.)
        const seen = this.P.has('ceremony');
        q.T = seen ? C.throwAt + 4 : 0;
        q.shift = seen ? 4 + C.inS : 0;
        for (const id of Object.values(WHO)) this.who(id).sprite.setAlpha(0);
        q.caught = null;
        q.played = seen ? { kiss: true, clap: true } : {};
        q.bitAt = 0;
        this.cerDraw(q.T, s.time.now);
    },

    // The bouquet `t` s after it left her hands: [px from the room's left, px up, its turn], or null once it is down.
    cerBall(t) {
        for (const l of C.legs) {
            if (t < l.s) {
                return this.cerLeg(l, t);
            }
            t -= l.s;
        }
        t -= C.laughS;
        if (t < 0 || t >= C.back.s) return null;
        return this.cerLeg(C.back, t);
    },

    cerLeg(l, t) {
        const k = t / l.s, [x0, y0] = l.from, [x1, y1] = l.to;
        return [x0 + (x1 - x0) * k, y0 + (y1 - y0) * k + 4 * (l.top - (y0 + y1) / 2) * k * (1 - k), Math.floor(t / C.turnS) % 4];
    },

    cerOnce(key, play) {
        const q = this.cer;
        if (q.played[key]) return;
        q.played[key] = true;
        play();
    },

    cerDraw(T, time) {
        const q = this.cer, s = this.scene, F = q.figures, X = C.at, mid = q.x0 + X.couple;
        const R = this.cerR(), t = R - RELEASE, kissed = T - C.kissAt, kissS = length(C.kiss), over = q.caught === null && t >= OVER && t < BACK;
        const joy = q.caught !== null && T > q.caught + q.fallS || over && t > OVER + 0.5;
        const clap = kissed > 0.35 && T < C.kissAt + kissS + 0.35 || joy, k = Math.floor(T / 0.09);
        // (A figure of the ceremony's own in someone's place, theirs unseen.)
        const act = (id, clip, n, x) => {
            for (const who of id === 'couple' ? ['groom', 'bride'] : [id]) this.who(WHO[who]).sprite.setAlpha(0);
            this.cerShow(F[id], clip, n, x);
        };
        // The couple: the kiss as one picture; then each their own, the bride's throw, the groom clapping.
        const pair = T < C.throwAt;
        F.couple.setVisible(false);
        F.groom.setVisible(false);
        F.bride.setVisible(false);
        if (pair) act('couple', 'kiss', kissed < 0 ? 0 : at(C.kiss, kissed) ?? 0, X.couple);
        else {
            // (The bouquet back in her hands, or hers yet as Bumbusik comes in: her throw's first picture.)
            const f = q.caught === null && t >= BACK + C.back.s ? 0 : at(C.toss, R - C.throwAt);
            if (t > 0.2) act('groom', 'clap-groom', k, X.couple - C.apart);
            else this.cerPerson('groom');
            if (f !== null) act('bride', 'toss', f, X.couple + C.apart);
            else act('bride', 'bride', Math.floor(time / C.idleMs), X.couple + C.apart);
        }
        // The guests: clapping, batting it on, or waiting.
        const [L1, L2] = [C.legs[0].s, C.legs[0].s + C.legs[1].s], flying = q.caught === null;
        // (He has it; then up and out of his hand, back to the bride.)
        if (flying && t > OVER - 0.18 && t < BACK + 0.4) act('old', 'old-gets', t >= BACK ? 0 : t > BACK - 0.16 ? Math.ceil((BACK - t) / 0.08) : Math.min(3, Math.floor((t - OVER + 0.18) / 0.12)), X.old);
        else act('old', 'toast', clap ? Math.min(7, Math.floor((T % 1.6) / 0.2)) : 0, X.old);
        if (clap) {
            act('young', 'clap-young', k, X.young);
            act('mint', 'joy-mint', k, X.mint);
            act('hat', 'clap-hat', k, X.hat);
        } else {
            if (flying && t > L2 - 0.25 && t < L2 + 0.3) act('young', 'bat-young', Math.min(4, Math.floor((t - L2 + 0.25) / 0.11)), X.young);
            else this.cerPerson('young');
            if (flying && t > L1 - 0.35 && t < L1 + 0.37) act('mint', 'bat-mint', Math.min(7, Math.floor((t - L1 + 0.35) / 0.09)), X.mint);
            else this.cerPerson('mint');
            this.cerPerson('hat');
        }
        this.cerPerson('planner', clap);
        // The bouquet in the air.
        const ball = flying && t >= 0 ? this.cerBall(t) : null;
        q.bouquet.setVisible(!!ball);
        if (ball) q.bouquet.setFrame(ball[2]).setOrigin(0.5).setPosition(Math.round(q.x0 + ball[0]), Math.round(q.y - ball[1]));
        // Hearts over the kiss, each its own way up; confetti from above, over the kiss and over a catch.
        C.hearts.forEach((dx, i) => {
            const u = kissed - 0.5 - i * 0.28, img = q.hearts[i] ??= this.cerAdd(s.add.image(0, 0, 'heart-small').setDepth(s.DEPTH.fx));
            img.setVisible(u > 0 && u < 1.5).setPosition(Math.round(mid + dx * Math.min(1, u) + 2 * Math.sin(u * 5 + i)), Math.round(q.y - 62 - u * 26));
        });
        const rain = kissed > 0.3 && kissed < 2.5 ? X.couple : q.caught !== null && T > q.caught + 0.3 && T < q.caught + 1.9 ? q.herX - q.x0 : null;
        if (rain !== null && T > (q.bitAt ?? 0)) {
            q.bitAt = T + 0.055;
            q.bits.push({ img: this.cerAdd(s.add.rectangle(0, 0, 2, 2, Phaser.Math.RND.pick(CONFETTI)).setDepth(s.DEPTH.fx)), t: T, x: q.x0 + Math.max(14, Math.min(298, rain + Phaser.Math.Between(-80, 80))), v: Phaser.Math.Between(42, 62), s: Phaser.Math.Between(0, 6) });
        }
        q.bits = q.bits.filter(b => {
            const u = T - b.t, y = q.y - 106 + b.v * u;
            b.img.setPosition(Math.round(b.x + 5 * Math.sin(u * 3 + b.s)), Math.round(y)).setSize(2, Math.floor(u * 8 + b.s) % 2 ? 2 : 1);
            if (y < q.y - 2) return true;
            b.img.destroy();
            return false;
        });
        // Its sounds, each at its moment.
        const here = sfx.at(mid, q.y);
        if (kissed > 0.36) this.cerOnce('kiss', () => { here.kiss(); here.bells(); });
        if (kissed > 0.5) this.cerOnce('clap', () => here.clap(2));
        if (t >= 0) this.cerOnce('throw', () => here.whoosh());
        if (flying && t >= L1) this.cerOnce('bat1', () => sfx.at(q.x0 + X.mint, q.y).toss());
        if (flying && t >= L2) this.cerOnce('bat2', () => sfx.at(q.x0 + X.young, q.y).toss());
        if (over) this.cerOnce('old', () => { sfx.at(q.x0 + X.old, q.y).take(); here.laugh(); s.time.delayedCall(350, () => { here.giggle(); here.cheer(1.6); }); });
        if (flying && t >= BACK) this.cerOnce('back', () => sfx.at(q.x0 + X.old, q.y).toss());
    },

    cerAdd(img) { this.world.add([img]); return img; },

    // Someone as the people's sheet has them, standing (`clap`: the planner's applause), in the ceremony's picture's place.
    cerPerson(id, clap = false) {
        const p = this.who(WHO[id]);
        this.cer.figures[id].setVisible(false);
        p.state = 'acting';
        p.sprite.setAlpha(1);
        if (clap) return this.people.anim(p, 'applaud');
        p.sprite.anims.stop();
        p.sprite.setFrame(p.meta.stand);
    },

    // Up in the air where it is, her hands free: hers.
    cerCatch() {
        const q = this.cer, s = this.scene, w = this.world, her = s.player, t = this.cerR() - RELEASE, ball = t >= 0 ? this.cerBall(t) : null;
        if (!ball || s.mode !== 'play' || s.grounded || w.carry || s.holding) return;
        const h = q.y - her.y, dx = Math.abs(her.x - (q.x0 + ball[0]));
        if (h < C.reach.air || dx > C.reach.x || ball[1] < h + C.reach.low || ball[1] > h + C.reach.high) return;
        q.caught = q.T;
        q.herX = her.x;
        const flip = her.flipX, x = her.x - q.x0, up0 = Math.max(h - C.reach.snap, Math.min(h, ball[1] - C.reach.hands));     // (her hands brought toward where it is)
        // (On up as she was going, but no higher than lets the bouquet over her head stay under the beams.)
        const rise = Math.min(Math.max(0, -her.body.velocity.y), Math.sqrt(2 * PLAYER.gravity * Math.max(0, C.topUp - up0)));
        sfx.take();
        this.P.setFlag('bouquet');
        w.cut(async () => {
            // (Her own picture put by while the ceremony's has her; her body on the floor under it.)
            her.body.reset(her.x, q.y);
            her.setAlpha(0);
            const hide = () => her.setAlpha(0);
            s.events.on('postupdate', hide);
            // (On up as she was going, and down.)
            const g = PLAYER.gravity, fall = (rise + Math.sqrt(rise * rise + 2 * g * up0)) / g * 1000;
            q.fallS = fall / 1000;
            await w.clock(fall, t => this.cerShow(q.her, 'catch', 0, x, { flip, up: Math.max(0, up0 + rise * t / 1000 - g * (t / 1000) ** 2 / 2) - C.catchLow - 1 }));
            sfx.at(her.x, q.y).cheer(2.4);
            if (!w.secretFound('sec_bouquet')) sfx.done();
            const n = q.meta.clips.joy.length;
            await w.clock(n * C.joyMs, t => this.cerShow(q.her, 'joy', Math.min(n - 1, Math.floor(t / C.joyMs)), x, { flip, up: -1 }));
            await w.wait(C.holdMs);
            await (window.__skipCloseups ? null : w.showCloseup('bouquet'));
            s.events.off('postupdate', hide);
            q.her.setVisible(false);
            her.setAlpha(1);
            s.pose('stand');
            this.cerOver();
        });
    },

    // The end of it: caught, or she has left.
    cerOver() {
        const q = this.cer, s = this.scene;
        if (q.T === null) return;
        q.T = null;
        q.bouquet.setVisible(false);
        q.hearts.forEach(i => i.setVisible(false));
        q.bits.forEach(b => b.img.destroy());
        q.bits = [];
        for (const name of Object.values(WHO)) { const p = this.who(name); p?.sprite.setAlpha(1); if (p?.on) this.people.idle(p); }
        Object.values(q.figures).forEach(i => i.setVisible(false));
        this.world.refresh();
    },
};
