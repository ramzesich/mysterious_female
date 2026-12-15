// The steward's round (deck 9, region 4; the user's VJ with VN, 2026-12-13, in place of the luggage stacked across the corridor and
// his jammed trolley behind it). Mixed into the Story.
//
// His trolley, heaped to the ceiling with pillows, fills the corridor at 182 m: he pulls at it from its forward side and it only
// gives a little. Nothing of hers moves it from there, nor does her dash. The way behind it is through the family's two cabins (in at
// 175.6 m, out at 183.6), on hands and knees through the children's fort: crawling is learned there. From behind she pushes it
// forward and he pulls, walking backwards; at three cabin doors he lets go and steps out of the door's way, an arm takes two pillows
// in, and the pile comes down onto the trolley. With the last two in he thanks her, tosses her his card, and wheels the empty
// trolley aft, in at the crew door, and is gone for good (`steward_gone`).
//
// One trolley, the game's own (`thing:steward-trolley-bare`); his clips are of him alone, his hands where its handle is
// (assets/source/people/steward-raw/apart.py). A delivery is one clock (`q.T`), every picture set from it; the scene composed
// before it was built: docs/part-11-round-3/deck9/r18_scene.py.

import { sfx } from '../sfx.js';
import { STEWARD } from '../config.js';

const HALF = 21;                // px from the trolley's picture's left edge to its middle

export const steward = {
    setupSteward() {
        const s = this.scene, w = this.world, P = this.P;
        const cart = w.pushables.find(t => t.id === 'cart_steward'), st = this.who('npc_steward');
        this.stewardCart = cart;
        if (!cart || !st || !s.textures.get('things').has('steward-trolley-bare')) return;
        // (His card given and the game loaded again before he was in at his door: he is gone.)
        if (P.has('steward') && !P.has('steward_gone')) P.save.flags.push('steward_gone');
        const img = cart.items[0], depth = img.depth;
        img.setOrigin(HALF / img.width, 1);
        st.sprite.setDepth(depth + 0.005);
        st.owned = true;                // (her cry and a thrown tangerine are nothing to him: both his hands are full)
        st.dir = 1;
        // The pile: three lots of two, under the trolley's own posts; an arm and a door a little open, for whichever door it is.
        const thing = (key, d) => { const i = s.add.image(0, cart.y, 'things', key).setOrigin(0, 1).setDepth(d).setVisible(false); w.add([i]); return i; };
        const lots = STEWARD.lots.map((l, i) => thing(`pillow-lot-${i + 1}`, depth - 0.001));
        const arm = thing('pillow-hand', depth + 0.004);
        const leaf = s.add.image(0, cart.y, 'shipart', 'door-cabin-ajar-bg').setOrigin(0.5, 1).setDepth(depth - 0.004).setVisible(false);      // (over the door it stands for: the family's is drawn nearer than the corridor's)
        w.add([leaf]);
        cart.items.push(...lots);       // (shown, pulsing with it)
        this.round = { cart, st, img, lots, arm, leaf, depth, served: 0, T: null, sway: 0, moved: -1e9 };
        cart.stopAt = cart.doors[0] + STEWARD.stop;
        // (On the trolley from the start: through the intro, before the first update, they lay at the world's edge, a speck in
        // the sky.)
        this.stewardPile(cart.x, null, 0);
    },

    updateSteward(time) {
        const q = this.round, P = this.P;
        this.fortHint();
        if (!q) return;
        if (P.has('steward_gone')) {
            if (!q.gone) this.stewardGone();
            return;
        }
        if (q.away) return this.stewardAway(time);
        if (P.has('cart_free')) return this.stewardFree();
        const s = this.scene, { cart, st } = q, held = s.pushing === cart && s.mode === 'push';
        if (held && !q.begun) {
            // (His wish is heard: no more of it over his head.)
            q.begun = true;
            st.bubble = { ...st.bubble, when: 'flag:steward_gone' };
        }
        if (q.T === null && cart.x <= cart.stopAt + 0.01) {
            q.T = time;
            q.done = {};
        }
        if (q.T !== null) return this.stewardDelivers(time - q.T);
        // Between two doors: along with it as she pushes (his steps, `tugwalk`), still while she only holds it, tugging at it alone.
        if (q.lastX !== undefined && q.lastX !== cart.x) q.moved = time;
        q.lastX = cart.x;
        const moving = time - q.moved < 150;
        // (His steps are run backwards: he walks backwards, and the clip as made steps forward under him, "a moonwalk", the user.)
        const clip = moving ? 'tugwalk' : 'tug', k = moving ? 7 - Math.floor(time * STEWARD.walkFps / 1000) % 8 : held ? 0 : Math.floor(time * STEWARD.tugFps / 1000) % 8;
        const give = moving || held ? 0 : STEWARD.gives[k];
        this.stewardPic(clip, k, cart.x - STEWARD.grip - give, true);
        this.stewardPile(cart.x - give, moving || !held ? time : null, 0);
    },

    // Him in one frame of a clip, his frame's middle at x (`atHandle`: in the trolley's picture, his head at its far side).
    stewardPic(clip, k, x, atHandle = false) {
        const st = this.round.st, f = st.meta.anims[clip];
        st.state = 'acting';
        st.x = x;
        st.dir = 1;
        st.bubbleDx = atHandle ? STEWARD.head : 0;
        st.sprite.anims.stop();
        st.sprite.setFrame(f[((k % f.length) + f.length) % f.length]);
        this.people.place(st);
    },

    // The trolley's picture and the lots still on it: `x` its middle; `time`, for the pile's sway, or null: still; `lift`: px the
    // pile over the lot just gone has still to fall.
    stewardPile(x, time, lift, pulled = null) {
        const q = this.round, L = STEWARD.lots, on = !this.P.has('cart_free');
        q.img.x = x;
        const base = L[Math.min(q.served, 2)].up;
        q.lots.forEach((img, i) => {
            const gone = !on || i < q.served;
            img.setAlpha(gone ? 0 : 1);
            if (gone || i === pulled) return;
            const up = L[i].up - base + lift, flat = i > 0 && up < 2.5;
            img.setTexture('things', `pillow-lot-${i + 1}${flat ? '-flat' : ''}`).setCrop();
            const sway = time === null ? 0 : Math.round(Math.sin(time / 190) * 0.7 * (i - q.served));
            img.setPosition(x - HALF + L[i].x + sway, q.cart.y - STEWARD.rail - Math.round(up));
        });
    },

    // At a door, `ms` after the trolley came to it (the marks: `STEWARD`).
    stewardDelivers(ms) {
        const q = this.round, S = STEWARD, { cart, st, lots, arm, leaf } = q, i = q.served, door = cart.doors[i], x = cart.x;
        const last = i === 2, once = (name, at, fn) => { if (ms >= at && !q.done[name]) { q.done[name] = true; fn(); } };
        const grips = S.openMs + S.reachMs, pulls = grips + S.gripMs, shuts = pulls + S.pullMs, shut = shuts + S.shutMs;
        // Him: off the handle and back, out of the door's way; in again once the pillows are in (after the last he stays).
        const at = x - S.grip + S.head, away = door - S.aside;
        if (ms < S.backMs) this.stewardPic('walk', 5 - Math.floor(ms / 90), at + (away - at) * ms / S.backMs);
        else if (!last && ms >= S.inMs) this.stewardPic('tug', 0, x - S.grip, true);
        else if (!last && ms > S.inMs - S.backMs) this.stewardPic('walk', Math.floor(ms / 90), away + (at - away) * (ms - S.inMs + S.backMs) / S.backMs);
        else this.stewardPic('idle', Math.floor(ms / 250), away);
        // The door a little open, the arm out of its gap to the pillows, and in with them.
        once('open', 0, () => sfx.at(door, cart.y).door());
        leaf.setPosition(door, cart.y).setVisible(ms < shut);
        const cut = door - S.frame, lot = lots[i], L = S.lots[i];
        const p = Math.min(1, Math.max(0, (ms - pulls) / S.pullMs)) ** 2;
        const left = x - HALF + L.x, dx = -p * (left + lot.width - cut + 2), sag = Math.round(Math.min(1, p * 1.6) * S.sag);
        // (Each shown only aft of the gap's edge, by its own columns.)
        const clip = (img, ix, up) => {
            const c = Math.max(0, Math.min(img.width, cut - Math.round(ix)));
            img.setPosition(Math.round(ix), cart.y - up).setCrop(c, 0, img.width - c, img.height).setVisible(c < img.width);
        };
        const reach = Math.sin(Math.PI / 2 * Math.min(1, Math.max(0, (ms - S.openMs) / S.reachMs)));
        if (ms > S.openMs && ms < shuts) clip(arm, cut - arm.width * (1 - reach) + dx, S.rail - sag + 1);
        else arm.setVisible(false);
        // The pile over it: down onto the trolley as it goes from under it, with a small bounce.
        const falls = ms - (pulls + S.pullMs * S.dropAt), h = last ? 0 : S.lots[i + 1].up - L.up, tf = Math.sqrt(2 * h / S.g);
        this.stewardPile(x, null, 0, i);
        if (!last) for (let n = i + 1; n < 3; n++) {
            const under = S.lots[n].up - S.lots[i + 1].up, b = falls - tf;
            const off = falls <= 0 ? h : b < 0 ? h - S.g * falls * falls / 2 : b < 130 ? 2 * Math.sin(Math.PI * b / 130) : 0;
            const up = under + off, flat = up < 2.5;
            lots[n].setTexture('things', `pillow-lot-${n + 1}${flat ? '-flat' : ''}`).setCrop();
            lots[n].setPosition(x - HALF + S.lots[n].x, cart.y - S.rail - Math.round(up));
        }
        if (p < 1) {
            lot.setAlpha(1);
            clip(lot, left + dx, S.rail - sag);
        } else lot.setAlpha(0);
        if (!last) once('flump', pulls + S.pullMs * S.dropAt + tf, () => sfx.at(x, cart.y).towelFlump());
        once('shut', shuts + S.shutMs / 2, () => sfx.at(door, cart.y).doorShut());
        if (ms < (last ? shut : S.goMs)) return;
        leaf.setVisible(false);
        arm.setVisible(false);
        q.served++;
        q.T = null;
        if (last) return cart.release();
        cart.stopAt = cart.doors[q.served] + S.stop;
    },

    // The pillows all in: he stands forward of the last door, turned to her (and gives her his card if a load of the game came
    // between: `stewardThanks`, src/world/story.js).
    stewardFree() {
        const q = this.round, s = this.scene, her = s.player, { st, cart } = q;
        q.lots.forEach(i => i.setAlpha(0));
        q.arm.setVisible(false);
        if (this.thanking) return;
        st.bubbleDx = 0;
        if (!q.stood) {
            q.stood = true;
            q.served = 3;
            q.img.x = cart.x;
            st.x = cart.doors[2] - STEWARD.aside;
            st.idle = 'idle';
            st.sprite.setDepth(q.depth + 0.005);
            this.people.idle(st);
            this.people.place(st);
        }
        this.faceHer(st);
        if (!this.P.save.cards.includes('hk')) {
            if (s.mode === 'play' && s.route === 'inside' && Math.abs(her.y - st.y) < 4 && Math.abs(her.x - st.x) < 130) this.stewardThanks();
        } else if (!q.away) q.away = { t0: s.time.now + STEWARD.offMs, from: st.x };
    },

    // He takes the handle and wheels the trolley aft, in at the crew door at the corridor's end, and is gone (at once when she is far off).
    stewardAway(time) {
        const q = this.round, S = STEWARD, s = this.scene, her = s.player, a = q.away, { st, cart } = q;
        const ms = time - a.t0;
        if (ms < 0) return this.faceHer(st);
        const hold = cart.x - S.grip + S.head;
        if (ms < S.backMs) return this.stewardPic('walk', Math.floor(ms / 90), a.from + (hold - a.from) * ms / S.backMs);
        const x = cart.x + (ms - S.backMs) * S.wheelSpeed / 1000, lamp = a.lamp ??= s.checkpoints.find(c => c.id === 'cp_9_mid');
        q.img.setDepth(q.depth);
        q.img.x = x;
        this.stewardPic('wheel', Math.floor((ms - S.backMs) * S.wheelFps / 1000), x - S.grip, true);
        const door = lamp?.x ?? cart.x + 900, cut = door - S.leaf;
        // (The door opens for them, and stays as its lamp has it after.)
        if (!a.open && lamp?.door && x + HALF > cut - 26) {
            a.open = true;
            sfx.at(door, cart.y).door();
            if (!lamp.active) s.setDoorArt(lamp.door, `${lamp.frame}-ajar`);
        }
        for (const [img, left] of [[q.img, x - HALF], [st.sprite, st.x - 40]]) {
            const w = Math.max(0, Math.min(img.width, Math.round(cut - left)));
            img.setCrop(0, 0, w, img.height).setAlpha(w > 0 ? 1 : 0);
        }
        const far = s.route !== 'inside' || Math.abs(her.y - cart.y) > 60 || Math.abs(her.x - x) > 620;
        if (far || st.x - 40 > cut) {
            if (a.open && lamp?.door) {
                if (!far) sfx.at(door, cart.y).doorShut();
                if (!lamp.active) s.setDoorArt(lamp.door, lamp.frame);
            }
            this.P.setFlag('steward_gone');
            this.stewardGone();
            this.world.refresh();
        }
    },

    stewardGone() {
        const q = this.round;
        q.gone = true;
        for (const i of [q.img, q.arm, q.leaf, ...q.lots, q.st.sprite]) i.setAlpha(0).setVisible(false);
    },

    // The one hint of crawling, at the children's fort, the first she has to crawl through (it was at the linen room's cart, which
    // keeps it for a game that comes there first): learned and shown as she comes up to either side of it.
    fortHint() {
        const s = this.scene, P = this.P, p = s.player;
        if (s.route !== 'adjoin' || s.mode !== 'play' || P.has('hint_crawl')) return;
        const low = this.world.low.find(l => l.route === 'adjoin');
        if (!low || !(p.body.blocked.down || p.body.touching.down) || p.x < low.x0 - STEWARD.fortNear || p.x > low.x1 + STEWARD.fortNear) return;
        if (!P.knows('crawl')) P.learn('crawl');
        P.setFlag('hint_crawl');
        this.world.hint('hint.crawl');
    },
};
