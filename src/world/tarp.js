// The boat walkway's tarp (part 11's third round, row 78 made over; the user, 2026-12-06: docs/part-11-round-3-log.md,
// the section "78: the tarp"). Deck chairs stacked under an olive-khaki canvas tarp in the walkway's empty bay, one
// corner loose. At rest the corner lies on the deck; a gust lifts it, it flutters out forward at her head's height and
// settles again (its round, tools/build_tarp.py's `round`); running aft at it, the gust answers her coming. It waits
// while she stands within its reach. Run into it while
// it is out, coming aft, it wraps her head: one of four clips by the phase of her run, her own run frame first with the
// world's flap at her face; she staggers blind, pulls it off, it lies on the deck again, she smooths her hair, and goes
// on from there (a nuisance, not a hit: the user, 2026-12-06, "Drop the respawn ... that's just a small nuisance, a
// visual addition"; no word over her, "Remove the speech bubble"). Jumped over, it is cleared. The stack is solid, a
// thing to hop onto, walk along and drop off ("Make the wrapped thing an obstacle, let her jump on top and walk on it");
// from aft the stack alone is the obstacle (the user's CL): off its forward end she passes the flap untouched.

import { TARP as T } from '../config.js';
import { sfx } from '../sfx.js';

const nearby = (s, d) => Math.abs(s.player.x - d.x) < 800 && Math.abs(s.player.y - d.y) < 300;
const here = (s, d) => s.route === d.route && s.mode === 'play' && Math.abs(s.player.y - d.y) < 60;

export class Tarp {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x (the stack's forward end), y (the walkway's floor), left (its canvas's left), rest }
        const m = s.cache.json.get('tarp-meta');
        this.meta = m;
        // (Its floor row on hers: her picture stands a px under the floor line, and so does it.)
        this.pic = s.add.sprite(def.left, def.y + 1, 'tarp', m.lie).setOrigin(0, 1).setDepth(world.depthFor(def.route) - 0.01);
        this.gag = s.add.sprite(def.left + m.gagLeft, def.y + 1, 'tarp-gag', 0).setOrigin(0, 1).setDepth(s.DEPTH.player).setVisible(false);
        world.add([this.pic, this.gag]);
        // (The stack: solid, its top where the canvas's top is, a px under it for her picture's sink.)
        const x0 = def.left + T.stack[0], x1 = def.left + T.stack[1];
        this.zone = s.add.zone(x0, def.y, x1 - x0, T.stack[2]).setOrigin(0, 1);
        s.physics.add.existing(this.zone, true);
        world.solids.push({ id: `${def.id}_stack`, route: def.route, x: (x0 + x1) / 2, y: def.y, items: [], zone: this.zone });
        this.steps = [...m.lift, ...Array.from({ length: T.flutters }, () => m.flutter).flat(), ...m.settle];
        this.state = 'rest';
        this.restFrom = null;
        this.t0 = 0;
        this.lastX = null;
    }

    // Her middle as her front, running aft, reaches the flap's reach.
    get edge() { return this.def.left + 2 - T.front; }

    // On the walkway's floor within its reach: between the flap's reach and the stack.
    inside(p) {
        return Math.abs(p.body.bottom - this.def.y) < 3 && p.x + T.front > this.def.left + 2 && p.x - T.front < this.def.left + this.meta.join;
    }

    step(time) { return Math.floor((time - this.t0) / 1000 * T.fps); }

    out(time) {
        const i = this.step(time);
        return this.state === 'blow' && i >= T.out[0] && i <= T.out[1];
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, m = this.meta;
        // (Seen only from its own route, as the walkway's things are, the world's `shown`: not across deck 7 behind it.)
        this.pic.setVisible(s.route === d.route || this.state === 'gag');
        if (this.state === 'gag') return;
        if (!nearby(s, d)) {
            this.lastX = null;
            return;
        }
        if (this.state === 'rest') {
            this.restFrom ??= time;
            // (It waits while she stands within its reach, and a breath after she has left it.)
            if (here(s, d) && this.inside(p)) this.restFrom = Math.max(this.restFrom, time - d.rest * 1000 + 300);
            // (It answers her coming: running aft at it on the walkway's floor, the gust begins so that the flap is fully
            // out as her front reaches it, once the lull after its last round is over.)
            const vx = p.body.velocity.x, eta = vx > 20 ? (this.edge - p.x) / vx : Infinity;
            const coming = here(s, d) && Math.abs(p.body.bottom - d.y) < 3 && eta > 0 && eta <= T.full / T.fps
                && time - this.restFrom >= T.lull * 1000;
            // (While she runs aft at it within `near` forward of it on the floor, it starts no round of its own: it waits for
            // her run, and answers it.)
            const ahead = here(s, d) && Math.abs(p.body.bottom - d.y) < 3 && vx > 20 && p.x < this.edge && p.x > this.edge - T.near;
            if (coming || (!ahead && time - this.restFrom >= d.rest * 1000)) {
                this.state = 'blow';
                this.t0 = time;
                sfx.at(d.x - 40, d.y - 40).cloth();
            }
        }
        if (this.state === 'blow') {
            // (While she runs at it, it flutters on: at the settle's first step it goes back a whole flutter, to the
            // flutter's first frame after its last, which loop.)
            const settle = this.steps.length - this.meta.settle.length;
            const vx = p.body.velocity.x, coming = here(s, d) && Math.abs(p.body.bottom - d.y) < 3 && vx > 20
                && p.x < this.edge && p.x > this.edge - T.near;
            if (coming && this.step(time) >= settle && this.step(time) < settle + 2) this.t0 += this.meta.flutter.length * 1000 / T.fps;
            const i = this.step(time);
            if (i >= this.steps.length) {
                this.state = 'rest';
                this.restFrom = time;
                this.pic.setFrame(m.lie);
            } else {
                this.pic.setFrame(this.steps[i]);
                // Run into it aft while it is out: on her feet, her front crossing its reach this frame.
                const onFloor = (p.body.blocked.down || p.body.touching.down) && Math.abs(p.body.bottom - d.y) < 3, edge = this.edge;
                if (this.out(time) && here(s, d) && onFloor && p.anims.currentAnim?.key === 'her-run' && p.body.velocity.x > 20
                    && this.lastX != null && this.lastX < edge + 1 && p.x >= edge) this.catch();
            }
        } else this.pic.setFrame(m.lie);
        this.lastX = p.x;
    }

    // Caught: the clip of the phase of her run she shows next (carrying something, she spills it instead, as at any hit).
    catch() {
        const p = this.scene.player, d = this.def;
        const f = (p.anims.currentFrame?.index ?? 1) - 1, n = f % 2 ? (f + 1) % 8 : f;
        this.key = `wrap${n}`;
        this.start = n === f ? 1 : 0;
        if (this.world.carry) this.world.carryBox.spill(d.left, false, 'tarp');
        else this.wrap();
    }

    // The wrap, a nuisance: she held (hidden) while the clip on her and the pull-off play on one clock, the stack bare
    // while the corner is on her; then she stands where the clip leaves her, facing aft, and goes on; the corner lies on
    // the deck as at rest, and the round begins again from there (waiting while she is within its reach).
    wrap() {
        const s = this.scene, p = s.player, m = this.meta, d = this.def;
        const wrap = m.gag[this.key].slice(this.start), seq = [...wrap, ...m.gag.off];
        this.state = 'gag';
        this.world.cut(async () => {
            p.setVisible(false);
            this.pic.setFrame(m.bare);
            this.gag.setFrame(seq[0]).setVisible(true);
            const t0 = s.time.now;
            await new Promise(resolve => {
                let last = -1;
                const tick = () => {
                    const i = Math.min(seq.length - 1, Math.floor((s.time.now - t0) / 1000 * T.gagFps));
                    if (i !== last) {
                        this.gag.setFrame(seq[i]);
                        if (i === Math.max(0, T.hit - this.start)) sfx.at(d.left, d.y - 40).cloth();
                        if (i === wrap.length + T.lands) sfx.at(d.left + 40, d.y).towelFlump();
                        last = i;
                    }
                    if (s.time.now - t0 >= seq.length * 1000 / T.gagFps) {
                        s.events.off('update', tick);
                        resolve();
                    }
                };
                s.events.on('update', tick);
            });
            p.body.reset(d.left + m.gagLeft + m.herEnd, p.y);       // (where the clip leaves her: its last frame is her stand)
            p.setFlipX(false).setVisible(true);
            s.pose('stand');
            this.gag.setVisible(false);
            this.pic.setFrame(m.lie);
            this.state = 'rest';
            this.restFrom = s.time.now;
        });
    }
}
