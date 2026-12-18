// Guest Services (deck 5's atrium; the user, 2026-12-14): the letters left for her at the desk. From the start, at every E
// the next of them, round and round, as her songs at the piano, on from the last one after a load too (`letters` in the config, `turns` in the save;
// the user, 2026-12-18), with empty hands (until the first time, an envelope in the receptionist's cloud: the flag `letter`): the receptionist turns to her, ducks under the counter, comes up with a plain envelope and
// holds it out; Bumbusik takes it and it opens full screen; any key, and she hands it back, free as the receptionist puts it
// away. No chime and no count. (Nothing but a letter itself says whom it is from.) The art: tools/build_guest_services.py.
import { GUEST_SERVICES, VIEW } from '../config.js';
import { language } from '../lang.js';
import { nextTurn, tookTurn } from '../save.js';
import { sfx } from '../sfx.js';

export const guestServices = {
    letter(thing) {
        const s = this.scene, w = this.world, her = s.player, G = GUEST_SERVICES.letter;
        const desk = this.who('npc_reception'), meta = s.cache.json.get('guest-services');
        const frames = s.cache.json.get('her-meta').anims['bell-tap'];
        if (w.carry || s.holding || s.towel || !desk) return false;
        thing.used = true;          // (no E until the envelope is put away)
        const { page, scale } = nextTurn(this.P.save, 'letter', G.letters, 'page');
        const sp = desk.sprite, floor = thing.y;
        const counter = s.worldLayer.list.find(o => o.texture?.key === 'atrium-counter');
        // (Her own picture gives way to the clip's, laid over the counter, whose first frame is she turned to Bumbusik.)
        const give = s.add.image(counter.x - counter.width / 2 + meta.at[0], counter.y - counter.height + meta.at[1], 'guest-give', 0)
            .setOrigin(0).setDepth(counter.depth + 0.001);
        const env = s.add.image(0, 0, 'guest-envelope').setOrigin(0, 1).setDepth(s.DEPTH.player - 0.001).setVisible(false);
        w.add([give, env]);
        sp.setAlpha(0);             // (not its `visible`: the people set that themselves each time the world is looked over)
        const play = async steps => { for (const [f, ms] of steps) { give.setFrame(f); await w.wait(ms); } };
        // Her reach, by her bell's clip: the envelope in her fist (px ahead of her middle, px up to its foot).
        const reach = async (k, ms, held) => {
            her.anims.stop();
            her.setTexture('her', frames[k]);
            env.setVisible(!!held);
            if (held) env.setPosition(her.x - G.fist[k][0] - 2, floor - G.fist[k][1]);
            await w.wait(ms);
        };
        w.cut(async () => {
            await this.stepTo(G.at + counter.x, true);
            await play(G.give.map(([f, ms]) => [f, ms]));
            for (const [k, ms] of G.out) await reach(k, ms, false);
            sfx.at(thing.x, floor).give();
            give.setFrame(meta.empty);
            this.P.setFlag('letter');
            for (const [k, ms] of G.back) await reach(k, ms, true);
            give.setFrame(0);
            tookTurn(this.P.save, 'letter', page);
            await w.library.panel(`guest-letter-${page.replace('{lang}', language())}`, { scale });
            // Handed back: the same the other way.
            await reach(G.back.at(-1)[0], 260, true);
            give.setFrame(meta.empty);
            for (const [k, ms] of [...G.back].reverse().slice(1)) await reach(k, ms, true);
            sfx.at(thing.x, floor).give();
            give.setFrame(meta.held);
            for (const [k, ms] of [...G.out].reverse()) await reach(k, ms, false);
            s.pose('stand');
            play([...G.give].reverse()).then(() => {
                give.destroy();
                env.destroy();
                sp.setAlpha(1);
                thing.used = false;
            });
        });
        return true;
    },

    // The paging microphone (`sec_mic`, the twenty-fifth secret; the user, 2026-12-14): she taps it to see whether it is on; it
    // squeals all over the atrium; her hands and everyone's on its floor over their ears, the camera out to the whole floor, glass
    // door to glass door; then they look at her, the camera is back, and she turns to us and shrugs, free. An accident. One clock,
    // `T`, set after the world's own update each frame; the people's frames are its, `held` from their own ways.
    deskMic(thing) {
        const s = this.scene, w = this.world, her = s.player, G = GUEST_SERVICES.mic, cam = s.cameras.main;
        if (w.carry || s.holding || s.towel) return false;
        const counter = s.worldLayer.list.find(o => o.texture?.key === 'atrium-counter'), L = s.cache.json.get('atrium-walls');
        const left = counter.x - L.counter, right = left + cam.width, floor = thing.y;      // (the atrium is as wide as the screen at half its zoom)
        const ears = s.cache.json.get('her-meta').anims.ears;
        const total = G.tap.reduce((t, [, ms]) => t + ms, 0) / 1000, end = total + G.squeal, over = end + G.back + G.home;
        w.cut(async () => {
            await this.stepTo(counter.x + G.at, true);
            this.squeal = true;
            const tap = s.add.image(her.x + 37, floor - 87, 'guest-tap', 0).setOrigin(1, 0).setFlipX(true).setDepth(s.DEPTH.player);
            w.add([tap]);
            her.setVisible(false);
            const folk = w.people.list.filter(p => p.on && p.route === 'inside' && p.meta.anims.wince && Math.abs(p.y - floor) < 10 && p.x > left && p.x < right);
            // (Those of the decks over and under, drawn in front of her layer at a rail, would show on the closed side out there.)
            const others = w.people.list.filter(p => p.route === 'inside' && Math.abs(p.y - floor) > 72 && Math.abs(p.y - floor) < 600 && p.x > left - 60 && p.x < right + 300)
                .map(p => [p.sprite, p.sprite.alpha]);
            for (const p of folk) { p.held = true; p.state = 'acting'; p.sprite.anims.stop(); }
            const from = { x: cam.midPoint.x, y: cam.midPoint.y }, b = cam.getBounds(), bounds = [b.x, b.y, b.width, b.height];
            cam.stopFollow();
            cam.removeBounds();
            // A clip's frame at T for hands that go up at `a` and come down from `z` (-1: at their sides).
            const hands = (T, a, z, n) => T < a ? -1 : T < z ? Math.min(n - 1, Math.floor((T - a) * 1000 / G.ms)) : 2 - Math.floor((T - z) * 1000 / G.ms);
            const ease = k => { k = Phaser.Math.Clamp(k, 0, 1); return k * k * (3 - 2 * k); };
            await new Promise(done => {
                let T = 0, tok = -1, howled = false;
                const step = (time, delta) => {
                    T += delta / 1000;
                    // Her tap, then her hands over her ears.
                    let t = T * 1000, f = null;
                    for (const [k, ms] of G.tap) { if (t < ms) { f = k; break; } t -= ms; }
                    if (f !== null) {
                        tap.setFrame(f);
                        if (G.toks.includes(f) && f !== tok) { tok = f; sfx.at(thing.x, floor).micTok(); }
                    } else {
                        if (!howled) { howled = true; sfx.at(thing.x, floor).micSqueal(G.squeal); }
                        tap.setVisible(false);
                        her.setVisible(true);
                        const k = hands(T, total, end, ears.length - 1);
                        her.anims.stop();
                        her.setTexture('her', k < 0 ? 0 : ears[k + 1]);
                    }
                    folk.forEach((p, i) => {
                        const W = p.meta.anims.wince, k = hands(T, total + 0.04 + G.lag * i, end + 0.05 * i, W.length);
                        p.sprite.setFrame(k < 0 ? p.meta.stand : W[k]);
                        if (T > end + G.turn || (p.id === 'npc_reception' && T > total - 0.25)) p.sprite.setFlipX(p.x > her.x);
                    });
                    // The camera: out as it squeals, home once they have looked at her. (The zoom by its ratio; the middle by the
                    // screen's share of the way, so that the frame closes on the view as the zoom does.)
                    const e = ease((T - total - 0.05) / G.out) - ease((T - end - G.back) / G.home), z = VIEW.zoom * 0.5 ** e;
                    const m = (1 / z - 1 / VIEW.zoom) * VIEW.zoom;
                    for (const [sp, alpha] of others) sp.setAlpha(z < VIEW.zoom ? 0 : alpha);
                    cam.setZoom(z);
                    cam.centerOn(Math.round(from.x + ((left + right) / 2 - from.x) * m), Math.round(from.y + (floor - 134 - from.y) * m));
                    if (T < over) return;
                    s.events.off('postupdate', step);
                    done();
                };
                s.events.on('postupdate', step);
            });
            for (const [sp, alpha] of others) sp.setAlpha(alpha);
            tap.destroy();
            cam.setZoom(VIEW.zoom);
            cam.setBounds(...bounds);
            s.followHer();
            for (const p of folk) { p.held = false; w.people.idle(p); w.people.place(p); }
            this.squeal = false;
            s.pose('stand');
            s.mode = 'play';
            s.shrug();
            w.secretFound(thing.id);
        });
        return true;
    },
};
