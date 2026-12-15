// The man under the hood dryer in the spa's salon (deck 11, 64 m, region 9; plan-the-rest row 70, the user's own, 2026-12-15: "let him sit at the hairdryer
// chair ... Sometimes he sneezes, and the cucumbers fly out. If they bump into Bumbusik, she sits down with cucumbers on her eyes, then respawn"; 11DJ, mirrored).
// A plain round on one clock: asleep with a slice on each eye, "Ah... ah...", "ACHOO!" and both slices fly into the room, at her eyes' height at first;
// his eyes shut a while, then a fresh slice out of his robe. He sits by the wall, his back to the doorway: she passes in front, and behind him is safe.
// **At her front only** a slice gets her (47: the built sit, the slice on her eyes till she is gone); at her back it bounces off her hair and drops (the user: "1").
// **Her dash** goes through the slices, and he hears neither it nor her shout (the user: "3"). **A tangerine** bounces off his belly (the user: "2").
// His pictures and the slice: tools/build_salon.py, assets/source/people/sneezer-raw/. He is washed as the salon is (12%); the slices are in full colour.

import { PLAYER, SNEEZER as C } from '../config.js';
import { sfx } from '../sfx.js';
import { t as word } from '../lang.js';

const FULL = 0, HALF = 1, EDGE = 2;         // slice.png's pictures
const TURN = [FULL, HALF, EDGE, HALF];

export class Sneezer {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;                     // { id, x: his picture's middle, y }
        this.clips = s.cache.json.get('sneezer-meta').clips;
        this.pic = s.add.sprite(def.x, def.y, 'sneezer', 0).setOrigin(0.5, 1).setDepth(D.decor + 0.12);
        this.slices = C.v.map(([vx, vy]) => ({ vx0: vx, vy0: vy, pic: s.add.image(def.x, def.y, 'cucumber', FULL).setVisible(false), on: false }));
        this.mask = s.add.image(0, 0, 'cucumber', FULL).setVisible(false);
        world.add([this.pic, ...this.slices.map(q => q.pic), this.mask]);
        const head = () => ({ x: def.x + C.word[0], y: def.y - C.word[1] + 10, top: def.y - C.word[1] });
        this.speech = s.popups.make('speech', head, 2);
        this.shout = s.popups.make('shout', head, 2).setText(word('say.achoo'));
        this.t = -C.ahMs - C.sleepMs;       // ms from his sneeze
        this.wear = this.wear.bind(this);
    }

    // What he shows `t` ms from his sneeze: [clip, frame].
    frameAt(t) {
        const loop = ms => Math.floor(((t + 1e6) / ms) % 16);
        if (t < -C.ahMs) return ['calm', loop(C.breathMs)];
        if (t < -C.ah2Ms) return ['sneeze', Math.min(4, 1 + Math.floor((t + C.ahMs) / 80))];
        if (t < -60) return ['sneeze', Math.min(14, 5 + Math.floor((t + C.ah2Ms) / 60))];
        if (t < 0) return ['sneeze', 16];
        for (const [end, i] of C.out) if (t < end) return ['sneeze', i];
        if (t < C.freshAt) return ['bare', loop(C.breathMs)];
        const i = Math.floor((t - C.freshAt) / C.freshMs);
        return i < this.clips.fresh[1] ? ['fresh', i] : ['calm', loop(C.breathMs)];
    }

    update(dt) {
        const s = this.scene, d = this.def, her = s.player, was = this.t;
        if (Math.abs(her.x - d.x) > 900 || Math.abs(her.y - d.y) > 300) return this.hush();
        this.t += dt * 1000;
        if (this.t >= C.freshAt + this.clips.fresh[1] * C.freshMs) this.t = -C.ahMs - C.sleepMs;
        const t = this.t, crossed = ms => was < ms && t >= ms;
        const [clip, i] = this.frameAt(t);
        this.pic.setFrame(this.clips[clip][0] + i);
        this.clip = clip;
        this.at = i;
        // His words and their sounds, where he is seen: on her deck, inside, in the picture.
        const view = s.cameras.main.worldView, seen = s.route === 'inside' && s.floorDeck === s.deckOfY(d.y) && d.x > view.x - 20 && d.x < view.right + 20;
        const say = t < -C.ahMs || t >= 0 ? null : t < -C.ah2Ms ? 'say.ah1' : 'say.ah2';
        if (say && say !== this.said) this.speech.setText(word(say));
        this.said = say;
        this.speech.setVisible(!!say && seen);
        this.shout.setVisible(t >= 0 && t < C.shoutMs && seen);
        if (crossed(-C.ahMs) || crossed(-C.ah2Ms)) sfx.at(d.x, d.y).breathIn();
        if (crossed(-170)) sfx.at(d.x, d.y).sneeze();
        if (crossed(0)) for (const q of this.slices) Object.assign(q, { on: true, down: false, off: false, x: d.x + C.from[0], y: d.y - C.from[1], vx: q.vx0, vy: -q.vy0, k: 0 });
        for (const q of this.slices) if (q.on) this.fly(q, dt, seen);
    }

    hush() {
        this.speech.setVisible(false);
        this.shout.setVisible(false);
    }

    fly(q, dt, seen) {
        const s = this.scene, d = this.def, D = s.DEPTH, floor = d.y - 2;
        q.k += dt;
        if (!q.down) {
            q.vy += C.gravity * dt;
            q.x += q.vx * dt;
            q.y += q.vy * dt;
            if (q.y >= floor) {
                q.down = true;
                q.y = floor;
                sfx.at(q.x, d.y).plip();
            } else this.meet(q);
            if (!q.on) return;
        }
        const left = (C.lieMs - this.t) / 400;
        if (left <= 0) {
            q.on = false;
            q.pic.setVisible(false);
            return;
        }
        // (Over her in its flight; on the floor she walks in front of it.)
        q.pic.setFrame(q.down ? HALF : TURN[Math.floor(q.k / 0.08) % 4]).setPosition(Math.round(q.x), Math.round(q.y)).setAlpha(Math.min(1, left))
            .setDepth(q.down ? D.decor + 0.13 : D.player + 0.03).setVisible(seen || q.down);
    }

    // In its flight, at her: on her eyes if she faces it, off her hair if it comes from behind.
    meet(q) {
        const s = this.scene, d = this.def, her = s.player;
        if (q.off || s.mode !== 'play' || s.route !== 'inside' || Math.abs(her.y - d.y) > 100 || her.y > d.y + 4) return;
        const h = her.body?.height || PLAYER.height;        // (crawling, she is under them)
        if (Math.abs(her.x - q.x) > PLAYER.bodyWidth / 2 + 3 || q.y < her.y - h - 3 || q.y > her.y) return;
        if (s.lungeSafe() || s.isSafe() || this.worn) return;
        if ((her.flipX ? -1 : 1) === Math.sign(q.vx)) {
            q.off = true;
            q.vx *= -C.bounce;
            q.vy = -30;
            sfx.at(q.x, q.y).plip();
            return;
        }
        if (this.world.carry) {
            q.on = false;
            q.pic.setVisible(false);
            return this.world.carryBox.spill(q.x, false, 'cucumber');
        }
        if (!s.scareContact(q.x, 'cucumber', { vx: q.vx })) return;
        q.on = false;
        q.pic.setVisible(false);
        sfx.splat();
        this.worn = { x: q.x, y: q.y, at: s.time.now, hx: her.x };
        s.events.on('postupdate', this.wear);
    }

    // The slice on her eyes, wherever her head is, until she is back at her checkpoint: from where it struck, in `onMs`.
    wear() {
        const s = this.scene, her = s.player, w = this.worn, h = s.popups.headOf(her);
        const still = s.gagPending || s.scareFrom || s.respawning || s.mode !== 'play';
        if (!still || Math.abs(her.x - w.hx) > 150 || s.time.now - w.at > 9000) {
            s.events.off('postupdate', this.wear);
            this.worn = null;
            this.mask.setVisible(false);
            return;
        }
        this.mask.setVisible(!!h && her.visible);
        if (!h) return;
        const k = Math.min(1, (s.time.now - w.at) / C.onMs), x = h.x + (her.flipX ? -1 : 1) * C.eye[0], y = h.y + C.eye[1];
        this.mask.setPosition(Math.round(w.x + (x - w.x) * k), Math.round(w.y + (y - w.y) * k)).setDepth(her.depth + 0.001);
    }

    // Her dash: they go through her, he takes no notice.
    lunged(kind) {
        return kind === 'cucumber';
    }

    // A tangerine thrown at him bounces off him, back the way it came, and lies there for her.
    offered(tn) {
        const d = this.def, img = tn.img, b = img.body;
        if (tn.route !== 'inside' || tn.resting || !b?.enable || !tn.thrown || Math.abs(b.velocity.x) < 20) return false;
        const dx = img.x - d.x, up = d.y - img.y, way = Math.sign(b.velocity.x);
        const part = C.body.find(([x0, x1, low, high]) => dx > x0 && dx < x1 && up > low && up < high);
        // (Only as it comes at him: one on its way off again, or over his head, is let be.)
        if (!part || tn.offMan) return false;
        tn.offMan = true;
        b.setVelocity(-way * C.fruit[0], -C.fruit[1]);
        sfx.at(img.x, img.y).thump();
        return false;
    }

    // (For the tests.)
    state() {
        return { t: this.t, clip: this.clip, at: this.at, worn: !!this.worn, speech: this.speech.visible, shout: this.shout.visible,
                 slices: this.slices.map(q => ({ on: q.on, down: !!q.down, off: !!q.off, x: q.x, y: q.y })) };
    }
}
