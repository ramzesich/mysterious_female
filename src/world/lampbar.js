// The lighting booth's bar of lamps (deck 7's catwalk over the stage; the user, 2026-12-14: "Let's do B, but it will be a one-time
// raise. When raised, the lamp bar stays raised"). It hangs low across the catwalk on two cables, its three lamps dark, on the way to
// the words on the handrail's end: too low to crawl under, and nobody climbs over it between the cables. E at the booth's
// console (`booth_console`, tools/population.py): she presses a key, a motor hums, it goes up over her head and stays there for good
// (the flag `lampbar`), and its lamps come on one after the other. She is free as soon as the key is pressed. Walked or dashed
// into, it only rattles. The art: tools/build_lamp_bar.py.
import { LAMPBAR as L } from '../config.js';
import { sfx } from '../sfx.js';

export class LampBar {
    constructor(world, thing) {
        const s = world.scene, m = s.cache.json.get('lampbar'), room = world.rooms?.lighting?.def ?? world.data.rooms.find(r => r.id === 'lighting');
        this.world = world;
        this.scene = s;
        this.meta = m;
        this.x0 = room.x0;
        this.top = thing.y - m.grating;     // the room's picture's top
        this.floor = thing.y;
        const depth = this.depth = world.depthFor('lighting') + 0.02, at = (key, [x, y], frame) => s.add.image(this.x0 + x, this.top + y, key, frame).setOrigin(0).setDepth(depth);
        this.beams = m.beams.map((b, i) => at('lampbar-beams', b, i).setAlpha(0));
        this.cables = m.cables.map(x => s.add.rectangle(this.x0 + x, this.top + 19, 1, 1, 0x9babb2).setOrigin(0).setDepth(depth));
        this.truss = at('lampbar-truss', m.truss);
        this.lamps = m.lamps.map((b, i) => at('lampbar-lamps', b, i));
        const items = [...this.beams, ...this.cables, this.truss, ...this.lamps];
        world.add(items);
        world.things.push({ id: 'prop_lampbar', x: this.x0 + m.truss[0] + m.truss[2] / 2, y: thing.y, route: 'lighting', items });
        // (To the ceiling: between its cables there is no room for her. For her alone: a tangerine goes through under it.)
        this.zone = s.add.zone(this.x0 + m.truss[0], thing.y, m.truss[2], m.grating).setOrigin(0, 1);
        s.physics.add.existing(this.zone, true);
        world.solids.push({ id: 'blk_lampbar', x: this.zone.x, y: thing.y, route: 'lighting', items: [], zone: this.zone, hers: true });
        this.t0 = null;             // when the motor started, the scene's clock
        this.hitAt = -Infinity;
        this.lit = [false, false, false];
        this.place(0);
    }

    get raised() { return this.world.progress.has('lampbar'); }

    // E at the console.
    raise() {
        const s = this.scene, w = this.world, her = s.player;
        if (w.carry || s.holding || s.towel || this.raised) return false;
        w.cut(async () => {
            await w.story.stepTo(this.x0 + L.at, false);
            const pic = s.add.image(this.x0 + this.meta.press[0], this.top + this.meta.press[1], 'lampbar-press', 0).setOrigin(0).setDepth(s.DEPTH.player);
            w.add([pic]);
            her.setVisible(false);
            for (const [k, ms] of L.press) {
                pic.setFrame(k);
                if (k === L.hit) {
                    sfx.at(her.x + 16, this.floor).breaker();
                    this.t0 = s.time.now + L.after;
                    this.hummed = false;
                    w.progress.setFlag('lampbar');
                }
                await w.wait(ms);
            }
            pic.destroy();
            her.setVisible(true);
            s.pose('stand');
        });
        return true;
    }

    // The bar `up` px over where it hangs, its lamps `dx` px aside (each its own).
    place(up, dx = [0, 0, 0]) {
        const m = this.meta;
        this.up = up;
        this.truss.setY(this.top + m.truss[1] - up);
        this.lamps.forEach((l, i) => l.setPosition(this.x0 + m.lamps[i][0] + dx[i], this.top + m.lamps[i][1] - up));
        this.cables.forEach(c => c.setSize(1, Math.max(0, m.truss[1] - up - 19)));
        const shut = m.grating - m.foot + up < L.clear;
        this.zone.body.enable = shut;
        // (While it is in her way it is in front of her: on hands and knees her head reaches in behind the first lamp.)
        [this.truss, ...this.lamps].forEach(i => i.setDepth(shut ? this.scene.DEPTH.player + 0.02 : this.depth));
    }

    light(i, on) {
        if (this.lit[i] === on) return;
        this.lit[i] = on;
        this.lamps[i].setFrame(on ? i + 3 : i);
        this.beams[i].setAlpha(on ? 1 : 0);
    }

    update(dt, time) {
        const s = this.scene, m = this.meta;
        if (this.raised) {
            const t = this.t0 === null ? Infinity : time - this.t0, mid = this.x0 + m.truss[0] + m.truss[2] / 2;
            if (t < 0) return;
            if (t < Infinity && !this.hummed) {
                this.hummed = true;
                sfx.at(mid, this.floor - 60).liftMove(L.rise);
            }
            const k = Math.min(1, t / (L.rise * 1000)), e = k * k * (3 - 2 * k), up = Math.round(m.rise * e);
            if (up !== this.up) {
                this.place(up);
                if (up === m.rise && t < Infinity) sfx.at(mid, this.floor - 60).hatch();
            }
            this.lamps.forEach((_, i) => {
                const u = t - L.rise * 1000 - L.lamps - i * L.each, [a, b, c] = L.blink, on = u >= c || (u >= a && u < b);
                if (on && u >= c && !this.lit[i] && t < Infinity) sfx.at(this.lamps[i].x, this.floor - 60).lampOn();
                this.light(i, on);
            });
            if (t > L.rise * 1000 + L.lamps + 3 * L.each + L.blink[2]) this.t0 = null;
            return;
        }
        // Down: walked or dashed into, its lamps knock about a little.
        const p = s.player.body;
        // (Going down on hands and knees right against it she is twice as wide at once, deeper in it than the physics puts back.)
        if (s.route === 'lighting' && p.right > this.zone.body.left + 1 && p.center.x < this.zone.body.left + 16) s.player.x -= p.right - this.zone.body.left;
        const against = s.route === 'lighting' && (p.blocked.right || p.touching.right) && Math.abs(p.right - this.zone.body.left) < 2;
        if (against && !this.against && time - this.hitAt > L.again) {
            this.hitAt = time;
            sfx.at(this.zone.x, this.floor - 40).rattle();
        }
        this.against = against;
        const u = (time - this.hitAt) / L.sway;
        this.place(0, u < 1 ? this.lamps.map((_, i) => Math.round(1.4 * (1 - u) * Math.sin((time - this.hitAt) / 55 - i * 1.1))) : undefined);
    }
}
