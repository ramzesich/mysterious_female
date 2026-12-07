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

    // A puff of smoke at (x, y), rising and drifting a little back from the way she faces, growing and fading; drawn by rule
    // (small soft circles, as the game's other smoke), over her.
    coffeePuff(x, y, face) {
        const s = this.scene, her = s.player, t0 = s.time.now, life = COFFEE.puffLife;
        const drift = -face * Phaser.Math.FloatBetween(2, 5), rise = Phaser.Math.FloatBetween(11, 16);
        const g = s.add.graphics().setDepth(her.depth + 0.02);
        this.world.add([g]);
        const draw = () => {
            const u = (s.time.now - t0) / life;
            g.clear();
            if (u >= 1) {
                s.events.off('postupdate', draw);
                g.destroy();
                return;
            }
            // (A darker grey core in it: pale alone, it was lost on the sky and her blouse.)
            const px = x + drift * u + Math.sin(u * 6) * 0.8, py = y - rise * u, r = 1.5 + 2 * u, a = 0.85 * (1 - u * u);
            g.fillStyle(0xd9dee2, a).fillCircle(px, py, r);
            g.fillStyle(0x8f9aa3, a * 0.75).fillCircle(px - 0.5, py + 0.5, r * 0.6);
        };
        s.events.on('postupdate', draw);
    },

    // Past the orange: her burnt gag (tools/build_coffee_burn.py: the coffee over the rim onto her hands, she jerks back,
    // the cup falls and breaks, she shakes her hand and blows on her fingers), played as a thing's gag (the ship scene's
    // `thingGag`: she hidden, the clip where she crouched, turned the way she faces; then her checkpoint).
    coffeeOver(q) {
        const s = this.scene, w = this.world, her = s.player, M = s.cache.json.get('coffee-burn');
        w.carryBox.crouchHold = null;
        w.carryBox.drop();
        w.refresh();
        this.pour = null;
        const east = !her.flipX, px = Math.round(her.x);
        // (Mirrored as her own sprite is: her column at +d east is at -1 - d west.)
        const left = east ? px - M.mid + M.x0 : px - (M.w - (M.mid - M.x0));
        const g = s.add.sprite(left, q.floor - M.floor + M.y0, 'coffee-burn', 0).setOrigin(0, 0).setFlipX(!east).setDepth(her.depth);
        w.add([g]);
        sfx.at(q.tap, q.floor).pour();
        s.gagEnd = null;
        s.scareContact(q.tap, 'coffee', { force: true, ride: {
            play: done => {
                const t0 = s.time.now, ms = 1000 / M.fps;
                let broke = false, puffAt = 0;
                const step = () => {
                    const k = Math.min(M.frames - 1, Math.floor((s.time.now - t0) / ms));
                    if (g.frame.name !== k) g.setFrame(k);
                    // (A little smoke off her burnt hand: the user, 2026-12-06. A puff from her hand in this frame, every
                    // `COFFEE.puffMs` through the burn and her first shakes.)
                    if (k >= M.smoke[0] && k <= M.smoke[1] && s.time.now >= puffAt) {
                        puffAt = s.time.now + COFFEE.puffMs;
                        const [hx, hy] = M.hands[k];
                        this.coffeePuff(g.x + (east ? hx : M.w - 1 - hx) + 0.5, g.y + hy, east ? 1 : -1);
                    }
                    if (!broke && k >= M.breakAt) {
                        broke = true;
                        sfx.at(g.x, q.floor).crash();
                    }
                    if (s.time.now - t0 < M.frames * ms) return;
                    s.events.off('postupdate', step);
                    done();
                };
                s.events.on('postupdate', step);
            },
            show: () => g.destroy(),
        } });
        // (Nothing took her, a blink after a gull's take: no gag, the clip goes.)
        if (!s.gagEnd) g.destroy();
    },
};
