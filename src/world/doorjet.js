// Deck 6's sticker door (part 11's third round, row 87; the user, 2026-12-05: docs/part-11-round-3-log.md, the section
// "87: the water pistol at the sticker door"). Every `cycle` ms the cabin's door opens a little (its own ajar picture),
// the kid (the people's `kid`, made again for it) steps out of its left side into the gap facing aft, his back behind the
// wall's edge (his picture cut there) and the rest in front of the leaf swung into the cabin, 1 px under the floor line;
// he squirts, holding the frame with his smirk while the jet runs (the user: "Make his smirk stay on his face while he
// shoots water"), and steps back in; the door shuts. The jet is the deck 11 kid's stream, longer, in an arc down to the
// floor at `land` (the user: "make it reach the floor"); it stops at her, and at the delivery robot's near side (on its
// top she rides through it). In its way: soaked, the wet gag (16's), as the deck 11 kid's jet. Over it she cannot hop
// (158 px of it); it is passed between the squirts, or on the robot.

import { DOORJET as J } from '../config.js';
import { sfx } from '../sfx.js';
import { soakRide } from './movers.js';

const nearby = (s, d) => Math.abs(s.player.x - d.x) < 800 && Math.abs(s.player.y - d.y) < 300;

export class DoorJet {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x (the door's middle), y, land }
        this.door = null;
        this.p = world.people.add({ id: `${def.id}_kid`, who: 'kid', x: def.x, y: def.y, route: 'inside', face: 1,
                                    layer: 'back', owned: true, dy: -J.drop });
        if (this.p) {
            this.p.touch = null;
            this.p.gone = true;
        }
        this.g = s.add.graphics().setDepth(D.decor + 0.13);
        world.add([this.g]);
        this.stage = 'shut';
        this.hitAt = -1e9;
    }

    // The door as the corridor drew it (`cabinDoorsDrawn`), found once it is there.
    find() {
        const s = this.scene, d = this.def;
        const t = (s.cabinDoorsDrawn ?? []).filter(o => Math.abs(o.y - d.y) < 4 && Math.abs(o.x - d.x) < 24)
            .sort((a, b) => Math.abs(a.x - d.x) - Math.abs(b.x - d.x))[0];
        if (!t) return false;
        const left = t.img.x;
        this.door = { img: t.img, shut: t.frame, ajar: t.frame.replace('-bg', '-ajar-bg'), left, edge: left + J.edge };
        // (Out: 6 px past the mock's place; in: all of him behind the wall's edge. By his axis, the sheet's cell middle.)
        this.outX = left + J.out;
        this.inX = left + J.in;
        if (this.p) this.world.people.doorway(this.p, this.door.edge, this.door.edge + 80, d.y - 90, d.y + 2);
        return true;
    }

    // Where in its round, by the clock: [stage, k (0..1 through the stage), its start].
    where(time) {
        const t = (time + J.offset) % J.cycle;
        let at = 0;
        for (const [name, ms] of J.stages) {
            if (t < at + ms) return [name, (t - at) / ms];
            at += ms;
        }
        return ['shut', 0];
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = this.p;
        this.g.clear();
        if (!this.door && !this.find()) return;
        if (!nearby(s, d) || !p) return;
        const [stage, k] = this.where(time);
        const A = p.meta.anims, sq = A.squirt, wk = A.walk;
        const open = stage !== 'shut';
        this.door.img.setFrame(open ? this.door.ajar : this.door.shut);
        const here = s.route === 'inside' && Math.abs(s.player.y - d.y) < 100;
        if (stage !== this.stage) {
            if (here && stage === 'ajar') sfx.at(d.x, d.y).creak();
            if (here && stage === 'shut') sfx.at(d.x, d.y).doorShut();
            if (here && stage === 'jet') sfx.at(d.x, d.y).jet();
            if (here && stage === 'squirt') sfx.at(d.x, d.y).giggle();
            this.stage = stage;
        }
        const show = ['out', 'squirt', 'jet', 'unsquirt', 'back'].includes(stage);
        if (p.gone === show) {
            p.gone = !show;
            this.world.people.refresh();
        }
        if (!show) return;
        p.sprite.anims.stop();
        if (stage === 'out' || stage === 'back') {
            const f = stage === 'out' ? k : 1 - k;
            p.x = Math.round(this.inX + (this.outX - this.inX) * f);
            p.sprite.setFrame(wk[Math.floor((stage === 'out' ? k : 1 - k) * J.steps) % wk.length]);
        } else {
            p.x = this.outX;
            const n = stage === 'squirt' ? Math.min(J.hold, Math.floor(k * (J.hold + 1)))
                : stage === 'jet' ? J.hold : Math.min(sq.length - 1, J.hold + 1 + Math.floor(k * (sq.length - 1 - J.hold)));
            p.sprite.setFrame(sq[n]);
        }
        p.dir = 1;
        this.world.people.place(p);
        if (stage === 'jet') this.jet(time, k);
    }

    // The stream from his nozzle in an arc down to the floor at `land`: 2 px thick, a point every 2 px, glints moving
    // along it (the deck 11 kid's colours); its height over the floor along it rises a little first. A splash where it
    // meets her or the floor.
    jet(time, k) {
        const s = this.scene, d = this.def, g = this.g, her = s.player, floor = d.y;
        const x0 = this.outX + J.nozzle[0], y0 = floor + J.drop + J.nozzle[1], x1 = d.land, H0 = floor - y0;
        const h = f => H0 + 10 * f - (H0 + 10) * f * f, X = f => x0 + (x1 - x0) * f, Y = f => floor - h(f);
        // (It stops at her where she stands in its way, and at the robot's near side.)
        const fh = (her.x - 6 - x0) / (x1 - x0), feet = her.body.bottom;
        const inLine = s.route === 'inside' && fh > 0 && fh < 1 && feet > Y(fh) && feet - 56 < Y(fh);
        const R = this.world.movers.find(m => m.def && m.def.kind === 'robot' && Math.abs(m.def.y - floor) < 4);
        const fr = R ? (R.x - R.w / 2 + 3 - x0) / (x1 - x0) : 2;
        const stop = Math.min(inLine ? fh : 1, fr > 0 && fr < 1 ? fr : 1);
        const reach = Math.min(stop, k * 6), n = Math.max(4, Math.ceil(Math.abs(x1 - x0) * reach / 2));
        for (let i = 0; i <= n; i++) {
            const f = (i / n) * reach, x = X(f), y = Math.min(floor - 2, Y(f));
            g.fillStyle(0x8fd3ff, 1).fillRect(x - 1, y, 2, 1).fillStyle(0x4d9be6, 1).fillRect(x - 1, y + 1, 2, 1);
            if ((i + Math.floor(time / 40)) % 6 < 2) g.fillStyle(0xffffff, 1).fillRect(x - 1, y, 2, 1);
        }
        if (reach >= stop) {
            const sx = X(reach), sy = Math.min(floor - 2, Y(reach));
            for (let i = 0; i < 5; i++) {
                const a = (time / 70 + i * 0.37) % 1;
                const dx = stop < 1 ? Math.cos(i * 1.7 + time / 50) * 5 : (i - 2) * 2.5 * a * 2;
                const dy = stop < 1 ? Math.sin(i * 2.1 + time / 59) * 4 : -Math.sin(a * Math.PI) * (4 + i % 3 * 2);
                g.fillStyle(i % 2 ? 0xffffff : 0x4d9be6, 1).fillRect(sx + dx - 1, sy + dy, 2, 2);
            }
        }
        // Her hit, where it has reached her: soaked (16), and she squelches off aft, away from him.
        if (s.mode === 'play' && inLine && fh <= reach + 0.001 && time - this.hitAt > 3000) {
            this.hitAt = time;
            sfx.splashSmall();
            if (this.world.carry) return this.world.carryBox.spill(her.x, false, 'jet');
            s.scareContact(x0, 'jet', { ride: soakRide(s, floor, 1) });
        }
    }
}
