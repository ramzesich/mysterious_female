// The casino's chip machine (deck 7, 166.8 m, `haz_chips_3`; after the secrets' refinement 16, the user, 2026-12-06: "we'll
// apply a similar logic to the chip spilling machine", then settled one question at a time): the pair of slot machines
// there, drawn again by the jackpot's pieces (tools/build_jackpot.py: the pair, its right machine's lever, its own reels,
// the lights), the casino lady on the pair's stool, her back to us. She leans to the right machine's lever and pulls it
// (her frames `jackpot-slot-lady`, the knob in her fist frame by frame), lets go, the reels spin and stop one by one: half
// her pulls win, at random, on three green sevens, the lights, and the chips pour out of the tray (behind her, in sight
// under her seat), each in an arc, a bounce and a roll to where it lies; they lie 4 s, flicker, go. A loss stops on a mix.
// Her next pull waits `SLOT.wait` from the reels' stop or the chips' going. Running on the chips she slips (1), as on the
// old spill this replaces; standing on them or hopping them is nothing. A tangerine is nothing to her (the user). One
// clock: every picture of a round a function of the time since her pull began (`update`).
import { SLOT } from '../config.js';
import { sfx } from '../sfx.js';

export class ChipMachine {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, half (px): the spill's half width, round the pair's middle }
        this.meta = s.cache.json.get('jackpot');
        const pic = world.mapPiece('slot-pair', def.x, def.y);
        this.ok = !!pic && s.textures.exists('jackpot-slot-lady') && s.textures.exists('jackpot-slot-reels');
        if (!this.ok) return;
        pic.setVisible(false);
        const x0 = Math.round(pic.x - pic.width * pic.originX), y0 = Math.round(pic.y - pic.height * pic.originY);
        this.x0 = x0;
        this.y0 = y0;
        const d = pic.depth, M = this.meta;
        const add = (key, frame, dx, dy, dd) => world.add([s.add.sprite(x0 + dx, y0 + dy, key, frame).setOrigin(0).setDepth(d + dd)])[0];
        this.pair = add('jackpot-pair', 'pair-lt', 0, 0, 0);
        this.reels = add('jackpot-slot-reels', 'own-lt', M.reels[0], M.reels[1], 0.001);
        this.lights = add('jackpot-lights', '0-lt', 0, 0, 0.002).setVisible(false);
        this.lever = add('jackpot-lever', '0-lt', 0, 0, 0.003);
        // (The chips under her: out of the tray behind her, in sight under her seat; on the floor in front of the pair.)
        this.chips = world.add([s.add.graphics().setDepth(d + 0.0035)])[0];
        this.lady = add('jackpot-slot-lady', 'reach-0-lt', M.lady[0], M.lady[1], 0.004);
        // Her pull's frames by time, and the moment she lets go.
        let t = 0;
        this.steps = SLOT.pull.map(([clip, i, knob, ms]) => { const st = { at: t, ms, frame: `${clip}-${i}`, knob }; t += ms; return st; });
        this.pullMs = t;
        this.letGoMs = this.steps[SLOT.letGo].at;
        this.round = null;          // { from, outcome, stops, ... } from her pull's start until the next wait
        this.next = null;           // when her next pull begins
        this.forceWin = null;       // (the playtests: the next outcome, true or false)
        this.hold = false;          // (the playtests: the chips kept on the floor while it is true)
        this.pours = 0;             // (how many wins have poured, for the playtests)
    }

    set(sprite, name) {
        if (sprite.frame.name !== `${name}-lt`) sprite.setFrame(`${name}-lt`);
    }

    // The round's outcome: half her pulls win, at random.
    toss() {
        const win = this.forceWin ?? Math.random() < SLOT.win;
        this.forceWin = null;
        return win ? 'win' : `lose${Phaser.Math.Between(0, this.meta.losses - 1)}`;
    }

    // Where the chips will lie (the spill's two metres round the pair's middle, heaped toward it).
    rests() {
        const d = this.def, out = [];
        for (let i = 0; i < SLOT.chips; i++) {
            const off = Phaser.Math.Between(-d.half + 4, d.half - 4);
            out.push({ x: d.x + off, y: d.y - Phaser.Math.Between(0, Math.abs(off) < d.half / 2 ? 5 : 2), colour: SLOT.colours[i % SLOT.colours.length] });
        }
        return out;
    }

    // A chip `t` ms after it leaves the tray: its foot's place, or null once it lies at its rest.
    drop(t, rest) {
        const D = SLOT.drop, sx = this.x0 + SLOT.tray[0], sy = this.y0 + SLOT.tray[1];
        const mid = rest.x + 2 * Math.sign(rest.x - sx || 1);
        if (t < D.out) {
            const u = t / D.out;
            return { x: sx + (mid - sx) * u, y: sy - D.hop * Math.sin(Math.PI * Math.min(1, u * 1.6)) + (rest.y - sy) * u * u };
        }
        t -= D.out;
        if (t < D.bounce) return { x: mid, y: rest.y - D.up * Math.sin(Math.PI * t / D.bounce), landed: true };
        t -= D.bounce;
        if (t < D.roll) {
            const u = t / D.roll;
            return { x: mid + (rest.x - mid) * (1 - (1 - u) ** 2), y: rest.y, landed: true };
        }
        return null;
    }

    drawChips(r, k) {
        const g = this.chips.clear();
        for (let i = 0; i < r.rests.length; i++) {
            const tk = k - i * SLOT.pourEvery;
            if (tk < 0) break;
            const rest = r.rests[i], p = this.drop(tk, rest);
            const x = Math.round(p ? p.x : rest.x), y = Math.round(p ? p.y : rest.y);
            g.fillStyle(0x2e222f, 1).fillRect(x - 3, y - 3, 7, 3);
            g.fillStyle(rest.colour, 1).fillRect(x - 2, y - 3, 5, 2);
            g.fillStyle(0xffffff, 0.7).fillRect(x - 1, y - 3, 2, 1);
        }
    }

    update(dt, time) {
        if (!this.ok) return;
        const s = this.scene, p = s.player, d = this.def;
        const near = Math.abs(p.x - d.x) < 800 && Math.abs(p.y - d.y) < 200;
        if (!this.round) {
            this.next ??= time + SLOT.wait;
            if (!near || time < this.next) return;
            this.round = { from: time, outcome: this.toss(), stops: 0, clicked: false, spun: false };
        }
        const r = this.round, k = time - r.from;
        // Her pull, the knob in her fist; then her at rest.
        const step = k < this.pullMs ? this.steps.find(st => k >= st.at && k < st.at + st.ms) : null;
        this.set(this.lady, step ? step.frame : 'reach-0');
        this.set(this.lever, String(step ? step.knob : 0));
        if (!r.clicked && k >= this.steps[SLOT.click].at) { r.clicked = true; sfx.at(d.x, d.y).lever(); }
        if (k < this.letGoMs) return;
        // The reels: spinning from her letting go, stopping one by one.
        const t = k - this.letGoMs, stops = [0, 1, 2].map(j => SLOT.spinMs + j * SLOT.stopMs);
        if (!r.spun) { r.spun = true; sfx.at(d.x, d.y).reels((SLOT.spinMs + 2 * SLOT.stopMs) / 1000); }
        const stopped = stops.filter(at => t >= at).length;
        while (r.stops < stopped) { r.stops++; sfx.at(d.x, d.y).reelStop(); }
        this.set(this.reels, stopped === 3 ? r.outcome : `${r.outcome}-s${stopped}-${Math.floor(t / SLOT.reelMs) % this.meta.phases}`);
        if (stopped < 3) return;
        const after = t - stops[2];
        if (r.outcome !== 'win') {
            this.round = null;
            this.next = time + SLOT.wait;
            return;
        }
        // A win: the machine's little win, its lights, the chips.
        if (!r.won) { r.won = true; this.pours++; sfx.at(d.x, d.y).slot(); r.rests = this.rests(); }
        this.lights.setVisible(after < SLOT.lightsFor);
        if (this.lights.visible) this.set(this.lights, String(Math.floor(after / SLOT.lightsMs) % 2));
        const pour = after - SLOT.pourAfter;
        if (pour < 0) return;
        const D = SLOT.drop, landing = D.out, settled = (SLOT.chips - 1) * SLOT.pourEvery + D.out + D.bounce + D.roll;
        const gone = settled + SLOT.lie;
        if (pour >= gone && !this.hold) {
            this.chips.clear().setAlpha(1);
            this.round = null;
            this.next = time + SLOT.wait;
            return;
        }
        if (pour <= settled + 50) this.drawChips(r, pour);
        if (!r.clatter && pour >= landing) { r.clatter = true; sfx.at(d.x, d.y).chips(); }
        if (!r.clatter2 && pour >= landing + (SLOT.chips / 2) * SLOT.pourEvery) { r.clatter2 = true; sfx.at(d.x, d.y).chips(); }
        this.chips.setAlpha(!this.hold && gone - pour < SLOT.flicker && Math.floor(time / 90) % 2 ? 0.35 : 1);
        // On the floor (from the first chip's landing): running on them, she slips.
        if (pour < landing) return;
        r.lying = true;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        if (s.mode === 'play' && s.route === 'inside' && onFloor && Math.abs(p.y - d.y) < 3 && Math.abs(p.x - d.x) < d.half
            && Math.abs(p.body.velocity.x) > 20) {
            if (this.world.carry) this.world.carryBox.spill(d.x, false, 'chips');
            else if (s.lungeSafe()) this.world.lunged('chips', d.x);
            else {
                sfx.slip();
                s.scareContact(p.x - Math.sign(p.body.velocity.x) * 10, 'chips');
            }
        }
    }
}
