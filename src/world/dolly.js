// Deck 7's duty-free carton on its cart in Tradewinds (part 11's third round, row 31; the user, 2026-12-06: the layout
// DL, its look try E, "When we hop on top of it, it slides a few meters in the direction of our hop"; EB, EF). A thing
// to hop, solid as the standing carts (`world.solids`, so the tangerines meet it too). Hopped onto, it rolls the data's
// `roll` m the way of her hop (her speed as she lands, else the way she faces), slowing evenly to a stop in `DOLLY.secs`,
// with her riding on its top; it stays where it stops and rolls again on her next hop, **any hop** (the user, 2026-12-06:
// "any time we jump on it, it must move"): its only limits are the shop's glass doors, where it stops at the door's face
// with a bump, and stands still only when hopped onto toward the door it already stands against. **She is held where
// she lands** ("she stops where she lands, the crate moves, and when the crate almost stopped, she can move again"):
// standing, no key moves her, until its speed is down to `DOLLY.free` of its start (or a door stops it). It is drawn in
// front of the basket's tangerine as it passes; she still picks it up riding over it. Stopped against a door, she opens
// the door by E from its top (`atDoor`). She rides as on the delivery robot: its step added to her picture and her body
// together after the physics.

import { PLAYER, DOLLY } from '../config.js';
import { sfx } from '../sfx.js';

export class Dolly {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y (the floor), x0, x1 (its middle's limits), frame, roll (m) }
        this.x = def.x;
        // (In front of what lies on the shop's displays, the basket's tangerine as it passes, and behind her.)
        this.img = world.image(def.x, def.y, def.frame).setOrigin(0.5, 1).setDepth(world.depthFor(def.route) + 0.002);
        world.add([this.img]);
        // (As a standing cart's: 6 px narrower than its picture, its top 3 px under the picture's.)
        this.w = this.img.width - 6;
        this.h = this.img.height - 3;
        this.zone = s.add.zone(def.x, def.y, this.w, this.h).setOrigin(0.5, 1);
        s.physics.add.existing(this.zone, true);
        world.solids.push({ id: def.id, route: def.route, x: def.x, y: def.y, items: [this.img], zone: this.zone });
        // (Its way: the shop from door to door, its ends short of each door's face: ShipScene `stopShort`.)
        this.span = s.spanOn(def.x, def.x0, def.x1, def.y, this.img.width / 2);
        this.rolling = null;        // { from, dir, end, clicked }
        this.carry = 0;
        this.wasOn = false;
        this.onPre = () => { this.vx = s.player?.body?.velocity.x ?? 0; };
        this.onPost = () => {
            const p = s.player;
            if (this.carry && p?.body) {
                p.x += this.carry;
                p.body.x += this.carry;
            }
            this.carry = 0;
        };
        s.events.on('preupdate', this.onPre);
        s.events.on('postupdate', this.onPost);
        s.events.once('shutdown', () => {
            s.events.off('preupdate', this.onPre);
            s.events.off('postupdate', this.onPost);
        });
    }

    // Standing on its top.
    on(p, any = false) {
        const s = this.scene, b = p.body;
        return s.route === this.def.route && (any || b.blocked.down || b.touching.down)
            && Math.abs(b.bottom - (this.def.y - this.h)) < 3 && Math.abs(p.x - this.x) < this.w / 2 + PLAYER.bodyWidth / 2;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (Math.abs(p.x - this.x) > 900 || Math.abs(p.y - d.y) > 300) return;
        const on = s.mode === 'play' && this.on(p);
        // Landed on it from a hop, any hop: it rolls the way she was going (or faces, hopping on the spot), unless the
        // shop's door is right there that way.
        if (on && !this.wasOn && !this.rolling) {
            const dir = Math.abs(this.vx ?? 0) > DOLLY.minVx ? Math.sign(this.vx) : (p.flipX ? -1 : 1);
            const end = dir < 0 ? this.span.lo : this.span.hi;
            if ((end - this.x) * dir > 1) {
                this.rolling = { from: this.x, dir, end, t0: time, dist: d.roll * 48, clicked: 0 };
                this.hold();
            }
        }
        // (Held, she is on it whatever the mode says.)
        this.wasOn = on || (!!this.held && this.on(p, true));
        const r = this.rolling;
        if (!r) return;
        // (Slowing evenly: v0 = 2 dist / T; gone u(t) = v0 (t - t^2 / 2T); a door on the way stops it at its face.)
        const T = DOLLY.secs, t = Math.min((time - r.t0) / 1000, T), v0 = 2 * r.dist / T;
        let to = r.from + r.dir * v0 * (t - t * t / (2 * T));
        let done = t >= T, bump = false;
        if ((to - r.end) * r.dir >= 0) { to = r.end; done = bump = true; }
        const step = to - this.x;
        this.x = to;
        this.img.x = this.zone.x = to;
        this.zone.body.updateFromGameObject();
        if ((on || this.held) && step) this.carry += step;
        // (Held, she is out of play, where the pickups are looked at: she still takes what she rides over, the basket's tangerine.)
        if (this.held) s.checkPickups();
        // (Its wheels: a turn's sound every `click` px rolled.)
        const gone = Math.abs(to - r.from);
        if (gone - r.clicked >= DOLLY.click) {
            r.clicked = gone;
            sfx.at(this.x, d.y).roll();
        }
        if (done) {
            this.rolling = null;
            if (bump) sfx.at(this.x, d.y).cartBump();
        }
        // (Let go as it has almost stopped: its speed down to `free` of its start, at t = T (1 - free), or at a door.)
        if (this.held && (done || t >= T * (1 - DOLLY.free))) this.letGo();
    }

    // Standing on it where it has stopped against the shop's door, she opens the door by E (the user, 2026-12-06: "Make her
    // be able to open the glass doors, when standing on the carton, when the carton is blocking her way to the door"):
    // ShipScene `useBulkheadDoor` asks each mover.
    atDoor(b) {
        const p = this.scene.player;
        if (this.rolling || this.held || Math.abs(b.floor - this.def.y) > 4 || !this.on(p)) return false;
        return Math.abs(b.x - this.x) - b.w / 2 - this.img.width / 2 <= 6;
    }

    // She stands where she landed while it rolls: no key moves her (as the hammock's walk to her seat holds her).
    hold() {
        const s = this.scene, p = s.player;
        p.body.setVelocityX(0);
        s.pose('stand');
        this.held = () => p.body.setVelocityX(0);
        s.mode = 'scripted';
        s.script = this.held;
    }

    letGo() {
        const s = this.scene;
        if (s.script === this.held) {
            s.script = null;
            s.mode = 'play';
        }
        this.held = null;
    }

    // (A scene or a fright that took her over meanwhile: she is no longer ours to hold.)
    respawned() { this.held = null; }

    // (For the tests.)
    state() { return { x: this.x, rolling: !!this.rolling }; }
}
