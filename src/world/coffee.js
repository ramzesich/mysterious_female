// The Great Outdoors' coffee station (deck 11, region 8's errand: the engineer's coffee; the user, 2026-12-06: "give it a
// similar treatment as the ice cream machine has"). E anywhere along the station (its source's `pour`, the station's
// middle, and `reach`): she steps beside the nearer of its two urns and faces it, crouches with a cup on its saucer under
// its tap (her `carry-crouch`'s lowest frame, the cup at her fists: the user, "since she is holding the cup in her hand,
// while it's being filled, the cup's level can be lower"), and fills it while E is held. The meter beside her, as the
// swirl's: grey, then a small orange section ("It has to be orange. Make it a small section"). Let go in the grey: a
// cup not full (`coffee-short`, which the engineer refuses: the cup is gone); in the orange: a full one (`coffee`). Past
// the orange: it overflows ("she drops the cup, it shatters, she is burnt gag, respawn"): the cup falls and breaks,
// and her hit (`MISHAPS.coffee`). The cup is the user's own (`assets/source/things/coffee-cup-by-hand.png`).
import { COFFEE } from '../config.js';
import { sfx } from '../sfx.js';
import { CROUCH_HOLDS, CROUCH_MS } from './carry.js';

export const coffee = {
    coffeeStation(src) {
        const s = this.scene, w = this.world, her = s.player;
        if (w.carry || s.holding || this.pour) return false;
        if (src.when && !w.cond(src.when)) return false;
        const taps = COFFEE.taps.map(d => src.x + d);
        const tap = taps.reduce((a, b) => (Math.abs(b - her.x) < Math.abs(a - her.x) ? b : a));
        const side = her.x < tap ? -1 : 1, stand = tap + side * CROUCH_HOLDS[2][0];
        const q = this.pour = { k: 0, ready: false, tap, side, floor: src.y, next: 0 };
        this.coffeeMeter ??= s.add.graphics().setDepth(s.DEPTH.fx + 0.4).setVisible(false);
        w.add([this.coffeeMeter]);
        w.cut(async () => {
            her.body.setVelocity(0, 0);
            if (Math.abs(her.x - stand) > 1) {
                s.pose('run', 0.6);
                her.setFlipX(stand < her.x);
                await w.tween({ targets: her, x: stand, duration: Math.abs(stand - her.x) * 9 + 40 });
            }
            her.setFlipX(side > 0);
            // (A cup from the station's stack, in her hands as she goes down: the carry's own crouch, as the pillows'.)
            w.carryBox.take('coffee-pour');
            const frames = s.cache.json.get('her-meta').anims['carry-crouch'];
            const at = k => { her.anims.stop(); her.setTexture('her', frames[k]); w.carryBox.crouchHold = CROUCH_HOLDS[k]; w.carryBox.update(); };
            for (const k of [0, 1, 2]) { at(k); await w.wait(CROUCH_MS); }
            q.ready = true;
            const end = await new Promise(resolve => { q.resolve = resolve; });
            this.coffeeMeter.setVisible(false);
            if (end === 'over') return this.coffeeOver(q);
            for (const k of [2, 1, 0]) { at(k); await w.wait(CROUCH_MS); }
            w.carryBox.crouchHold = null;
            if (end === 'none') {
                w.carryBox.drop();
                w.refresh();
            } else {
                w.carryBox.take(end === 'full' ? 'coffee' : 'coffee-short');
                if (end === 'full') sfx.done();
            }
            this.pour = null;
        });
        return true;
    },

    // Each frame while she holds the cup under the tap: E held fills it; the meter; let go, or past the orange, it ends.
    updateCoffee(dt, time, input) {
        const q = this.pour, s = this.scene;
        if (!q?.ready || q.over) return;
        if (input.activate) {
            q.k += (dt * 1000) / COFFEE.ms;
            if (time > q.next) {
                q.next = time + COFFEE.pourEveryMs;
                sfx.at(q.tap, q.floor).pour();
            }
        }
        // The meter, on the far side of the tap from her: grey, the small orange section, her mark.
        const mx = Math.round(q.tap - q.side * COFFEE.meterAside) - 4, my = q.floor - 86, H = 40;
        const m = this.coffeeMeter.clear().setVisible(true);
        m.fillStyle(0x2e222f, 1).fillRect(mx - 1, my - 1, 9, H + 2);
        m.fillStyle(0x9babb2, 1).fillRect(mx, my, 7, H);
        // (The bar ends where the orange does: past it there is nothing but the overflow.)
        const y = k => my + H - Math.round(Math.min(1, k / COFFEE.over) * H);
        m.fillStyle(0xf79617, 1).fillRect(mx, y(COFFEE.over), 7, y(COFFEE.full) - y(COFFEE.over));
        const at = y(q.k);
        m.fillStyle(0xffffff, 1).fillRect(mx - 3, at - 1, 13, 2);
        m.fillStyle(0x2e222f, 1).fillRect(mx - 3, at + 1, 13, 1);
        if (q.k > COFFEE.over) {
            q.over = true;
            return q.resolve('over');
        }
        if (input.activate) return;
        q.ready = false;
        q.resolve(q.k < COFFEE.none ? 'none' : q.k < COFFEE.full ? 'short' : 'full');
    },

    // Past the orange: the cup goes from her hands to the floor and breaks, a little coffee spilt; and her hit.
    async coffeeOver(q) {
        const s = this.scene, w = this.world, her = s.player, cup = w.carryBox.items[0];
        const img = s.add.image(cup.x, cup.y, 'things', 'coffee-saucer').setOrigin(0.5, 1).setFlipX(cup.flipX).setDepth(her.depth + 0.002);
        w.add([img]);
        w.carryBox.crouchHold = null;
        w.carryBox.drop();
        w.refresh();
        this.pour = null;
        await w.tween({ targets: img, y: q.floor, angle: q.side * 40, duration: 170, ease: 'Quad.easeIn' });
        img.destroy();
        sfx.at(img.x, q.floor).crash();
        // (Its pieces and the spilt coffee, drawn: a few white and navy bits flying out, a brown pool that fades.)
        const g = s.add.graphics().setDepth(her.depth + 0.002);
        w.add([g]);
        const bits = Array.from({ length: 7 }, (_, i) => ({ x: img.x, y: q.floor - 2, vx: (i - 3) * 16 + Phaser.Math.Between(-6, 6),
            vy: -Phaser.Math.Between(30, 60), c: i % 3 === 2 ? 0x2e3a6b : 0xf4f4f8 }));
        const t0 = s.time.now;
        const draw = () => {
            const t = (s.time.now - t0) / 1000;
            g.clear();
            g.fillStyle(0x5a3a22, Math.max(0, 1 - t / 1.4)).fillRect(Math.round(img.x) - 6, q.floor - 1, 13, 1);
            for (const b of bits) {
                const bx = b.x + b.vx * Math.min(t, 0.35), by = Math.min(q.floor - 1, b.y + b.vy * t + 220 * t * t);
                g.fillStyle(b.c, 1).fillRect(Math.round(bx), Math.round(by), 1, 1);
            }
            if (t > 1.4) {
                s.events.off('postupdate', draw);
                g.destroy();
            }
        };
        s.events.on('postupdate', draw);
        s.scareContact(q.tap, 'coffee', { force: true });
    },
};
