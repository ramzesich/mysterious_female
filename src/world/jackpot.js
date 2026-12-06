// The casino's jackpot (deck 7, the secrets' refinement 16, the user, 2026-12-06): the pair of slot machines under the
// MONEY JACKPOT sign, its right machine the one that pays. The map's own picture of the pair is hidden and drawn again by
// its pieces (tools/build_jackpot.py): the pair, the lever's knob and shaft, the three reels, the lights; each in its
// 12% wash like the pair (`<n>-lt`), so that it pulses where E would pull as the map's muted pieces do (src/highlight.js).
// E: she walks to the lever's side, faces it and pulls it (her `lever-pull`, the knob in her fist frame by frame); she
// lets go, the reels spin and stop one by one on a tangerine; the jackpot's lights and bells; three tangerines out of the
// tray, down onto the carpet, a bounce, a roll to where they lie, none under her; then the chime. The reels keep their
// three tangerines for good. One clock: the machine's every frame a function of the time since she let go (`update`).
import { JACKPOT } from '../config.js';
import { sfx } from '../sfx.js';

export class Jackpot {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;
        this.meta = s.cache.json.get('jackpot');
        const pic = world.mapPiece('slot-pair', def.x, def.y);
        this.ok = !!pic && s.textures.exists('jackpot-pair');
        if (!this.ok) return;
        pic.setVisible(false);
        // (The pair's top left, as the map draws it; each piece on the pair's own canvas from there.)
        const x0 = Math.round(pic.x - pic.width * pic.originX), y0 = Math.round(pic.y - pic.height * pic.originY);
        this.x0 = x0;
        this.y0 = y0;
        const d = pic.depth, M = this.meta;
        const won = world.save.seen.includes(def.id) || world.progress.has(def.flag);
        const add = (key, frame, dx, dy, dd) => world.add([s.add.sprite(x0 + dx, y0 + dy, key, frame).setOrigin(0).setDepth(d + dd)])[0];
        this.pair = add('jackpot-pair', 'pair-lt', 0, 0, 0);
        this.reels = add('jackpot-reels', won ? 'won-lt' : 'own-lt', M.reels[0], M.reels[1], 0.001);
        this.lights = add('jackpot-lights', '0-lt', 0, 0, 0.002).setVisible(false);
        this.lever = add('jackpot-lever', '0-lt', 0, 0, 0.003);
        this.run = null;            // { from: the time she let go, stops passed, tangerines } while it pays
        this.fruit = [];
    }

    // A piece's frame in its wash, or in full colour where the pulse has it so (its frame without `-lt`).
    frame(sprite, name) {
        const full = !String(sprite.frame.name).endsWith('-lt');
        if (sprite.frame.name !== (full ? name : `${name}-lt`)) sprite.setFrame(full ? name : `${name}-lt`);
    }

    // E at it (the world's thing): her walk to the lever, her pull, and the machine's run.
    pull() {
        const s = this.scene, w = this.world, her = s.player, J = JACKPOT, e = this.def;
        if (!this.ok || this.run || w.carry) return false;
        const anim = s.cache.json.get('her-meta').anims['lever-pull'];
        if (!anim) return false;
        w.cut(async () => {
            const stand = e.x + J.stand;
            her.setFlipX(stand < her.x);
            if (Math.abs(stand - her.x) > 1) {
                s.pose('run', 0.6);
                await w.tween({ targets: her, x: stand, duration: Math.abs(stand - her.x) * J.walk + 40 });
            }
            her.setFlipX(true);
            s.pose('stand');
            her.body.reset(stand, e.y);
            her.anims.stop();
            // Her pull, frame by frame; the knob where her fist has it.
            for (let i = 0; i < anim.length; i++) {
                her.setFrame(anim[i]);
                if (i === J.release) this.letGo(s.time.now);
                else if (!this.run) this.frame(this.lever, String(J.grip[i]));
                if (i === 1) sfx.at(e.x, e.y).lever();
                await w.wait(1000 / J.pullFps);
            }
            s.pose('stand');
            // (She stands and watches until the last tangerine lies still.)
            while (this.run && !this.run.done) await w.wait(50);
            w.secretFound(e.id);
            w.progress.setFlag(e.flag);
            for (const f of this.fruit) f.img.destroy();
            this.fruit = [];
        });
        return true;
    }

    letGo(time) {
        const e = this.def, J = JACKPOT;
        this.run = { from: time, stops: 0, poured: 0, done: false, rests: this.rests() };
        sfx.at(e.x, e.y).reels((J.spinMs + 2 * J.stopMs) / 1000);
    }

    // Where its tangerines lie (the world's own, waiting on its flag: tan_7_jackpot), nearest the tray first.
    rests() {
        const e = this.def, w = this.world;
        const mine = w.pending.filter(t => t.needs === e.flag).map(t => ({ id: t.id, x: t.x, y: t.y - (Number(t.on) || 0) }));
        return mine.sort((a, b) => Math.abs(a.x - (this.x0 + JACKPOT.tray[0])) - Math.abs(b.x - (this.x0 + JACKPOT.tray[0])));
    }

    // A tangerine `t` ms after it leaves the tray: its foot's place, or null when it lies at its rest.
    drop(t, rest) {
        const J = JACKPOT, D = J.drop, sx = this.x0 + J.tray[0], sy = this.y0 + J.tray[1], fy = rest.y;
        const mid = rest.x + 4 * Math.sign(rest.x - sx || -1);       // (it rolls back a few px to where it lies)
        if (t < D.out) {
            const u = t / D.out;
            return { x: sx + (mid - sx) * u * 0.5, y: sy + 5 - D.hop * Math.sin(Math.PI * Math.min(1, u * 1.6)) + (fy - sy - 5) * u * u };
        }
        t -= D.out;
        const xb = sx + (mid - sx) * 0.5;
        if (t < D.bounce) {
            const u = t / D.bounce;
            return { x: xb + (mid - xb) * u, y: fy - D.up * Math.sin(Math.PI * u), bounced: true };
        }
        t -= D.bounce;
        if (t < D.roll) {
            const u = t / D.roll;
            return { x: mid + (rest.x - mid) * (1 - (1 - u) ** 2), y: fy };
        }
        return null;
    }

    update(dt, time) {
        if (!this.ok || !this.run) return;
        const s = this.scene, J = JACKPOT, e = this.def, r = this.run, t = time - r.from;
        // The lever springs back.
        this.frame(this.lever, String(Math.max(0, Math.round(J.grip[J.release] * (1 - t / J.springMs)))));
        // The reels: spinning, stopping one by one, all three on a tangerine.
        const stops = [0, 1, 2].map(k => J.spinMs + k * J.stopMs);
        const stopped = stops.filter(at => t >= at).length;
        while (r.stops < stopped) {
            r.stops++;
            sfx.at(e.x, e.y).reelStop();
            if (r.stops === 3) sfx.at(e.x, e.y).jackpot();
        }
        this.frame(this.reels, stopped === 3 ? 'won' : `s${stopped}-${Math.floor(t / J.reelMs) % this.meta.phases}`);
        // The lights, once they are all three.
        const lit = t - stops[2];
        this.lights.setVisible(lit >= 0 && lit < J.lightsFor);
        if (this.lights.visible) this.frame(this.lights, String(Math.floor(lit / J.lightsMs) % 2));
        // The tangerines out of the tray (until they lie still: then the world's own take their places, `pull`).
        const D = s.DEPTH;
        if (!r.done) r.rests.forEach((rest, k) => {
            const tk = lit - J.pourAfter - k * J.pourEvery;
            if (tk < 0) return;
            let f = this.fruit[k];
            if (!f) {
                // (On the carpet in front of the machine, as the world's own will lie: behind her.)
                f = this.fruit[k] = { img: this.world.add([s.add.image(0, 0, 'tangerine').setOrigin(0.5, 1).setDepth(D.props + rest.y * 1e-7)])[0] };
            }
            const p = this.drop(tk, rest);
            if (p?.bounced && !f.landed) { f.landed = true; sfx.at(rest.x, rest.y).plop(); }
            f.img.setPosition(Math.round(p ? p.x : rest.x), Math.round(p ? p.y : rest.y));
            if (!p && k === r.rests.length - 1) r.done = true;
        });
        if (!r.rests.length && lit > J.pourAfter) r.done = true;
        if (r.done && lit >= J.lightsFor) {
            this.lights.setVisible(false);
            this.frame(this.lever, '0');
            this.run = { ...r, over: true };
            this.ok = false;           // (it has paid: it stays on its three tangerines)
        }
    }
}
