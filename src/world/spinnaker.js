// The Spinnaker Lounge (deck 12, 44 to 57.5 m), redecorated from the user's photos (2026-12-15: a window lounge, a bandstand under
// coloured glass, a bar in cherry wood; washed 12%). Its whole back is one picture (tools/build_spinnaker.py, `spinnaker-room`)
// just over the live sea and sky (the ship scene's `windowView`), which show through its panes; the bar's counter stands in front
// of the barman. The bandstand's seven lamps are calm until she plays the piano ("Alive while she plays", the user): then their
// beams come down on the stage, sweeping slowly, and at each note the colours move on one lamp and the beams flare
// (`piano` in src/world/bow.js: `play`, `note`, `rest`). And the two guests, each on a round of their own, their waits drawn anew each
// time: the lady reads, turns a page, now and then looks up; the old man sips his coffee. They take no notice of the piano (the user).

import { SPINNAKER as C } from '../config.js';
import { mix, hex, inside } from './bliss.js';

export class Spinnaker {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH.decor, L = this.L = s.cache.json.get('spinnaker');
        this.scene = s;
        this.def = def;             // { x: its left edge, y: its floor }
        this.left = def.x;
        this.top = def.y - L.height;
        this.level = 0;             // (how much of the show is on, 0 to 1)
        this.notes = 0;
        this.noteAt = -Infinity;
        const at = (x, y, key, depth) => s.add.image(this.left + x, this.top + y, key).setOrigin(0).setDepth(D + depth);
        const lens = s.textures.get('spinnaker-lens');
        L.lamps.forEach((l, i) => { if (!lens.has(`l${i}`)) lens.add(`l${i}`, 0, i * L.lens[0], 0, ...L.lens); });
        this.lamps = L.lamps.map(([x, y], i) => at(x, y, 'spinnaker-lens', 0.008).setFrame(`l${i}`).setOrigin(0));
        this.light = s.add.graphics().setDepth(D + 0.009);
        s.worldLayer.add([at(0, 0, 'spinnaker-room', 0.007), ...this.lamps, this.light, at(...L.counter, 'spinnaker-counter', 0.125)]);
        const [x0, y0, x1, y1] = L.panes;
        s.windowView.mask.fillRect(this.left + x0, this.top + y0, x1 - x0, y1 - y0);
        this.draw(0);
    }

    // She plays; a note of hers; she is done.
    play() { this.on = true; this.from = this.scene.time.now; }
    note() { this.notes++; this.noteAt = this.scene.time.now; }
    rest() { this.on = false; }

    draw(time) {
        const g = this.light.clear(), L = this.L, k = this.level, n = C.colours.length, foot = this.def.y, [s0, s1] = L.stage.map(x => this.left + x);
        const flare = Math.max(0, 1 - (time - this.noteAt) / C.noteMs), t = (time - (this.from ?? 0)) / 1000;
        L.lamps.forEach(([, , mid], i) => {
            const c = C.colours[(((i - this.notes) % n) + n) % n];
            this.lamps[i].setTint(hex(mix(mix(c, L.wall, L.wash), c, k)));
            if (k <= 0) return;
            const x = this.left + mid, to = x + Math.sin(t * C.sweep + i * 0.9) * C.swing, y = this.top + L.beams;
            const pts = inside([{ x: x - 3, y }, { x: x + 3, y }, { x: to + 15, y: foot }, { x: to - 15, y: foot }], s0, y, s1, foot);
            if (pts.length > 2) g.fillStyle(hex(c), (C.beam + C.note * flare) * k).fillPoints(pts, true);
        });
    }

    // A guest's round: one frame after another, each for its time; `next` writes the next stretch of it.
    guest(id, time, next) {
        const p = this.scene.world.people.byId[id];
        if (!p?.on) return;
        const g = (this.guests ??= {})[id] ??= { plan: [], until: time };
        if (time < g.until) return;
        if (!g.plan.length) g.plan = next(p.meta, g);
        const [frame, ms] = g.plan.shift();
        g.until = time + ms;
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    update(dt, time) {
        const her = this.scene.player, R = Phaser.Math.Between;
        if (her.x > this.left - 500 && her.x < this.left + this.L.width + 500 && Math.abs(her.y - this.def.y) < 200) {
            this.guest('amb_lounge_her', time, (m, g) => {
                g.left = (g.left ?? R(...C.pages)) - 1;
                const look = g.left < 0;
                if (look) g.left = R(...C.pages);
                return [[m.stand, R(...C.read)], ...(look ? m.anims.look.map((f, i) => [f, C.lookHold[i] ?? C.lookMs]) : m.anims.page.map(f => [f, C.pageMs]))];
            });
            this.guest('amb_lounge_him', time, m => [[m.stand, R(...C.rest)], ...m.anims.sip.map((f, i) => [f, C.sipHold[i] ?? C.sipMs])]);
        }
        const to = this.on ? 1 : 0;
        if (this.level === to && !to) return;
        const step = (dt > 1 ? dt : dt * 1000) / C.fadeMs;
        this.level = to > this.level ? Math.min(to, this.level + step) : Math.max(to, this.level - step);
        this.draw(time);
    }

    // (For the tests.)
    state() {
        return { level: this.level, notes: this.notes, tints: this.lamps.map(l => l.tintTopLeft) };
    }
}
