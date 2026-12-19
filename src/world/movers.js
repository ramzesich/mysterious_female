// Things that move by themselves (docs/population.md §1): the delivery robot she can ride (a
// `platform`), the gulls (one creature with a few states and a rule per place), the stage's light
// (the casino's chips are its chip machine's now: src/world/chips.js), and deck 9's housekeeping hour: the vacuum that darts out of a doorway, the
// towel stack, the sprinkler, the door that flies open, the "Do Not Disturb" door. Pictures:
// assets/sprites/things (tools/build_things.py).

import { PLAYER, CAMERA, CRY, GAGS, VIEW, POPCORN, BALLOONS, PAINTING, MOP, HANDOVER } from '../config.js';
import { sfx } from '../sfx.js';
import { rumble } from '../rumble.js';

const M = 48;

// The delivery robot (deck 6's forward cabins): a tall tray-carrying robot that trundles the
// corridor. It stops and beeps while she is in its way; she hops onto its top and it carries her
// along. Run into, it bounces her as a passenger does (10f, her checkpoint; the user, 2026-12-02: "he also bounces
// her. So does the other robot"). Deck 6's (`seek`) sets off toward her as soon as she is in its corridor (it waited at
// its end until she was within 900 px, and the user never met it).
const ROBOT_SINK = 2;

export class Robot {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;
        this.x = def.x;
        this.dir = 1;
        this.pausedUntil = 0;
        // (Seen from the side since 2026-11-25, standing 2 px into the floor, `ROBOT_SINK`: the user. Her top is its
        // picture's, so the ride's platform is that much lower too.)
        this.sprite = s.add.image(def.x, def.y + ROBOT_SINK, 'things', 'robot').setOrigin(0.5, 1).setDepth(D.props + 0.04);
        this.w = this.sprite.width + 6;
        this.h = this.sprite.height - 1 - ROBOT_SINK;
        this.zone = s.add.zone(def.x, def.y, this.w, this.h).setOrigin(0.5, 1);
        s.physics.add.existing(this.zone, true);
        // (Its run short of any door or wall across the deck: ShipScene `stopShort`.)
        const span = s.spanOn(def.x, def.x0, def.x1, def.y, this.w / 2);
        this.x0 = span.lo;
        this.x1 = span.hi;
        this.beep = s.add.text(def.x, def.y - this.h - 6, '♪', {
            fontFamily: 'Verdana, sans-serif', fontSize: '9px', fontStyle: 'bold', color: '#0b5e65', resolution: 4,
        }).setOrigin(0.5, 1).setDepth(D.fx).setVisible(false);
        world.add([this.sprite, this.beep]);
        // She rides along on its top: its step since the last frame added to her picture and her body together once
        // the physics has run (the scene's post-update), so the two never part. (Moved in its update, her body only,
        // she slid off it in play: on a frame with no physics step her body's move was lost; both, she rode at twice
        // its speed; 2026-11-25.)
        this.carry = 0;
        this.onPost = () => {
            const p = s.player;
            if (this.carry && p?.body) {
                p.x += this.carry;
                p.body.x += this.carry;
            }
            this.carry = 0;
        };
        s.events.on('postupdate', this.onPost);
        // (Her speed as the controls left it, before the physics stops her against it: whether she ran into it.)
        this.onPre = () => { this.vx = s.player?.body?.velocity.x ?? 0; };
        s.events.on('preupdate', this.onPre);
        s.events.once('shutdown', () => {
            s.events.off('postupdate', this.onPost);
            s.events.off('preupdate', this.onPre);
        });
        // (Its corridor: from wall to wall across the deck round its run.)
        if (def.seek) this.corridor = s.spanOn(def.x, def.x0 - 100 * M, def.x1 + 100 * M, def.y, 0);
    }

    addCollider(p) {
        this.scene.physics.add.collider(p, this.zone, null, () => this.scene.route === 'inside');
    }

    // A tangerine come to rest on its top rides along with it, hers to take back (walking over it
    // on the robot); docs/plan-three-uses.md §2. Never taken: it stays a loose tangerine.
    offered(t) {
        const d = this.def, top = d.y - this.h;
        if (t.route !== 'inside' || Math.abs(t.img.y + 3 - top) > (t.rider === this ? 1 : 8)) return false;
        if (t.rider !== this) {
            if (Math.abs(t.img.x - this.x) > this.w / 2 + 4 || t.img.body.velocity.y < 0) return false;
            // (Come down on its top, it stays there: a bounce would have it off so small a top.)
            t.rider = this;
            t.rideDx = Phaser.Math.Clamp(t.img.x - this.x, -this.w / 2 + 6, this.w / 2 - 6);
            t.img.y = top - 3;
            this.scene.loose.rest(t);
        }
        t.img.x = this.x + t.rideDx;
        const e = this.scene.save.loose.find(o => o.id === t.id);
        if (e) e.x = Math.round(t.img.x);
        return false;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (d.seek) {
            // (In its corridor, on its deck: it runs, and on her coming in it turns toward her.)
            const c = this.corridor, inside = s.route === 'inside' && Math.abs(p.y - d.y) < 100 && p.x > c.lo && p.x < c.hi;
            if (inside && !this.seen) {
                this.dir = p.x < this.x ? -1 : 1;
                this.pausedUntil = 0;
            }
            this.seen = inside;
            if (!inside) return;
        } else if (Math.abs(p.x - this.x) > 900 || Math.abs(p.y - d.y) > 300) return;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        const riding = onFloor && s.route === 'inside' && Math.abs(p.y - (d.y - this.h)) < 4 && Math.abs(p.x - this.x) < this.w / 2 + PLAYER.bodyWidth / 2;
        // Run into on its floor: the bounce, as off a passenger.
        const dx = p.x - this.x;
        if (s.mode === 'play' && s.route === 'inside' && onFloor && Math.abs(p.y - d.y) < 4 && time > (this.bouncedAt ?? 0)
            && Math.abs(dx) <= this.w / 2 + PLAYER.bodyWidth / 2 + 2 && this.vx * dx < 0 && Math.abs(this.vx) > 20) {
            this.bouncedAt = time + 1500;
            const moving = time >= this.pausedUntil && !this.wasBlocked;
            if (s.scareContact(this.x, 'robot', { vx: moving ? this.dir * d.v * M : 0, dir: this.dir })) return;
        }
        // In its way: on the floor ahead of it, within two metres.
        const ahead = (p.x - this.x) * this.dir;
        const blocked = !riding && s.route === 'inside' && Math.abs(p.y - d.y) < 30 && ahead > 0 && ahead < 2 * M + this.w / 2;
        this.beep.setVisible(blocked && Math.floor(time / 300) % 2 === 0).setPosition(this.x, d.y - this.h - 6);
        // (Its beep: as she gets in its way, and again every so often while she stays there.)
        if (blocked && (!this.wasBlocked || time > this.beepAt)) {
            this.beepAt = time + 1200;
            sfx.at(this.x, d.y).robotBeep();
        }
        this.wasBlocked = blocked;
        if (blocked || time < this.pausedUntil) return;
        let to = this.x + this.dir * d.v * M * dt;
        if (to >= this.x1) { to = this.x1; this.dir = -1; this.pausedUntil = time + 900; }
        else if (to <= this.x0) { to = this.x0; this.dir = 1; this.pausedUntil = time + 900; }
        const step = to - this.x;
        this.x = to;
        this.sprite.x = this.zone.x = to;
        this.sprite.setFlipX(this.dir < 0);
        this.zone.body.updateFromGameObject();
        if (riding && s.mode === 'play') this.carry += step;
    }
}

// A gull (population §5): perched somewhere, it flaps up out of her way when she comes near and
// settles again when she has gone (`shy`). The ones that swoop come with the open decks.
export class Gull {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;
        this.rise = 0;              // how far up it has flown, 0 to 1
        this.sprite = s.add.image(def.x, def.y, 'things', 'gull-perched').setOrigin(0.5, 1)
            .setDepth(def.route === 'inside' ? D.props + 0.06 : D.player + 0.34).setFlipX(!!def.flip);
        world.add([this.sprite]);
        this.items = [this.sprite];
        this.awaySince = 0;
    }

    // Her cry: up and away for a while.
    heard() {
        const d = this.def;
        if (this.world.hears(d.x, d.y + 40, d.route ?? 'inside')) this.scaredUntil = this.scene.time.now + 4000;
    }

    // A tangerine on the deck below its rail: down to it, and off with it; the rail clear 8 s
    // (docs/plan-three-uses.md §2).
    offered(t) {
        const s = this.scene, d = this.def;
        if (this.taking || s.time.now < (this.goneUntil ?? 0) || t.route !== (d.route ?? 'inside')) return false;
        if (Math.abs(t.img.x - d.x) > 3 * M || t.img.y < d.y - 10 || t.img.y > d.y + 80) return false;
        this.taking = true;
        this.world.gullTakes(this.sprite, t, () => {
            this.taking = false;
            this.goneUntil = s.time.now + 8000;
            this.rise = 1;
        });
        return true;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (this.taking) return;
        const on = (d.route === 'inside' || d.route === s.route) && time >= (this.goneUntil ?? 0);
        this.sprite.setVisible(on);
        if (!on) return;
        const near = Math.abs(p.x - d.x) < 3 * M && Math.abs(p.y - d.y) < 90 || time < (this.scaredUntil ?? 0);
        if (near) this.awaySince = time;
        const up = near || time - this.awaySince < 1400;
        if (up && this.rise === 0) sfx.at(d.x, d.y).flap();
        this.rise = Phaser.Math.Clamp(this.rise + (up ? 2.2 : -1.3) * dt, 0, 1);
        if (this.rise === 0) {
            this.sprite.setFrame('gull-perched').setPosition(d.x, d.y);
            return;
        }
        // In the air: flapping, bobbing, a little off to the side it faces.
        const flap = Math.floor(time / 130) % 2;
        const frames = s.textures.get('things');
        this.sprite.setFrame(flap && frames.has('gull-down') ? 'gull-down' : 'gull-up');
        const ease = this.rise * this.rise * (3 - 2 * this.rise);
        this.sprite.setPosition(d.x + (d.flip ? -1 : 1) * 10 * ease, d.y - 46 * ease + Math.sin(time / 240) * 2 * ease + (flap ? 2 : 0));
    }
}

// The gull with Bumbot's owl toy (§4 2.1, thing 4; the user, 2026-11-20; population: `OWL_GULL`): on a
// wall light on the promenade, the owl in its beak. Unlike the shy gulls it keeps its place when
// she comes (it flaps up only from her jump at it, or her cry, the owl kept, and settles again). A throw that
// reaches it (a lob from the deck, any throw in a jump) is caught: the owl drops to the deck under its beak (the thing to find `keep_owl`, hers by E,
// its close-up as any other) and the gull is off with the fruit, for good (`flag`). Its pictures
// with the owl are its own frames with the owl drawn in (`gull-owl-*`), so it is the same bird after.
const OWL_FRAMES = { 'gull-perched': 'gull-owl-perched', 'gull-up': 'gull-owl-up', 'gull-down': 'gull-owl-down' };
const OWL_DROP = 10;           // px aft of its middle: where the owl hangs, and lands
const OWL_AT = { 'gull-owl-perched': [20, 7], 'gull-owl-up': [29, 22], 'gull-owl-down': [28, 11] };   // the owl's middle in each frame (printed by `gull-owl/owl.py`)
const OWL_HELD = 10 / 14;      // the owl in the beak (10 px tall) to the owl lying on the deck (14)
export class OwlGull {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y (its feet), floor, route, item, flag }
        this.rise = 0;
        this.sprite = s.add.image(def.x, def.y, 'things', 'gull-owl-perched').setDepth(world.depthFor(def.route) - 0.015);
        world.add([this.sprite]);
        this.items = [this.sprite];
        this.gone = world.progress.has(def.flag);
        this.pose('gull-perched');
        this.sprite.setVisible(!this.gone);
        // (The owl lies where it lands, under its beak: there from the start, hidden while the gull has it.)
        this.thing = world.things.find(t => t.id === def.item);
        if (this.thing) {
            this.thing.x = def.x + OWL_DROP;
            this.thing.pick.setX(def.x + OWL_DROP).setVisible(this.gone);
        }
    }

    // A frame of the gull, with the owl while it has it, set so that the bird stands where its own
    // frame would (its origin its foot's middle; the owl's frames are wider and taller, to the right and down).
    pose(plain) {
        const s = this.scene, sp = this.sprite, f = s.textures.getFrame('things', plain);
        sp.setFrame(this.gone ? plain : OWL_FRAMES[plain]);
        sp.setOrigin(f.width * 0.5 / sp.frame.width, f.height / sp.frame.height);
    }

    // Her cry: up and away a while, the owl kept.
    heard() {
        const d = this.def;
        if (!this.gone && this.world.hears(d.x, d.floor - 40, d.route)) this.scaredUntil = this.scene.time.now + 4000;
    }

    // A lob that reaches it in the air: caught, the owl let go.
    offered(t) {
        const d = this.def, sp = this.sprite;
        if (this.gone || !t.thrown || t.route !== d.route || t.img.y > d.floor - 30) return false;
        // (Its body: the plain bird's box, the owl's frame being wider.)
        const cx = sp.x, cy = sp.y - 10;
        if (Math.abs(t.img.x - cx) > 14 || Math.abs(t.img.y - cy) > 14) return false;
        this.catchFruit(t);
        return true;
    }

    catchFruit(t) {
        const s = this.scene, w = this.world, d = this.def, sp = this.sprite;
        const fruit = s.loose.claim(t).setDepth(sp.depth + 0.001);
        // (Where the owl hangs this moment: under the beak, in the frame shown.)
        const at = OWL_AT[sp.frame.name] ?? OWL_AT['gull-owl-perched'];
        const bellX = sp.x - sp.originX * sp.width + at[0], bellY = sp.y - sp.originY * sp.height + at[1];
        this.gone = true;
        w.progress.setFlag(d.flag);
        sfx.at(d.x, d.y).gull();
        this.pose(this.rise > 0 ? 'gull-up' : 'gull-perched');
        // The owl falls to the deck, growing from its size in the beak to its own (a little bigger than life).
        const pick = this.thing?.pick;
        if (pick) {
            pick.setVisible(true).setPosition(bellX, bellY + 5).setScale(OWL_HELD);
            this.fall = { pick, t0: s.time.now, x0: bellX, y0: bellY + 5, x1: d.x + OWL_DROP, y1: this.thing.level, landed: false };
        }
        // The gull: the fruit in its beak, up and off with it.
        this.away = { t0: s.time.now, x0: sp.x, y0: sp.y, fruit };
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, sp = this.sprite;
        if (this.fall) this.updateFall(time);
        if (this.away) return this.updateAway(time);
        if (this.gone) return;
        const on = d.route === s.route;
        sp.setVisible(on);
        if (!on) return;
        // (Only her jumping straight into it, or her cry, sends it up: it keeps its light as she walks by, and
        // as she jumps to throw at it, the user, 2026-11-20.)
        const jumpAt = s.route === d.route && Math.abs(p.x - d.x) < 12 && p.y - PLAYER.height < d.y && p.y > d.y - 22;
        if (jumpAt) this.awaySince = time;
        const up = jumpAt || time < (this.scaredUntil ?? 0) || time - (this.awaySince ?? -1e9) < 1400;
        if (up && this.rise === 0) sfx.at(d.x, d.y).flap();
        this.rise = Phaser.Math.Clamp(this.rise + (up ? 2.2 : -1.3) * dt, 0, 1);
        if (this.rise === 0) {
            this.pose('gull-perched');
            sp.setPosition(d.x, d.y);
            return;
        }
        const flap = Math.floor(time / 130) % 2;
        this.pose(flap ? 'gull-down' : 'gull-up');
        const ease = this.rise * this.rise * (3 - 2 * this.rise);
        sp.setPosition(d.x + 10 * ease, d.y - 46 * ease + Math.sin(time / 240) * 2 * ease + (flap ? 2 : 0));
    }

    // The owl's fall: down to the deck in 0.45 s, a small hop where it lands, a soft thump (the user, 2026-12-02: the collar bell's jingle until then).
    updateFall(time) {
        const f = this.fall, k = Math.min(1, (time - f.t0) / 450);
        f.pick.setPosition(f.x0 + (f.x1 - f.x0) * k, f.y0 + (f.y1 - f.y0) * k * k).setScale(OWL_HELD + (1 - OWL_HELD) * k);
        if (k < 1) return;
        if (!f.landed) {
            f.landed = true;
            sfx.at(f.x1, f.y1).plop();
        }
        const h = (time - f.t0 - 450) / 220;
        if (h >= 1) {
            f.pick.setPosition(f.x1, f.y1).setScale(1);
            this.fall = null;
            return;
        }
        f.pick.setY(f.y1 - Math.round(3 * Math.sin(Math.PI * h)));
    }

    // Off with the fruit: flapping, up and aft out of sight, the fruit in its beak (placed after the bird).
    updateAway(time) {
        const a = this.away, sp = this.sprite, e = (time - a.t0) / 1100;
        if (e >= 1) {
            a.fruit.destroy();
            sp.setVisible(false);
            this.away = null;
            return;
        }
        const flap = Math.floor(time / 120) % 2;
        this.pose(flap ? 'gull-down' : 'gull-up');
        const k = e * e;
        sp.setPosition(a.x0 + 100 * k + 6 * e, a.y0 - 30 * e - 120 * k).setAlpha(1 - Math.max(0, e - 0.6) / 0.4);
        const b = this.world.inBeak(sp);
        a.fruit.setOrigin(0.5, 0.15).setPosition(b.x, b.y).setAlpha(sp.alpha);
    }
}

// A stage light on its cable (population: `haz_lights`). Until its flag it is hauled up short and
// lights its spot; after (near-catch 3: the rival hung on it by his net, src/world/stage.js) it hangs low and swings
// like a pendulum: at the bottom of its arc it is at her head's height, "Bonked"; at the ends it is over it.
// Its picture is generated (tools/build_stage.py; a circle drawn here until 2026-11-24), hung by its top from the
// cable's end and turned as the cable hangs. A scene can hold it (`hold`: its lens at a place) and let it go
// (`release`: dragged out to its swing's end from there, then swinging).
const LAMP = { top: 19, lens: 3.5 };        // its picture's top over its middle on the cable, its lens's middle under it
export class SwingLight {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, top, floor, flag, short, long, amp (degrees), period (s) }
        this.cone = s.add.graphics().setDepth(D.decor + 0.3);
        this.g = s.add.graphics().setDepth(D.player + 0.3);
        this.pic = s.textures.exists('stage-lamp') ? s.add.image(def.x, def.top, 'stage-lamp').setOrigin(0.5, 0).setDepth(D.player + 0.3) : null;
        world.add([this.cone, this.g, ...(this.pic ? [this.pic] : [])]);
        this.wasOn = world.progress.has(def.flag);
        this.t0 = null;
        this.lamp = { x: def.x, y: def.top + def.short };
    }

    // Held by a scene: its lens's middle at a place in the world (what holds it is the scene's to draw).
    hold(lens) {
        const d = this.def, dx = lens.x - d.x, dy = lens.y - d.top;
        this.held = { len: Math.hypot(dx, dy) - LAMP.lens, angle: Phaser.Math.RadToDeg(Math.atan2(dx, dy)) };
    }

    // Let go from where it was held (or from `lens`): dragged out to its swing's end in `ms`, then swinging for good.
    release(lens, ms) {
        if (lens) this.hold(lens);
        this.kick = { from: this.held?.angle ?? 0, ms };
        this.held = null;
        this.freed = true;
        this.t0 = this.scene.time.now;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        // (Only while she is inside on its deck: drawn over her layer, its cable and lamp hung over the closed
        // side of deck 6 seen from the Stardust balcony above, 2026-11-20.)
        const near = Math.abs(p.x - d.x) < 800 && s.route === 'inside' && Math.abs(p.y - d.floor) < 72;
        this.g.setVisible(near);
        this.cone.setVisible(near);
        this.pic?.setVisible(near);
        if (!near) return;
        const on = this.freed || this.world.progress.has(d.flag);
        // (Already swinging when the game was loaded; or it starts now, dropping out to one side.)
        if (on && this.t0 === null) this.t0 = this.wasOn ? time - 60000 : time;
        const DROP = this.kick ? this.kick.ms : 900;
        let len = d.short, angle = 0;
        if (this.held) {
            ({ len, angle } = this.held);
        } else if (on) {
            const e = time - this.t0;
            // (Its cable creaks as it drops out, and once each swing.)
            const turn = e < DROP ? -1 : Math.floor((e - DROP) / (d.period * 1000));
            if (turn !== this.turn) {
                this.turn = turn;
                sfx.at(d.x, d.floor).creak();
            }
            if (e < DROP && this.kick) {
                len = d.long;
                angle = this.kick.from + (d.amp - this.kick.from) * Phaser.Math.Easing.Quadratic.Out(e / DROP);
            } else if (e < DROP) {
                const k = Phaser.Math.Easing.Sine.InOut(e / DROP);
                len = d.short + (d.long - d.short) * k;
                angle = d.amp * k;
            } else {
                len = d.long;
                angle = d.amp * Math.cos((2 * Math.PI * (e - DROP)) / (d.period * 1000));
            }
        }
        const a = Phaser.Math.DegToRad(angle);
        const ux = Math.sin(a), uy = Math.cos(a);
        const x = d.x + len * ux, y = d.top + len * uy;
        this.lamp = { x, y, swinging: on };
        const g = this.g.clear();
        g.fillStyle(0x2e222f, 1).fillRect(d.x - 3, d.top - 1, 6, 3);
        if (this.pic) {
            // (The cable to its picture's top; the picture hangs on from there, turned as the cable hangs.)
            const tx = d.x + (len - LAMP.top) * ux, ty = d.top + (len - LAMP.top) * uy;
            g.lineStyle(1, 0x2e222f, 1).lineBetween(d.x, d.top, tx, ty);
            this.pic.setPosition(tx, ty).setRotation(-a);
        } else {
            g.lineStyle(1, 0x2e222f, 1).lineBetween(d.x, d.top, x, y - 5);
            g.fillStyle(0x2e222f, 1).fillCircle(x, y, 7);
            g.fillStyle(0x625565, 1).fillCircle(x - ux * 2, y - uy * 2, 4);
            g.fillStyle(0xfbff86, 1).fillCircle(x + ux * 4, y + uy * 4, 3.5);
        }
        // Its light on the stage.
        const fx = x + (d.floor - y) * Math.tan(a) * 0.6;
        this.cone.clear().fillStyle(0xfbff86, 0.1).fillTriangle(x, y, fx - 20, d.floor, fx + 20, d.floor);
        this.cone.fillStyle(0xfbff86, 0.12).fillEllipse(fx, d.floor - 1, 40, 5);
        if (!on || this.held || time - this.t0 < DROP || s.mode !== 'play' || s.route !== 'inside') return;
        if (Math.abs(p.x - x) < 7 + PLAYER.bodyWidth / 2 && p.y - PLAYER.bodyHeight < y + 6 && p.y > y - 6) {
            if (this.world.carry) this.world.carryBox.spill(x, false, 'light');
            else if (s.lungeSafe()) this.world.lunged('light', x);
            else {
                sfx.bonk();
                s.scareContact(x, 'light');
            }
        }
    }
}

// The theatre's popcorn (part 11's item 12, the user, 2026-11-27): the man with the tub (`def.who`, a person) tips it;
// the popcorn pours out in his own clip and lies on the aisle's floor ahead of him, frame by frame from his clip's frame
// (`assets/ship/popcorn.png`, tools/build_popcorn.py), then for `POPCORN.lie`; running on it, the chips' slip.
// Standing on it or hopped, nothing. { x: his middle, y: the floor, who }.
export class Popcorn {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.popcorn = true;
        // (`look`: another guest's own popcorn, deck 6's second, `popcorn2`: tools/build_popcorn.py.)
        const look = def.look ?? 'popcorn';
        this.meta = s.cache.json.get(`${look}-meta`);
        const [a, b] = this.meta.span;
        this.def = { ...def, x: def.x + (a + b) / 2, half: (b - a) / 2, man: def.x };
        this.state = 'idle';
        this.at = null;
        this.lying = s.add.sprite(def.x + this.meta.dx, def.y - this.meta.dy, look, 0).setOrigin(0, 1)
            .setDepth(D.props + 0.1).setVisible(false);
        world.add([this.lying]);
    }

    get man() { return this.world.people.byId[this.def.who]; }

    // His clip's frame at `t` ms from its start (the tell's frames slowed by `POPCORN.slow`), or -1 once it is over: one
    // clock, his sheet's frames set from it.
    frameAt(t) {
        for (let k = 0, end = 0; k < this.meta.clip; k++) {
            end += 100 + (k < POPCORN.tell ? this.def.slow ?? POPCORN.slow : 0);
            if (t < end) return k;
        }
        return -1;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, m = this.man;
        if (!m) return;
        if (this.state === 'idle') {
            if (Math.abs(her.x - d.x) > 800 || Math.abs(her.y - d.y) > 200) return;
            this.at ??= time + Phaser.Math.Between(...POPCORN.first);
            if (time < this.at || m.state !== 'idle' || m.busy) return;
            this.state = 'tell';
            this.t0 = time;
            m.state = 'acting';
            m.sprite.anims.stop();
            sfx.at(d.man, d.y).popcornRustle();
            return;
        }
        if (this.state === 'tell' || this.state === 'pour') {
            const at = this.frameAt(time - this.t0), playing = at >= 0, k = playing ? at : this.meta.clip - 1;
            if (playing) m.sprite.setFrame(m.meta.anims.tip[k]);
            // (The lying popcorn of the last of its frames the clip has reached.)
            const n = this.meta.frames.findLastIndex(f => f <= k);
            if (n >= 0) this.lying.setFrame(n).setVisible(true).setAlpha(1);
            if (this.state === 'tell' && k >= (this.def.live ?? POPCORN.live)) {
                this.state = 'pour';
                sfx.at(d.x, d.y).popcornSpill();
            }
            if (!playing) {
                this.world.people.idle(m);
                this.state = 'spilled';
                this.at = time + POPCORN.lie;
            }
        } else if (this.state === 'spilled') {
            const left = this.at - time;
            this.lying.setAlpha(left < 700 && Math.floor(time / 90) % 2 ? 0.35 : 1);
            if (left <= 0) {
                this.state = 'idle';
                this.at = time + Phaser.Math.Between(...POPCORN.again);
                this.lying.setVisible(false);
                return;
            }
        }
        // (Live from the clip's `live` frame on: in `pour` and `spilled`.)
        if (this.state === 'tell') return;
        const onFloor = her.body.blocked.down || her.body.touching.down;
        if (s.mode === 'play' && s.route === 'inside' && onFloor && Math.abs(her.y - d.y) < 3 && Math.abs(her.x - d.x) < d.half
            && Math.abs(her.body.velocity.x) > 20) {
            if (this.world.carry) this.world.carryBox.spill(d.x, false, 'popcorn');
            else if (s.lungeSafe()) this.world.lunged('popcorn', d.x);
            else {
                sfx.slip();
                s.scareContact(her.x - Math.sign(her.body.velocity.x) * 10, 'popcorn');
            }
        }
    }
}
// The cleaner's wet floor (population: `haz_mop`; part 11's third round, 18; the user, 2026-11-29: the tell her own
// mopping): by turns the cleaner turns round and mops the strip behind her, it shines wet, and it dries (`MOP`). Run
// onto wet, "Slipped!", as on the casino's chips: standing on it or hopping it is nothing. The puddle is drawn as the
// pool deck's (`WetPatch.drawPuddle`: on the floor's face, a darker rim, glints). `look`: its colours (`MELT`; water by
// default); `thing`: a picture of the things atlas lying in it (deck 7's dropped popsicle, row 92, 2026-12-05: the
// seller's own popsicle laid on its side, in lime, "so it won't look like blood", its melt the paler lime, the user's AF);
// `glints`: its own glints ([px in, width, px down]) for a puddle too small for the swan's. `drip`: a drop falls into its
// middle from that many px over the floor, by turns (the cleaner's mop on the midship stairs, leaking through the open
// steps; the user, 2026-12-18: "The leak should be beneath her mop"); a sixtieth's frame of it is a 1 x 2 px drop.
const DRIP = { fallMs: 600, everyMs: 900 };
const MELT = { water: [0x4d9be6, 0x8fd3ff, 0x4d65b4], lime: [0x91db69, 0xcddf6c, 0x1ebc73] };
export class Mop {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, x0, x1, y, who: the cleaner, until, look, thing, glints }
        const g = this.g = s.add.graphics().setDepth(D.props + 0.04).setAlpha(0);
        const mid = (def.x0 + def.x1) / 2, half = (def.x1 - def.x0) / 2, y = def.y;
        const [body, lit, rim] = MELT[def.look ?? 'water'];
        for (let x = def.x0 + 2; x < def.x1 - 2; x++) {
            const u = (x - mid) / half, h = Math.round(2.6 * Math.sqrt(1 - u * u) + 0.3 * Math.sin(x * 0.7));
            g.fillStyle(body, 1).fillRect(x, y + 2 - h, 1, 2 * h);
            g.fillStyle(lit, 1).fillRect(x, y + 3 - h, 1, Math.max(1, 2 * h - 2));
            g.fillStyle(rim, 1).fillRect(x, y + 1 + h, 1, 1);
        }
        // (Its glints, those that fall inside it: the swan's puddle is 29 px.)
        g.fillStyle(0xffffff, 1);
        for (const [dx, w, dy] of def.glints ?? [[14, 6, 1], [40, 9, 2], [58, 4, 1]]) if (dx + w <= def.x1 - def.x0 - 4) g.fillRect(def.x0 + dx, y + dy, w, 1);
        // (What lies in it: on the floor's face, 3 px forward of its middle, its foot 2 px down the face.)
        this.pic = def.thing ? s.add.image(mid - 3, y + 2, 'things', def.thing).setOrigin(0.5, 1).setDepth(D.props + 0.05).setAlpha(0) : null;
        world.add([g, ...(this.pic ? [this.pic] : [])]);
        this.drip = def.drip ? s.add.graphics().setDepth(D.props + 0.05) : null;
        if (this.drip) world.add([this.drip]);
        this.t0 = null;
        this.state = 'dry';
    }

    get cleaner() { return this.world.people.byId[this.def.who]; }

    // Where its round is at `time`: dry, then her mop over it (the tell), then wet.
    phase(time) {
        // (`still`: a puddle nobody mops, wet for good: the Seven Seas' ice swan drips; part 11's third round, 37.)
        if (this.def.still) return ['wet', Infinity];
        const dry = MOP.dryS * 1000, tell = MOP.tellS * 1000, all = dry + tell + MOP.wetS * 1000;
        const e = (((time - (this.t0 ?? time)) % all) + all) % all;
        return e < dry ? ['dry', e / dry] : e < dry + tell ? ['tell', (e - dry) / tell] : ['wet', all - e];
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, c = this.cleaner;
        if (d.until && this.world.cond(d.until)) {
            this.g.setVisible(false);
            this.pic?.setVisible(false);
            this.drip?.setVisible(false);
            return;
        }
        if (!nearby(s, d)) return;
        this.t0 ??= time;
        if (this.drip) {
            // (Falling as a thing falls, from the step's underside to the puddle's top.)
            const k = (((time - this.t0) % DRIP.everyMs) + DRIP.everyMs) % DRIP.everyMs / DRIP.fallMs, top = d.y - d.drip;
            this.drip.clear();
            if (k < 1) this.drip.fillStyle(MELT.water[1], 1).fillRect(Math.round(d.x) - 1, Math.round(top + (d.y - 1 - top) * k * k), 1, 2);
        }
        const [state, k] = this.phase(time);
        // (Her turn to the strip and back: she mops it, then goes on with the floor by her stand.)
        if (c?.on && state !== this.state) {
            c.dir = state === 'tell' ? -(c.face ?? 1) : (c.face ?? 1);
            this.world.people.place(c);
        }
        this.state = state;
        this.g.setAlpha(state === 'dry' ? 0 : state === 'tell' ? k : k < MOP.fadeMs ? (Math.floor(time / 90) % 2 ? 0.35 : 0.8) : 1);
        this.pic?.setAlpha(this.g.alpha);
        if (state !== 'wet') return;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        if (s.mode === 'play' && s.route === 'inside' && onFloor && Math.abs(p.y - d.y) < 3 && p.x > d.x0 && p.x < d.x1
            && Math.abs(p.body.velocity.x) > 20) {
            if (this.world.carry) this.world.carryBox.spill(d.x, false, 'mop');
            else if (s.lungeSafe()) this.world.lunged('mop', d.x);
            else {
                sfx.slip();
                s.scareContact(p.x - Math.sign(p.body.velocity.x) * 10, 'mop');
            }
        }
    }
}

// --- Region 4: deck 9's "housekeeping hour" (docs/population.md) -----------------------------------

// On this hazard's deck, in the corridor, at play.
const here = (s, d) => s.route === 'inside' && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;
// Of the cabin doors' places in a def's `doors`, the ones where a cabin door is drawn (the corridor
// leaves one out beside a lift's, a crew door, a stair hall: no hand reaches out of a wall there).
// Where the breakfast stewardess's hands hold her tray in each frame of her `carry` walk: px ahead
// of her middle, px over her feet (found frame by frame, as the eaters' fists).
const TRAY_HANDS = [[16, 33]];
// The breakfast stewardess behind her trolley: her middle this far from its middle, her hands on its
// handle in her `push` clip (drawn with the trolley there, 2026-11-17).
const HANDLE = 26;
// What of the trolley is solid, as its picture is (27 x 28): the table under its cloth, 21 wide and
// 18 high, and the cloche's dome on it, 10 wide and 7 more, 1 px toward its front. One box the
// cloche's height over the whole trolley was a wall of air over the table's ends (the user,
// 2026-11-17: "an invisible wall").
const TROLLEY = { w: 21, h: 18, dome: [10, 7, 1] };
const realDoors = (s, d) => (d.real ??= d.doors.filter(x => (s.cabinDoorsDrawn ?? []).some(c => c.y === d.y && Math.abs(c.x - x) < 6)));
// Her run's frame now (0 to 7), or -1 when she is not running (on her run's clip, moving): a gag
// drawn from each quarter of her stride starts on an odd one.
const running = (p) => p.anims.currentAnim?.key === 'her-run' && p.anims.isPlaying && Math.abs(p.body?.velocity.x ?? 0) > 20;
export const runFrame = (p) => (running(p) ? p.anims.currentFrame.index - 1 : -1);
const nearby = (s, d) => Math.abs(s.player.x - d.x) < 800 && Math.abs(s.player.y - d.y) < 300;

// The robot vacuum by the door of the cabin being cleaned (population: `haz_vacuum_9`). Its red
// eye blinks while she is coming; as she comes into reach it rattles, then darts out along the
// corridor at her (a fright; a jump as it rattles clears it; the dash sends it spinning) and backs
// in again, harmless. Then it stays in until she has gone away and come again. It is deck 4's
// vacuum, the picture she rides in her gag (5a, 5b): caught by it, she rides it off down the
// corridor the way it darted (`ride`, the ship scene's `rideGag`), and it is back in its doorway
// when she is back at her checkpoint. Its eye is the light on its front.
export class Darter {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, reach, dart }
        // (2 px down into the carpet's top line, as deck 4's.)
        this.sprite = s.add.image(def.x, def.y + 2, 'things', 'robot-vacuum').setOrigin(0.5, 1).setDepth(D.props + 0.02);
        this.eye = s.add.image(def.x, def.y, 'dot').setScale(0.5, 1).setTint(0xe83b3b).setDepth(D.props + 0.03);
        world.add([this.sprite, this.eye]);
        this.state = 'in';
        this.armed = true;
        this.at = 0;
        this.rest();
    }

    // By the door's frame, forward of it; its eye on its front's light (1 x 2 px, at its picture's column 20 of 22, rows 6
    // and 7 of 11).
    rest() {
        const v = this.sprite.setPosition(this.def.x, this.def.y + 2).clearTint().setAngle(0).setAlpha(1).setVisible(true);
        this.eye.setPosition(v.x + (v.flipX ? -9.5 : 9.5), v.y - 4);
    }

    // A tangerine under it, thrown or lying: swallowed, and it chokes (docs/plan-three-uses.md §2).
    offered(t) {
        const s = this.scene, v = this.sprite;
        if (this.state === 'dead' || this.state === 'spun' || this.state === 'ridden' || !s.loose.near(t, v.x, this.def.y, 12, 12)) return false;
        s.loose.remove(t);
        s.tweens.killTweensOf(v);
        this.state = 'dead';
        this.eye.setVisible(false);
        v.clearTint();
        this.world.choke(v);
        this.at = s.time.now + 700;
        return true;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, v = this.sprite;
        // Choked: dead where it stands, smoking, until she has left the deck.
        if (this.state === 'dead') {
            if (s.route !== 'inside' || Math.abs(p.y - d.y) > s.deckPitch / 2) this.home(time);
            else if (time > this.at) {
                this.at = time + 900;
                this.world.drops(v.x, v.y - 10, 0x8a8a8a, -1);
            }
            return;
        }
        if (!nearby(s, d)) return;
        const dx = p.x - d.x, on = here(s, d) && Math.abs(p.y - d.y) < 40;
        const within = on && Math.abs(dx) < d.reach;
        this.eye.setVisible(this.state === 'in' && this.armed && on && Math.abs(dx) < d.reach * 2.3 && Math.floor(time / 130) % 2 === 0);
        if (this.state === 'in') {
            // (In a cabin, and coming out of the one beside it, she is none of its business until she has been out of its
            // reach: the user, 2026-12-13, "When we exit the room it should not affect us".)
            if (s.route !== 'inside') this.armed = false;
            else if (!within && time > this.at) this.armed = true;
            if (within && this.armed) {
                this.armed = false;
                this.state = 'wait';
                this.at = time + 300;
                this.dir = dx < 0 ? -1 : 1;
                sfx.at(d.x, d.y).vacRev();
            }
        } else if (this.state === 'wait') {
            v.x = d.x + (Math.floor(time / 40) % 2 ? 1 : -1);
            if (time > this.at) {
                this.state = 'out';
                v.clearTint().setFlipX(this.dir < 0);
                sfx.at(d.x, d.y).vacDart();
                // Out fast, a breath, and back in slowly: only on its way out is it a fright.
                s.tweens.add({
                    targets: v, x: s.stopShort(d.x, d.x + this.dir * d.dart, d.y, 9), duration: 400, ease: 'Quad.easeOut', hold: 160,
                    onComplete: () => {
                        if (this.state !== 'out') return;
                        this.state = 'back';
                        v.setFlipX(this.dir > 0);
                        s.tweens.add({ targets: v, x: d.x, duration: 700, ease: 'Sine.easeInOut', onComplete: () => { if (this.state === 'back') this.home(s.time.now + 1200); } });
                    },
                });
            }
        } else if (this.state === 'out') {
            const hit = here(s, d) && Math.abs(v.x - d.x) > 14 && Math.abs(p.x - v.x) < PLAYER.bodyWidth / 2 + 6
                && p.y > v.y - 6 && p.y - PLAYER.bodyHeight < v.y;
            if (!hit) return;
            if (s.isLunging()) {
                // Sent spinning; it creeps home after a while.
                s.tweens.killTweensOf(v);
                this.state = 'spun';
                s.smash(v.x, v.y - 3);
                s.tweens.add({ targets: v, angle: 720, alpha: 0.6, duration: 900, ease: 'Quad.easeOut', onComplete: () => this.home(s.time.now + 4000) });
            } else if (this.world.carry) {
                this.world.carryBox.spill(v.x, false, 'vacuum', { vx: this.dir * 300 });
            } else {
                // (She rides it off, 5a or 5b: it is hidden meanwhile, and back in its doorway after.
                // With a tangerine on her it is only a stumble, and it goes on its way.)
                const ride = { x: v.x, y: v.y, dir: this.dir, v: 200,
                               hide: () => { s.tweens.killTweensOf(v); this.state = 'ridden'; v.setVisible(false); },
                               show: () => this.home(s.time.now + 1200) };
                s.scareContact(v.x, 'vacuum', { vx: this.dir * 300, ride });
            }
        }
    }

    home(until) {
        this.state = 'in';
        this.at = until;
        this.rest();
    }
}

// A tall stack of fresh towels by the open cabin's door (population: `haz_towels_9`): it sways. As
// she comes at it, it wobbles hard and falls the way she is going, onto her as she passes it
// ("Buried"); she gets past by stopping short of it and waiting while it falls, then crossing the
// heap (the user, 2026-11-17: "What if it falls on top of her the moment she passes it? And the
// getting past will be having to stop at the stack and wait while it falls"). A jump landed beside
// it, or the dash, brings it down on that side. Down, it stays a heap until her next respawn (a reload too: nothing of it is
// saved), when it stands again on its stool (`respawned`; the user, 2026-12-06: "19. Respawn", "a respawn has to also
// include a reload case in itself, logically"; deck 4's the same: "Both stacks should behave the same").
// Its pictures are its own clips (the user, 2026-11-18: "The animations have to be generated";
// `towels` sheet, tools/build_towels.py): the stack and its stool apart while it stands (it sways on
// the stool's top), its fall and scatter alone, and with her under it the fall on her, then her
// head coming up in a towel turban with a towel swan on it (18), all played to her checkpoint as
// her gag (`ride.play`, the ship scene's `thingGag`). Running past it, the moment she is `passed` px
// past its middle it falls on her: one of four clips, each starting from one of her own run frames
// there, she running on into the fall (the user, 2026-11-18: "It has to be seamless"; a clip from her
// standing made her seem to stop for it), the one whose first frame is the pose she shows next.
// Caught under it any other way while it falls alone (standing there, landed from a jump), the
// clip of her standing under it (her 36 px past it) takes over at the frame it has reached
// (`under`, px past its middle; `lastFrame`). Each picture has it falling east, flipped for west.
// `TOWELS`: how near she comes before it wobbles (px, middle to middle) and for how long at most:
// longer than her run (140 px/s) takes from there to past it; stopped short, she waits the wobble
// out and it falls in front of her. Its sway eases as she comes level with it (`settle`, px), so that
// it is near upright when a clip, which starts upright, takes over. The frame it lands on (`lands`).
// `heapDepth`: the falling and fallen heap over the doors it lies across (a cabin door ajar is drawn at the props' depth
// and cut the heap off at its frame: the user, 2026-11-26, "obscured by the door"); under the vacuum resting in its
// doorway (8.02: the user's "correct order of depth"), the people (8.05), the ship's closed side (`exterior`) and her.
const TOWELS = { reach: 100, wobbleMs: 1100, passed: 6, under: [4, 74], lastFrame: 6, lands: 7, settle: 60, emergeAfterMs: 450, heapDepth: 0.01 };
export class TowelStack {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y }
        const m = s.cache.json.get('towels-meta');
        this.meta = m;
        const c = m.cell;
        this.stool = s.add.sprite(def.x, def.y, 'towels', m.stool).setOrigin(m.middle / c, m.floor / c).setDepth(D.props - 0.03);
        this.stack = s.add.sprite(def.x, def.y - (m.floor - m.top), 'towels', m.stack).setOrigin(m.middle / c, m.top / c).setDepth(D.props - 0.02);
        this.pic = s.add.sprite(def.x, def.y, 'towels', m.anims.fall[0]).setOrigin(m.middle / c, m.floor / c).setDepth(D.props - 0.02).setVisible(false);
        world.add([this.stool, this.stack, this.pic]);
        this.state = 'up';
        this.wasOnFloor = true;
    }

    // Back at her checkpoint after a scare (hers under it too): it stands again on its stool, still.
    respawned() {
        if (this.state === 'up') return;
        this.pic.anims.stop();
        this.pic.setVisible(false);
        this.stack.setVisible(true).setAngle(0);
        this.stool.setVisible(true);
        this.state = 'up';
        this.tried = this.landed = false;
        this.caught = null;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (!nearby(s, d)) return;
        const dx = p.x - d.x, on = here(s, d) && Math.abs(p.y - d.y) < 70;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        // A landing is a real one: she was a hand's breadth up at least (being set down somewhere is
        // none), and it is her body's feet that count (her picture is a frame behind as she lands).
        if (!onFloor) this.peak = Math.max(this.peak ?? 0, d.y - p.body.bottom);
        const landed = onFloor && !this.wasOnFloor && Math.abs(p.body.bottom - d.y) < 4 && (this.peak ?? 0) > 8;
        if (onFloor) this.peak = 0;
        this.wasOnFloor = onFloor;
        if (this.state === 'up') {
            // The tell: it sways, more the nearer she is.
            const close = on && Math.abs(dx) < 130;
            this.stack.setAngle(Math.sin(time / (close ? 150 : 520)) * (close ? 3.2 : 1));
            const vx = p.body.velocity.x, coming = Math.abs(vx) > 20 && Math.sign(vx) === -Math.sign(dx);
            if (on && Math.abs(dx) < 48 && (landed || s.isLunging())) this.fall(dx < 0 ? -1 : 1);
            else if (on && Math.abs(dx) < TOWELS.reach && coming && s.mode === 'play') {
                // (Coming at it: a hard wobble, then it falls the way she is going.)
                this.state = 'wobble';
                this.dir = Math.sign(vx);
                this.at = time + TOWELS.wobbleMs;
                sfx.at(d.x, d.y).cloth();
            }
        } else if (this.state === 'wobble') {
            const k = Math.min(1, Math.max(0.25, Math.abs(dx) / TOWELS.settle));
            this.stack.setAngle((Math.sin(time / 35) * 6 + this.dir * 2) * k);
            const past = dx * this.dir, run = p.anims.currentAnim?.key === 'her-run';
            if (on && onFloor && s.mode === 'play' && past >= TOWELS.passed) {
                // The moment she has passed it, it falls, on her as she runs on.
                this.fall(this.dir);
                if (run) {
                    const f = p.anims.currentFrame.index - 1, n = f % 2 ? (f + 1) % 8 : f;
                    this.catch(`towels-run${n}`, n === f ? 1 : 0, past);
                }
            } else if (time > this.at) this.fall(this.dir);
        }
        if (this.state === 'falling') {
            const k = this.pic.anims.currentFrame?.index ?? 1;     // the clip's frame, 1 = its first after the stack standing
            if (k >= TOWELS.lands && !this.landed) {
                this.landed = true;
                sfx.at(d.x + this.dir * 36, d.y).towelFall();
            }
            // Under it as it comes down: her gag, from the frame it has reached (once a fall).
            const past = dx * this.dir;
            if (!this.tried && k <= TOWELS.lastFrame && on && onFloor && s.mode === 'play'
                && past >= TOWELS.under[0] && past <= TOWELS.under[1]) {
                this.catch('towels-bury', Math.max(0, k - 1), past);
            }
        }
    }

    // Its picture for a clip, falling `dir` (each is drawn falling east: flipped, the stool's middle
    // kept on its spot).
    show(dir, depth) {
        const m = this.meta, c = m.cell;
        this.stack.setVisible(false);
        this.stool.setVisible(false);
        this.pic.setVisible(true).setFlipX(dir < 0).setOrigin((dir < 0 ? c - m.middle : m.middle) / c, m.floor / c).setDepth(depth);
    }

    // (On the game's clock, as everything that must land where she is: the clip on the scene's.)
    fall(dir) {
        const s = this.scene, d = this.def;
        this.state = 'falling';
        this.dir = dir;
        this.tried = this.landed = false;
        this.show(dir, s.DEPTH.props + TOWELS.heapDepth);
        this.pic.play('towels-fall');
        this.pic.once('animationcomplete-towels-fall', () => {
            // The heap: behind her as she crosses it (the user, 2026-11-18).
            if (this.state === 'falling') this.state = 'down';
        });
        sfx.at(d.x, d.y).cloth();
    }

    // Under it: her gag, once a fall (carrying something, she spills it instead).
    catch(key, startFrame, past) {
        const s = this.scene, d = this.def;
        this.tried = true;
        this.caught = { key, startFrame, past: Math.round(past) };
        if (this.world.carry) this.world.carryBox.spill(d.x, false, 'towels');
        else s.scareContact(d.x, 'towels', { ride: this.ride(key, startFrame) });
    }

    // Her gag (18), handed to the ship scene: the fall on her (`key`, from `startFrame`; she hidden),
    // the heap still a moment, her head up in the turban; her checkpoint after. Back from it, the heap
    // stays (the fall on her's last frame, the same in each) until she has gone.
    ride(key, startFrame) {
        const s = this.scene, m = this.meta;
        return {
            play: (done) => {
                this.state = 'burying';
                this.show(this.dir, s.player.depth);
                this.pic.play({ key, startFrame });
                this.pic.once(`animationcomplete-${key}`, () => s.time.delayedCall(TOWELS.emergeAfterMs, () => {
                    if (this.state !== 'burying') return;
                    this.pic.play('towels-emerge');
                    this.pic.once('animationcomplete-towels-emerge', () => done());
                }));
            },
            show: () => {
                this.pic.anims.stop();
                this.pic.setFrame(m.anims.bury[8]).setDepth(s.DEPTH.props + TOWELS.heapDepth);   // behind her, as the fall's
                this.state = 'down';
            },
        };
    }
}

// A ceiling sprinkler being tested (population: `haz_sprinkler`): every `period` seconds it drips
// for a moment (the tell), then rains for `on` seconds on the two metres under it: "Drenched".
export class Sprinkler {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, top, half, period, on, offset }
        this.head = s.add.graphics().setDepth(D.decor + 0.3);
        this.head.fillStyle(0x9babb2, 1).fillRect(def.x - 4, def.top + 8, 8, 2).fillRect(def.x - 1, def.top + 10, 2, 3);
        this.head.fillStyle(0xe83b3b, 1).fillRect(def.x - 1, def.top + 13, 2, 2);
        this.head.fillStyle(0xc7dcd0, 1).fillRect(def.x - 3, def.top + 15, 6, 1);
        this.rain = s.add.graphics().setDepth(D.player + 0.3);
        world.add([this.head, this.rain]);
        this.wet = 0;
    }

    // 16, the ship scene's `thingGag` (`gags` sheet, tools/build_gags.py): drenched, her hair falls
    // flat over her face, where she stands, or stopping short from her run (a clip from each quarter
    // of her stride, her run frame 1, 3, 5 or 7: the hit waits for one, `runFrame`), sliding to a stop
    // (`slideMs`); a sneeze; and she turns round and squelches off (`walkV` px/s for `walkMs`, or to
    // a wall) back the way she came (the user, 2026-11-18), then her checkpoint.
    ride() {
        return soakRide(this.scene, this.def.y);
    }

    // Where it is in its round: 'tell', 'on' or 'off'.
    phase(time) {
        const d = this.def, t = (time / 1000 + d.offset) % d.period;
        return t < 0.8 ? 'tell' : t < 0.8 + d.on ? 'on' : 'off';
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, g = this.rain.clear();
        // (Out on the ship's side the hallways are behind its plating.)
        // (Its rain and its sound only while she is on its deck, as everything else on a deck she is
        // not on stands still: deck 8's, under deck 9's, rained through the floor.)
        if (!nearby(s, d) || s.route !== 'inside' || Math.abs(p.y - d.y) > 72) return;
        const phase = this.phase(time), top = d.top + 16;
        // (Its sound, once in each round: the ticks of the tell, then its rain for what is left of it.)
        const round = (time / 1000 + d.offset) / d.period, key = phase + Math.floor(round);
        if (key !== this.sounded) {
            this.sounded = key;
            if (phase === 'tell') sfx.at(d.x, d.y).tick();
            else if (phase === 'on') sfx.at(d.x, d.y).spray(Math.max(0.2, 0.8 + d.on - (round % 1) * d.period));
        }
        if (phase === 'tell') {
            // Three slow drops.
            const y = top + ((time * 0.3) % (d.y - top));
            g.fillStyle(0x8fd3ff, 1).fillRect(d.x - 1, y, 2, 2);
            g.fillStyle(0x4d9be6, 1).fillRect(d.x - 1, y + 2, 2, 2);
            g.fillStyle(0xffffff, 1).fillRect(d.x - 1, y, 1, 1);
        } else if (phase === 'on') {
            this.wet = 1;
            // (Each streak 1 px: a white head, light blue, a mid blue tail, so that it reads against the
            // pale walls and windows: the user chose it from five, 2026-11-19; it was light blue and white.)
            for (let i = 0; i < 22; i++) {
                const k = (i * 0.618034) % 1, spread = (k * 2 - 1) * d.half;
                const f = ((time * 0.42 + i * 53) % 112) / 112;
                const x = Math.round(d.x + spread * (0.25 + 0.75 * f)), y = Math.round(top + f * (d.y - top));
                g.fillStyle(0x8fd3ff, 1).fillRect(x, y, 1, 3);
                g.fillStyle(0x4d9be6, 1).fillRect(x, y + 3, 1, 3);
                g.fillStyle(0xffffff, 1).fillRect(x, y, 1, 1);
            }
            for (let i = 0; i < 6; i++) {
                const x = d.x - d.half + ((time * 0.11 + i * 41) % (d.half * 2));
                g.fillStyle(0x8fd3ff, 1).fillRect(x, d.y - 2 - (Math.floor(time / 70 + i) % 2), 2, 1);
            }
            if (here(s, d) && Math.abs(p.x - d.x) < d.half - 5 && !s.gliding) {
                if (this.world.carry) this.world.carryBox.spill(d.x, false, 'sprinkler');
                else if (runFrame(p) % 2 !== 0) s.scareContact(d.x, 'sprinkler', { ride: this.ride() });
            }
        } else {
            this.wet = Math.max(0, this.wet - dt / 2.2);
        }
        // The puddle it leaves, drying.
        if (this.wet > 0) g.fillStyle(0x4d9be6, 0.35 * this.wet).fillEllipse(d.x, d.y - 1, d.half * 2 - 6, 4);
    }
}

// The wet gag (16; the kid's jet too, 11a and 11b with none on her, the user, 2026-11-19): `y` the floor
// she stands on; `away`, if given, the way she squelches off (else she turns round, back the way she came).
// Her stride is read at the hit, when the ride is made: the gag stops her (`thingGag`) before it plays, and
// read then she was never running (every soak from a run played the standing one until 2026-11-19).
export function soakRide(s, y, away = 0) {
    const p = s.player, g = GAGS.sprinkler, d = { y };
    const self = {}, hit = runFrame(p);
    return {
        play: (done) => {
            const m = s.cache.json.get('gags-meta'), n = runFrame(p) >= 0 ? runFrame(p) : hit;
            let dir = p.flipX ? -1 : 1;
            const run = n % 2 === 1, clip = run ? `gags-sprinkler-run${n}` : 'gags-sprinkler-stand';
            // (Each clip ends on her soaked picture at the cell's middle; from her run, frame 0
            // has her middle `run` px short of it.)
            const pic = s.add.sprite(p.x + (run ? dir * (m.sprinkler.x - m.sprinkler.run) : 0), d.y, 'gags')
                .setOrigin(0.5, m.floor / m.cell).setFlipX(dir < 0).setDepth(p.depth);
            s.world.add([pic]);
            self.pic = pic;
            pic.play(clip);
            let t = 0, stage = 'stop', end = 0, stepAt = 0;
            pic.once(`animationcomplete-${clip}`, () => s.time.delayedCall(g.holdWetMs, () => {
                stage = 'sneeze';
                pic.play('gags-sprinkler-sneeze');
                s.time.delayedCall(g.sneezeAtMs, () => sfx.at(pic.x, d.y - 50).herSneeze());
                pic.once('animationcomplete-gags-sprinkler-sneeze', () => {
                    stage = 'walk';
                    t = 0;
                    // (Turned round: back the way she came; or away from what soaked her.)
                    dir = away || -dir;
                    pic.setFlipX(dir < 0);
                    end = s.stopShort(pic.x, pic.x + dir * g.walkV * g.walkMs / 1000, d.y, 16);
                    pic.play('gags-sprinkler-walk');
                });
            }));
            s.script = (dt) => {
                t += dt * 1000;
                if (stage === 'stop' && run && t < g.slideMs) pic.x += dir * PLAYER.runSpeed * (1 - t / g.slideMs) * dt;
                if (stage === 'walk') {
                    pic.x += dir * Math.min(g.walkV * dt, Math.max(0, (end - pic.x) * dir));
                    if (t > stepAt) { stepAt = t + 500; sfx.at(pic.x, d.y).splashSmall(); }
                    if (t >= g.walkMs || Math.abs(end - pic.x) < 0.5) {
                        stage = 'done';
                        pic.anims.pause();
                        done();
                    }
                }
                p.x = pic.x;
            };
        },
        show: () => {
            self.pic?.destroy();
            self.pic = null;
        },
    };
}

// A cabin door that flies open as she comes by (population: `haz_swing`): with no tell (the user,
// 2026-11-18: "Let the opening of the door surprise the player"; its handle rattled and it shook), it
// bursts open toward us and swings round flat against the wall past its hinge, and slams shut again. Whoever opened it looks out meanwhile. It takes a cabin door's place.
// Its swing is its own clip (`gags` sheet, tools/build_gags.py; the user, 2026-11-18: the leaf drawn
// in code was a door picture stretched, and changed colour): the door alone, or (13a) the same swing
// slamming her flat against the wall when she stands just past its hinge facing it (`zone`, px past
// its middle), and she slides down the wall. Both start from the world's shut door, in its muted
// colours; the doorway's dark and whoever is in it are the world's, behind the clip. From any other
// side it never hits her (the user, 2026-11-18): it bursts once she is clear of its swing.
export class SwingDoor {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, reach, delay (s), who }
        const m = s.cache.json.get('gags-meta');
        this.meta = m;
        this.shut = s.add.image(def.x, def.y, 'shipart', 'door-cabin-bg').setOrigin(0.5, 1).setDepth(D.decor + 0.1);
        this.dark = s.add.rectangle(def.x, def.y - 2, 28, 70, 0x2e222f).setOrigin(0.5, 1).setDepth(D.decor + 0.1).setVisible(false);
        this.pic = s.add.sprite(def.x, def.y, 'gags', m.anims['door-burst'][0]).setOrigin(m.door.x / m.cell, m.floor / m.cell)
            .setDepth(D.props + 0.2).setVisible(false);
        world.add([this.shut, this.dark, this.pic]);
        this.who = world.people.add({ id: `${def.id}_who`, who: def.who, x: def.x - 2, y: def.y, route: 'inside', face: -1, idle: 'idle', layer: 'back', owned: true });
        world.people.doorway(this.who, def.x - 14, def.x + 14, def.y - 72, def.y);
        if (this.who) this.who.gone = true;
        this.state = 'shut';
        this.armed = true;
        this.at = 0;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (!nearby(s, d)) return;
        const dx = p.x - d.x, at = here(s, d) && Math.abs(p.y - d.y) < 40, within = at && Math.abs(dx) < d.reach;
        if (this.state === 'shut') {
            if (!within && time > this.at) this.armed = true;
            if (within && this.armed) {
                this.armed = false;
                this.state = 'wait';
                this.at = time + d.delay * 1000;
            }
        } else if (this.state === 'wait') {
            // (Someone inside about to come out: nothing shows it.)
            // (Coming up to it from past its hinge, facing it: it waits for her there, a while. Anywhere
            // else in its swing, the doorway or the wall it sweeps, it waits until she is clear: it only
            // ever hits her from that side, 13a; the user, 2026-11-18.)
            const z = this.meta.door.zone, coming = at && p.flipX && dx > z[1] && dx < d.reach + 20 && p.body.velocity.x < -20;
            const gag = at && p.flipX && dx >= z[0] && dx <= z[1], inSwing = at && dx > -20 && dx < 50 && !gag;
            if (time > this.at && !(coming && time < this.at + 1200) && !inSwing) {
                this.lookOut(dx);
                sfx.at(d.x, d.y).doorBang();
                // Just past its hinge, facing it: slammed flat (13a); with a tangerine on her, her
                // reaction, and the door swings as it does alone.
                const onFloor = p.body.blocked.down || p.body.touching.down;
                this.started = false;
                if (at && onFloor && s.mode === 'play' && p.flipX && dx >= z[0] && dx <= z[1]) {
                    if (this.world.carry) this.world.carryBox.spill(d.x + 20, false, 'door');
                    else s.scareContact(d.x + 14, 'door', { ride: this.ride() });
                }
                if (!this.started) this.burst(time);
            }
        }
    }

    // Whoever opened it, in the doorway, looking her way.
    lookOut(dx) {
        if (!this.who) return;
        this.who.gone = false;
        this.who.dir = dx < 0 ? -1 : 1;
        this.world.people.place(this.who);
        this.world.people.refresh();
    }

    // Back in: the shut door, nobody.
    close() {
        this.shut.setVisible(true);
        this.dark.setVisible(false);
        this.pic.setVisible(false);
        if (this.who) {
            this.who.gone = true;
            this.world.people.refresh();
        }
    }

    // The door alone: open, flat against the wall, slammed shut (its clip's last frame is the shut
    // door itself, so the world's takes over unseen).
    burst(time) {
        const d = this.def;
        this.state = 'burst';
        this.at = time + 300;
        this.shut.setVisible(false);
        this.dark.setVisible(true);
        this.pic.setVisible(true).setDepth(this.scene.DEPTH.props + 0.2).play('gags-door-burst');
        this.pic.on('animationupdate', this.shutting, this);
        this.pic.once('animationcomplete-gags-door-burst', () => {
            this.pic.off('animationupdate', this.shutting, this);
            if (this.state !== 'burst') return;
            this.close();
            sfx.at(d.x, d.y).doorShut();
            this.state = 'shut';
            this.at = this.scene.time.now + 1500;
        });
    }

    // (Its last frame is the world's shut door, holes and all: the doorway's dark goes as it shuts,
    // or the wall seen through them would be dark; and whoever looked out goes in with it, or they show through its
    // inset lines: the user, 2026-12-10, "a few layering issues there".)
    shutting(anim, frame) {
        if (frame.index !== anim.frames.length) return;
        this.dark.setVisible(false);
        if (this.who && !this.who.gone) {
            this.who.gone = true;
            this.world.people.refresh();
        }
    }

    // 13a, the ship scene's `thingGag`: her own picture until the leaf covers her (its second frame),
    // then she is in the clip: slammed flat under it, left flat on the wall as it slams shut, she
    // slides down and sits. Back from it, the door is shut.
    ride() {
        const s = this.scene, d = this.def, p = s.player;
        return {
            play: (done) => {
                this.started = true;
                this.state = 'squash';
                p.setVisible(true);
                this.shut.setVisible(false);
                this.dark.setVisible(true);
                this.pic.setVisible(true).setDepth(p.depth + 0.01).play('gags-door-squash');
                const cover = (anim, frame) => {
                    if (frame.index < 2) return;
                    p.setVisible(false);
                    if (frame.index === 3) sfx.at(d.x, d.y).thump();
                    if (frame.index >= 3) this.pic.off('animationupdate', cover);
                };
                this.pic.on('animationupdate', cover);
                this.pic.on('animationupdate', this.shutting, this);
                this.pic.once('animationcomplete-gags-door-squash', () => {
                    if (this.state !== 'squash') return;
                    this.pic.off('animationupdate', cover);
                    this.pic.off('animationupdate', this.shutting, this);
                    p.setVisible(false);
                    sfx.at(d.x, d.y).doorShut();
                    this.shut.setVisible(true);
                    this.dark.setVisible(false);
                    if (this.who) { this.who.gone = true; this.world.people.refresh(); }
                    s.time.delayedCall(350, () => {
                        if (this.state !== 'squash') return;
                        this.pic.play('gags-door-slide');
                        this.pic.once('animationcomplete-gags-door-slide', () => done());
                    });
                });
            },
            show: () => {
                this.pic.anims.stop();
                this.close();
                this.state = 'shut';
                this.at = s.time.now + 1500;
            },
        };
    }
}

// A cabin door with a "Do Not Disturb" sign on its handle (population: `haz_dnd`). E at it: whoever
// is in is not dressed for visitors: "Startled". Left alone, nothing.
export class DndDoor {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, who }
        // (Shut: the cabin door with its sign hung where the lever is mounted, exactly the first frame of its own
        // swing; the user, 2026-11-19: `assets/source/ship/dnd-hanger/`. Its swing open and shut: the swinging doors'
        // own clip in this door's full colours, the sign going round with the lever's mount and behind the leaf
        // once it is past edge-on; the user, 2026-11-18: hidden while open, it went with its frame.)
        const m = s.cache.json.get('gags-meta');
        this.shut = s.add.image(def.x, def.y, 'door-cabin-dnd').setOrigin(0.5, 1).setDepth(D.decor + 0.1);
        this.dark = s.add.rectangle(def.x, def.y - 2, 28, 70, 0x2e222f).setOrigin(0.5, 1).setDepth(D.decor + 0.1).setVisible(false);
        this.pic = s.add.sprite(def.x, def.y, 'gags', m.anims['door-burst-full'][0]).setOrigin(m.door.x / m.cell, m.floor / m.cell)
            .setDepth(D.decor + 0.13).setVisible(false);
        world.add([this.shut, this.dark, this.pic]);
        this.who = world.people.add({ id: `${def.id}_who`, who: def.who, x: def.x, y: def.y, route: 'inside', face: -1, layer: 'back', owned: true });
        world.people.doorway(this.who, def.x - 14, def.x + 14, def.y - 72, def.y);
        if (this.who) this.who.gone = true;
        this.busy = false;
        world.things.push({ ...def, items: [], reach: 16, interact: () => this.knock() });
    }

    // (Her D does not bring them to the door, the cry nor "Excuse me!!!": only a knock does; the user, 2026-12-09, "Let's
    // remove their reaction to a dash. Just a knock".)

    // (`heard`: a clatter outside, or her cry, brought them to the door: a fright only if she is by
    // it; `cried`: her own cry did, and nothing forgives it; `look`: a tangerine in the trays did,
    // and they look about and see nobody: no fright, wherever she is.)
    knock(heard, cried = false, look = false) {
        const s = this.scene, p = s.player, d = this.def;
        if (this.busy || (this.world.carry && !heard)) return false;
        this.busy = true;
        // Her knuckles on it (E), the door, and whoever is in.
        if (!heard) sfx.knock();
        sfx.at(d.x, d.y).door();
        if (this.who) sfx.at(d.x, d.y).oh();
        this.shut.setVisible(false);
        this.dark.setVisible(true);
        this.pic.setVisible(true).play('gags-dnd-open');
        if (this.who) {
            this.who.gone = false;
            this.who.dir = p.x < d.x ? -1 : 1;
            this.world.people.place(this.who);
            this.world.people.refresh();
            if (look) {
                // (This way and that, at the empty corridor.)
                this.world.people.idle(this.who);
                for (let i = 1; i <= 3; i++) s.time.delayedCall(i * 420, () => { this.who.dir = -this.who.dir; this.world.people.place(this.who); });
            } else this.world.people.play(this.who, 'shriek');
        }
        const by = !look && (!heard || (Math.abs(p.x - d.x) < 3 * M && Math.abs(p.y - d.y) < 60));
        if (by && cried && this.world.carry) this.world.carryBox.spill(d.x, false, 'dnd', { force: cried });
        else if (by && !this.world.carry) s.scareContact(d.x + (p.x < d.x ? 12 : -12), 'dnd', { force: cried });
        s.time.delayedCall(look ? 1900 : 1700, () => {
            if (this.who) {
                this.who.gone = true;
                this.world.people.refresh();
            }
            // (Swung shut: its last frame is the shut door itself, the doorway's dark gone with it.)
            this.pic.play('gags-dnd-shut');
            this.pic.on('animationupdate', (anim, frame) => { if (frame.index === anim.frames.length) this.dark.setVisible(false); });
            this.pic.once('animationcomplete-gags-dnd-shut', () => {
                this.pic.off('animationupdate');
                this.pic.setVisible(false);
                this.shut.setVisible(true);
                this.dark.setVisible(false);
                sfx.at(d.x, d.y).doorShut();
                this.busy = false;
            });
        });
        return true;
    }

    update() {}
}

// --- Region 1's decks filled (docs/plan-three-uses.md §4.2; step 4, 2026-11-16) ------------------

// A suitcase on its wheels in a cabin corridor (population: `haz_suitcase_4`): it rolls to and fro
// between two door frames with the ship's slow roll, slowing at each end with a creak before it
// comes back. Hop it: walked into, it is a bump. In a lunge it is sent rolling to the corridor's
// end, and stays there. A thrown tangerine only bounces off it.
export class Roller {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        // (Its roll short of any door or wall across the deck: ShipScene `stopShort`.)
        // (`thing`: a gym ball instead of the suitcase, `Roller.BALL`: its own pictures, height and hit.)
        // (`thing: "wheel"`: La Cucina's wheel of parmesan, loose on the floor, `Roller.WHEEL`: a ball in all but its
        // pictures and size; part 11's third round, 36.)
        // (`thing: "cup"`: deck 6's cup rolling in the theatre's aisle, 61, `Roller.CUP`: a ball in all but its pictures and
        // size, its lid and straw turned by the px rolled.)
        this.ball = def.thing === 'gymball' || def.thing === 'wheel' || def.thing === 'cup';
        this.B = def.thing === 'wheel' ? Roller.WHEEL : def.thing === 'cup' ? Roller.CUP : Roller.BALL;
        this.kind = def.thing === 'wheel' || def.thing === 'cup' ? def.thing : 'gymball';
        // (`thing: "stool"`: deck 6's Library's step stool, 22, `Roller.STOOL`: the suitcase's roll, tilt and creak (the
        // user, 2026-12-02: "the speed and acceleration must match those of the rolling luggage cases"), its own picture;
        // run into, a trip or a bump (25a, 25b), no ride.)
        this.stool = def.thing === 'stool';
        if (this.stool) this.kind = 'stool';
        // (`thing: "car"`: a boy's remote-control car, `Roller.CAR`: driven, not rolling with the ship; part 11's third round, 20.)
        this.car = def.thing === 'car';
        this.halfW = this.car ? Roller.CAR.half : this.ball ? this.B.half : this.stool ? Roller.STOOL.half : Roller.HALF;
        this.hop = this.car ? Roller.CAR.hop : this.ball ? this.B.hop : this.stool ? Roller.STOOL.hop : Roller.HOP;
        const span = s.spanOn((def.x0 + def.x1) / 2, def.x0, def.x1, def.y, this.halfW);
        this.def = def = { ...def, x0: span.lo, x1: span.hi };   // { x0, x1, y, v (m/s, its fastest) }
        // (Its handle pulled up: the one she rides in her gag, 6b, cut from that picture.)
        // (`look`: another colour of it, its world picture and her gags with it: deck 5's red, tools/recolour_suitcase.py.)
        this.sprite = s.add.image(def.x0, def.y, 'things', this.car ? 'toy-buggy' : this.ball ? this.B.frame(def.look, 0)
                                  : this.stool ? 'library-stool' : def.look ? `suitcase-rolling-${def.look}` : 'suitcase-rolling').setOrigin(0.5, 1)
            // (The boy's car passes in front of him: he stands back at the wall, not in her way, the user, 2026-11-29: "the
            // car has to obscure him as it passes, because now he is in the background". The people are at props + 0.05.)
            .setDepth(D.props + (this.car ? 0.07 : 0.03));
        this.way = 1;               // (the car's: the way it is driven)
        this.haltUntil = 0;
        world.add([this.sprite]);
        this.mid = (def.x0 + def.x1) / 2;
        this.half = (def.x1 - def.x0) / 2;
        this.period = 2 * Math.PI * this.half / (def.v * M);    // seconds for a roll there and back
        this.x = def.x0;
        this.phase = 0;
        this.parked = false;
        // (`after`: not there until it holds: deck 5's, once the lunch is delivered, off the lunch's way, the user,
        // 2026-11-26: a tray's low hop does not clear it.)
        this.away = !!def.after && !world.cond(def.after);
        this.sprite.setVisible(!this.away);
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        if (this.away) {
            if (!this.world.cond(d.after)) return;
            this.away = false;
            this.sprite.setVisible(true);
        }
        if (this.gag) return this.balance(time);
        if (!nearby(s, d) || this.parked) return;
        if (this.car) return this.drive(dt, time);
        const was = Math.sin(this.phase);
        this.phase += dt * 2 * Math.PI / this.period;
        this.x = this.mid - this.half * Math.cos(this.phase);
        if (this.ball) {
            // (A ball turns as it rolls, its light still: its picture by how far it has come from its forward end.)
            this.sprite.setX(this.x).setFrame(this.B.frame(d.look, this.x - d.x0));
        } else {
            // (At an end: the creak, as it stops and comes back.)
            if (Math.sign(Math.sin(this.phase)) !== Math.sign(was)) sfx.at(this.x, d.y).creak();
            this.sprite.setX(this.x).setAngle(Math.sin(this.phase) * 4);
        }
        // Her against it (its height is a hop's).
        if (!here(s, d) || Math.abs(p.x - this.x) > PLAYER.bodyWidth / 2 + this.halfW - 4 || p.y <= d.y - this.hop || p.y - PLAYER.bodyHeight >= d.y) return;
        if (s.isLunging()) {
            // Sent rolling to the corridor's end, the way she was going; it stays there.
            this.parked = true;
            const away = p.body.velocity.x < 0 ? -1 : 1;
            s.smash(this.x, d.y - 16, false);
            if (this.ball) {
                // (A ball rolls off to its end of the room, turning as it goes.)
                const to = s.stopShort(this.x, away > 0 ? d.x1 + 3 * M : d.x0 - 3 * M, d.y, this.halfW), from = this.x;
                s.tweens.addCounter({ from: 0, to: 1, duration: 1400, ease: 'Quad.easeOut', onUpdate: tw => {
                    const x = from + (to - from) * tw.getValue();
                    this.sprite.setX(x).setFrame(this.B.frame(d.look, x - d.x0));
                } });
                this.resume(to, 1400);
                return;
            }
            sfx.at(this.x, d.y).creak();
            const to = s.stopShort(this.x, away > 0 ? d.x1 + 3 * M : d.x0 - 3 * M, d.y, this.halfW);
            s.tweens.add({ targets: this.sprite, x: to, angle: away * 12, duration: 1400, ease: 'Quad.easeOut',
                onComplete: () => this.sprite.setAngle(0) });
            this.resume(to, 1400);
        } else if (this.world.carry) {
            this.world.carryBox.spill(this.x, false, this.ball || this.stool ? this.kind : 'suitcase', { vx: Math.sin(this.phase) * 50 });
        } else if (this.ball && this.kind === 'gymball') {
            s.scareContact(this.x, 'gymball', { ride: this.ride() });
        } else if (this.ball || this.stool) {
            // (No gag of its own: at her front a trip forward onto her belly, 25a; at her back on her bottom, 25b.)
            s.scareContact(this.x, this.kind, { vx: Math.sin(this.phase) * this.half * 2 * Math.PI / this.period });
        } else {
            // (Rolled into her back, she rides it to the end of its roll, 6b: it waits meanwhile.)
            // (Standing at an end of its roll, it sets off for the other end with her.)
            const vx = Math.sin(this.phase) * this.half * 2 * Math.PI / this.period;
            const dir = Math.abs(vx) > 5 ? Math.sign(vx) : this.x < this.mid ? 1 : -1;
            const ride = { x: this.x, y: d.y, dir, v: vx, endX: dir > 0 ? d.x1 : d.x0, look: d.look,
                           hide: () => { this.parked = true; this.sprite.setVisible(false); },
                           show: () => { this.parked = false; this.sprite.setVisible(true).setAngle(0); } };
            s.scareContact(this.x, 'suitcase', { vx, ride });
        }
    }
}
// A gym ball under her feet (51, the ship scene's `thingGag`; the user, 2026-12-19; `GAGS.gymball`): all of it from one clock, her pictures drawn without a ball, this one under them.
Roller.prototype.ride = function () {
    return {
        now: true,
        play: (done) => {
            const s = this.scene, p = s.player, d = this.def, m = s.cache.json.get('her-mishaps-meta').anims['ball-balance'], dir = p.flipX ? -1 : 1;
            const pic = s.add.sprite(p.x, d.y, 'her').setOrigin(0.5, 1).setFlipX(dir < 0).setDepth(p.depth);
            s.worldLayer.add(pic);
            s.behindShell(pic, d.x0, d.y);
            this.parked = true;
            // (It rolls no further than its dash would send it, nor into the next thing aft.)
            const end = s.stopShort(this.x, dir > 0 ? d.x1 + M : d.x0 - 3 * M, d.y, this.halfW);
            this.gag = { t0: s.time.now, pic, m, dir, done, end, x0: p.x, up0: Math.max(0, d.y - p.y), at: this.x };
            sfx.at(this.x, d.y).bounce();
            this.balance(s.time.now);
        },
        show: () => {
            this.gag?.pic.destroy();
            this.gag = null;
            this.resume(this.x, 0);
        },
    };
};
Roller.prototype.balance = function (time) {
    const s = this.scene, g = this.gag, G = GAGS.gymball, d = this.def, u = time - g.t0, v = u - G.hopMs, foot = d.y + PLAYER.sink;
    if (v < 0) {
        // Onto it, in her jump's own pictures.
        const h = u / G.hopMs, x = g.x0 + (g.at - g.x0) * h, A = s.cache.json.get('her-meta').anims;
        g.pic.setTexture('her', A[h < 0.5 ? 'rise' : 'apex'][0]).setPosition(Math.round(x), Math.round(foot - g.up0 * (1 - h) - G.up * h - G.rise * 4 * h * (1 - h)));
        return;
    }
    let i = 0, t = v;
    while (i < G.play.length - 1 && t >= G.play[i][1]) t -= G.play[i++][1];
    const f = G.play[i][0], off = G.play.findIndex(q => q[0] === 14), slip = G.play.slice(0, off).reduce((a, q) => a + q[1], 0);
    const sway = G.sway * Math.sin(Math.min(v, slip) / 150) * Math.min(1, v / 300), k = Math.max(0, v - slip) / 1000, K = Math.min(k, G.roll[0] / G.roll[1]);
    let x = g.at + g.dir * (sway + G.roll[0] * K - G.roll[1] * K * K / 2);
    if ((x - g.end) * g.dir > 0) x = g.end;
    this.x = Math.round(x);
    this.sprite.setX(this.x).setFrame(this.B.frame(d.look, this.x - d.x0));
    const her = Math.round(g.at + g.dir * sway);
    g.pic.setTexture('her-mishaps', g.m[f]).setPosition(her, foot);
    const p = s.player;
    p.body.x += her - p.x;
    p.x = her;
    // Its sounds, each once as its picture comes: a gasp at each tip, her cry as it goes, the floor.
    if (f !== g.was) {
        if (f === 5 && g.was === 4 || f === 13) sfx.at(her, d.y).oh();
        if (f === 14) { sfx.yelp(); sfx.at(her, d.y).slip(); }
        if (f === 21) { sfx.at(her, d.y).thump(); rumble('bump'); }
        g.was = f;
    }
    if (v >= G.play.reduce((a, q) => a + q[1], 0) && !g.ended) {
        g.ended = true;
        g.done();
    }
};
// The boy's car (part 11's third round, 20): 19 px long, 10 px to its roof (its antenna is a thin wire she passes);
// `pause` ms at each end of its run.
Roller.CAR = { half: 9, hop: 11, pause: 600, halt: 3000 };
// Her cry: the boy starts, and his car stands a while.
Roller.prototype.heard = function () {
    if (this.car && !this.parked && this.world.hears(this.x, this.def.y)) this.haltUntil = this.scene.time.now + Roller.CAR.halt;
};
// The car's own way of moving: a steady pace from end to end, a pause and a turn at each; and her against it.
Roller.prototype.drive = function (dt, time) {
    const s = this.scene, p = s.player, d = this.def, C = Roller.CAR;
    const moving = time >= this.haltUntil;
    if (moving) {
        this.x += this.way * d.v * M * dt;
        if (this.x >= d.x1 || this.x <= d.x0) {
            this.x = Phaser.Math.Clamp(this.x, d.x0, d.x1);
            this.way = -this.way;
            this.haltUntil = time + C.pause;
        }
    }
    // (Its picture faces forward, its antenna at its back: the user, 2026-11-29, "The toy car moves backwards".)
    this.sprite.setX(Math.round(this.x)).setFlipX(this.way > 0);
    if (!here(s, d) || Math.abs(p.x - this.x) > PLAYER.bodyWidth / 2 + C.half - 4 || p.y <= d.y - C.hop || p.y - PLAYER.bodyHeight >= d.y) return;
    const vx = moving ? this.way * d.v * M : 0;
    if (s.isLunging()) {
        // (In her dash it is sent off to its run's end, and stays there.)
        this.parked = true;
        const away = p.body.velocity.x < 0 ? -1 : 1;
        s.smash(this.x, d.y - 6, false);
        const to = s.stopShort(this.x, away > 0 ? d.x1 + 3 * M : d.x0 - 3 * M, d.y, C.half);
        s.tweens.add({ targets: this.sprite, x: to, duration: 900, ease: 'Quad.easeOut' });
        this.resume(to, 900);
    } else if (time > (this.hitAt ?? 0)) {
        // (One thing at a time: a load spilled is not a trip in the next frame as well.)
        this.hitAt = time + 1500;
        if (this.world.carry) this.world.carryBox.spill(this.x, false, 'car', { vx });
        else s.scareContact(this.x, 'car', { vx });
    }
};
// Sent off by her dash to `x` (in `ms`), it rests there `Roller.REST` ms, then goes back to the nearer end of its own run at
// its own speed and on with its round from there (the user, 2026-12-09: "they all resume their regular paths after that").
Roller.REST = 2000;
Roller.prototype.resume = function (x, ms) {
    const s = this.scene, d = this.def, end = Math.abs(x - d.x0) < Math.abs(x - d.x1) ? d.x0 : d.x1;
    s.time.delayedCall(ms + Roller.REST, () => {
        if (!this.parked) return;
        const way = Math.sign(end - x) || 1;
        if (this.car) this.sprite.setFlipX(way > 0);
        s.tweens.addCounter({ from: x, to: end, duration: Math.max(300, Math.abs(end - x) / (d.v * M) * 1000), ease: 'Sine.easeInOut',
            onUpdate: tw => {
                const at = tw.getValue();
                this.sprite.setX(this.car ? Math.round(at) : at);
                if (this.ball) this.sprite.setFrame(this.B.frame(d.look, at - d.x0));
            },
            onComplete: () => {
                this.x = end;
                if (this.car) {
                    this.way = end === d.x0 ? 1 : -1;
                    this.haltUntil = s.time.now + Roller.CAR.pause;
                } else this.phase = end === d.x0 ? 0 : Math.PI;
                this.sprite.setAngle(0);
                this.parked = false;
            } });
    });
};
// Her feet over this, she clears it: its body (the handle is a thin rail she passes).
Roller.HOP = 30;
Roller.HALF = 12;               // px from its middle to its front
// The gym's balls (plan-the-rest §7f, 8): 24 px across, a hop clears them; 32 pictures over a whole turn, its light
// still (tools/build_gym_ball.py), the turn by the px rolled over its radius, clockwise rolling aft.
const turned = (B, rolled) => String(((Math.round(rolled / B.r / (2 * Math.PI) * B.frames) % B.frames) + B.frames) % B.frames).padStart(2, '0');
Roller.BALL = { half: 12, hop: 24, r: 12, frames: 32, frame: (look, rolled) => `gym-ball-${look}-${turned(Roller.BALL, rolled)}` };
Roller.ballFrame = Roller.BALL.frame;
// La Cucina's wheel of parmesan (part 11's third round, 36): 20 px across, sixteen pictures over a turn, its rim and
// light still, its marks moved round its middle (tools/build_cheese_wheel.py). **Its height for her is 14 px, not its
// picture's 19:** the lunch is carried through La Cucina, and a load's hop peaks at 24 px. Standing still, swept
// (2026-11-29): at 20 px one take-off of thirteen cleared it with the lunch, at 14 px five (28 to 44 px short of its
// middle), as the car; hands free ten of thirteen at any height. With a load her feet cross its top 5 px, in front of it.
Roller.WHEEL = { half: 10, hop: 14, r: 10, frames: 16, frame: (look, rolled) => `cheese-wheel-${turned(Roller.WHEEL, rolled)}` };
// Deck 6's cup (61): 14 px across (16 until 2026-12-05, the user: "too large"; the frames their Paint touches), 16 tall
// with its straw's tip; thirty-two pictures over a turn, its lid with the straw turned as one picture
// (tools/build_cup.py), by the px rolled over its radius (7); its height for her a hop's, as the wheel's (the pills hop
// it as it comes).
Roller.CUP = { half: 7, hop: 14, r: 7, frames: 32, frame: (look, rolled) => `drink-cup-${turned(Roller.CUP, rolled)}` };
// Deck 6's step stool (22): 25 px wide, 23 tall; her feet over 20 px clear it.
Roller.STOOL = { half: 12, hop: 20 };

// The dog's lead (the dog and its owner made together, the user, 2026-11-17: "the lady and the dog
// are loosely connected, the leash looks weird and glitches on its connecting ends"): where it
// leaves her fist and where it is clipped to the collar, px from the sprite's foot (in front, up),
// measured in every frame of their clips on the people's sheet (her fist is still in all of her
// idle's); the picture's own colours; how high its lowest point hangs over the carpet; where the
// fruit is in the dog's mouth.
const LEAD = {
    fist: [7.5, 32],
    collar: { stand: [2.5, 12],
              walk: [[0.5, 13], [0.5, 12], [0.5, 12], [0.5, 13], [0.5, 13], [0.5, 12], [0.5, 12], [1.5, 13]],
              run: [[4.5, 12], [4.5, 12], [4.5, 9], [4.5, 9], [4.5, 10], [3.5, 11]],
              sit: [[2.5, 12], [3.5, 11], [3.5, 11], [2.5, 11], [2.5, 11], [2.5, 11], [2.5, 11], [2.5, 11], [2.5, 11]] },
    core: 0x6e2727, edge: 0x2e222f,
    low: 3,
    mouth: [10, 11],
};
// Their moments together (approved 2026-11-17), each one picture of the two (assets/source/people/
// dogowner-raw/README.md), the dog sprite and the drawn lead hidden while it plays:
// - her cry: the dog runs to its place at her feet in their picture (`dx` px in front of her, where
//   its sitting picture lies on theirs), winds the lead round her legs (`wind`), they stand tied
//   (`tied`) until `ms` after the cry, at least `tiedMin`, and it unwinds it (`unwind`);
const WIND = { dx: 17, ms: 5000, tiedMin: 1500 };
// - three fetches: she tosses her the tennis ball (`toss`). It is in her hand in the clip until
//   frame `release`, where her hand opens; from then the game's ball flies, from where the clip
//   held it (`from`: px in front of her middle, up from her feet), in a lob (gravity `g`, its top
//   over the release a fifth of the way across, within `top`) to her chest;
const TOSS = { release: 6, from: [13, 38], g: 400, top: [0.22, 16, 40], chest: 30 };
// - a trip on its lead: the dog runs to her face (`dog` px in front of her middle, facing her) and
//   licks it, one picture of her lying dazed and the dog (`gag-dog-lick`, her mishaps' sheet: its
//   cell's middle `gag` px in front of hers). Its collar in each frame of that picture, (column,
//   row) of its 128 x 96 frames, where her middle is column 48 + 0.5 and the floor under the dog
//   row 72 (her hand under her chin, 74, is her cell's bottom row).
const LICK = { dog: 45, gag: 16,
               collar: [[90, 62], [90, 61], [89, 62], [88, 63], [87, 64], [88, 63], [89, 62], [90, 61]] };
// (What it does by itself, its lead its own: the states in which a cry, a tangerine or a lunge reach it.)
const FREE = new Set(['sit', 'sat', 'walk', 'aside']);
// A point of a person's picture in the world: `at` px in front of its middle (the way it faces) and
// up from its feet, on the px the sprite is drawn at.
// (By where the person is, not its sprite, which is only placed while she is near.)
const leadEnd = (p, at) => ({ x: Math.round(p.x) + (p.dir < 0 ? -at[0] : at[0]), y: p.sprite.y - at[1] });
// A straight run of points from a to b, one a px.
const lineOf = (a, b) => {
    const n = Math.max(1, Math.abs(b.x - a.x), Math.abs(b.y - a.y));
    return Array.from({ length: n + 1 }, (_, i) => ({ x: a.x + (b.x - a.x) * i / n, y: a.y + (b.y - a.y) * i / n }));
};

// A small dog on a long lead (population: `haz_dog_4`), its owner in her cabin's doorway holding
// the other end. The dog trots about within the lead's reach and sits now and then; where the lead
// sags to the carpet it is a line to hop: run into, she trips on it (the user, 2026-11-16): with a
// tangerine on her she stumbles forward and it flies on ahead of her; without, she falls flat on
// her belly, dizzy, and goes back to her checkpoint (`tripped`). At first it held her back like a
// wall, then it was a stagger with nothing lost. A
// tangerine rolled within its reach it fetches and brings back to her feet: not spent; three
// fetches and its owner tosses her the tennis ball. Her cry: it howls back and runs round its
// owner's legs, the lead wound round them a while (5 s from the cry): nothing to trip on. Tripped
// on its lead, she lies there and it comes and licks her face. Those three are pictures of the two
// of them together (WIND, TOSS, LICK). In a lunge it jumps aside.
export class Fetcher {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: the doorway, y, who: the owner, reach: px, gives }
        // (Her cabin's door standing open behind her.)
        world.add([s.add.image(def.x, def.y, 'shipart', 'door-cabin-ajar').setOrigin(0.5, 1).setDepth(D.decor + 0.1)]);
        this.owner = world.people.add({ id: `${def.id}_owner`, who: def.who, x: def.x, y: def.y, route: 'inside', face: 1,
                                        idle: 'idle', layer: 'back', owned: true, inWay: true });
        // (`inWay`: the lead between them is in her way: both in full colour, src/highlight.js's `restPeople`.)
        this.dog = world.people.add({ id: `${def.id}_dog`, who: 'dog', x: def.x + 60, y: def.y, route: 'inside', face: 1, owned: true, inWay: true });
        // (Over the dog: from behind it the lead runs along its back to the collar, as in their picture;
        // and under her, so that her fist closes over its end.)
        this.lead = s.add.graphics().setDepth(D.props + 0.06);
        this.owner.sprite.setDepth(D.props + 0.07);
        world.add([this.lead]);
        this.state = 'sit';
        this.at = 0;
        this.fetches = 0;
        this.flatUntil = 0;
    }

    // Where the lead leaves her fist, and where it is clipped to the dog's collar: measured in every
    // frame of their clips (LEAD), in world px; the sprites are drawn at whole px (roundPixels).
    hand() {
        return leadEnd(this.owner, LEAD.fist);
    }

    collar() {
        // (Licking her face, the dog is in her picture: its collar there, by the frame shown.)
        if (this.lickGag) {
            const gag = this.lickGag, i = (gag.anims.currentFrame?.index ?? 1) - 1;
            const [col, row] = LICK.collar[i] ?? LICK.collar[0];
            return { x: gag.x + this.licked.face * (col - 63.5), y: gag.y - 75 + row };
        }
        const g = this.dog, f = Number(g.sprite.frame.name);
        let at = LEAD.collar.stand;
        for (const [clip, frames] of Object.entries(g.meta.anims)) {
            const i = frames.indexOf(f);
            if (i >= 0 && LEAD.collar[clip]) at = LEAD.collar[clip][i] ?? at;
        }
        return leadEnd(g, at);
    }

    // Where she meets the lead (`trip`), as it always was: a little over halfway from her hand to the
    // dog; the lead's lowest point, LEAD.low px over the carpet (the user, 2026-11-17: hung at her
    // waist, it could not trip her; "make the leash hang lower").
    sag() {
        const h = this.hand(), c = this.collar();
        return { x: h.x + (c.x - h.x) * 0.62, y: this.def.y - LEAD.low };
    }

    // The lead's line, point by point from her fist to the collar: down from her fist to its lowest
    // point and up again to the collar, each side a curve level at the bottom; or after her cry along
    // the carpet.
    curve(time) {
        const h = this.hand(), c = this.collar(), floor = this.def.y - 1;
        if (time < this.flatUntil) {
            const foot = { x: h.x + Math.sign(c.x - h.x) * 3, y: floor };
            return [...lineOf(h, foot), ...lineOf(foot, { x: c.x, y: floor }), ...lineOf({ x: c.x, y: floor }, c)];
        }
        const m = this.sag();
        const hang = (end) => {
            const n = Math.ceil(Math.abs(m.x - end.x) + Math.abs(m.y - end.y)) + 1;
            return Array.from({ length: n + 1 }, (_, i) => {
                const t = i / n;
                return { x: end.x + (m.x - end.x) * t, y: m.y + (end.y - m.y) * (1 - t) ** 2 };
            });
        };
        return [...hang(h), ...hang(c).reverse()];
    }

    go(state, ms = 0) {
        this.state = state;
        this.at = this.scene.time.now + ms;
    }

    // Where the lead lets it go: its reach either way from the doorway, short of any door or wall
    // across the deck (ShipScene `stopShort`: the lead does not go through walls).
    range() {
        const d = this.def;
        return (this.span ??= this.scene.spanOn(d.x, d.x - d.reach, d.x + d.reach, d.y, 10));
    }

    // Her cry: a howl back at her, and it runs to its owner and round her legs: the lead lies along
    // the carpet as it runs, then wound round her legs a while (WIND), and no one trips on it.
    heard() {
        const d = this.def, s = this.scene, g = this.dog, o = this.owner;
        if (!g || !this.world.hears(g.x, d.y) || !FREE.has(this.state) || this.tossDir) return;
        sfx.at(g.x, d.y).howl();
        this.flatUntil = Infinity;              // until it has unwound
        this.windSide = Math.sign(g.x - o.x) || o.dir;
        this.windEnd = s.time.now + WIND.ms;
        this.target = o.x + this.windSide * WIND.dx;
        this.go('wind');
    }

    // At her feet: the two of them in one picture (the dog sprite and the drawn lead hidden), round
    // her legs, tied, unwound; then the dog sitting at her feet as in that picture, the lead its own.
    wound() {
        const s = this.scene, o = this.owner, g = this.dog, P = this.world.people;
        this.go('winding');
        this.together = true;
        g.sprite.setAlpha(0);
        o.dir = this.windSide;
        P.place(o);
        this.ownerClip('wind', () => {
            this.go('tied');
            this.ownerClip('tied');
            s.time.delayedCall(Math.max(WIND.tiedMin, this.windEnd - s.time.now), () => {
                this.go('unwinding');
                // (Its last frame is their picture, the dog sat at her feet: held, until it gets up.)
                this.ownerClip('unwind', () => this.go('sat', 1200));
            });
        });
    }

    // Getting up from her feet after their picture: the dog sprite where it sat in it, the lead its
    // own again (the lead changes as the dog moves off, never while all three stand still).
    apart() {
        const o = this.owner, g = this.dog, P = this.world.people;
        this.together = false;
        this.flatUntil = 0;
        g.x = o.x + this.windSide * WIND.dx;
        g.dir = this.windSide;
        g.sprite.setAlpha(1);
        P.place(g);
        P.idle(o);
    }

    // One of the owner's clips with the dog: looped, or played through and then `then`, at once in
    // the same frame (never her idle between: she would stand there without the dog for a frame).
    ownerClip(name, then) {
        const o = this.owner;
        o.state = 'acting';
        this.world.people.anim(o, name, { loop: !then });
        if (then) o.sprite.once(`animationcomplete-people-${o.who}-${name}`, then);
    }

    // A tangerine on the carpet within its reach: it fetches it.
    offered(t) {
        const d = this.def, s = this.scene, g = this.dog;
        if (!g || !FREE.has(this.state) || t.route !== 'inside') return false;
        const r = this.range();
        if (Math.abs(t.img.y + 3 - d.y) > 6 || t.img.x < r.lo || t.img.x > r.hi) return false;
        this.fruit = s.loose.claim(t).setAngle(0);
        this.target = this.fruit.x;
        sfx.at(g.x, d.y).bark();
        this.go('fetch');
        return true;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, g = this.dog, P = this.world.people;
        if (!g || !nearby(s, d)) return;
        const speed = { walk: 40, fetch: 150, back: 130, wind: 120, lick: 150 }[this.state] ?? 0;
        if (speed) {
            if (this.state === 'back') this.target = p.x - (p.x > g.x ? 14 : -14);
            const r = this.range(), to = Phaser.Math.Clamp(this.target, r.lo, r.hi);
            const step = Math.sign(to - g.x) * Math.min(Math.abs(to - g.x), speed * dt);
            if (step) g.dir = step > 0 ? 1 : -1;
            g.x += step;
            P.anim(g, this.state === 'walk' ? 'walk' : 'run');
            const there = Math.abs(to - g.x) < 1;
            if (this.state === 'fetch' && there) {
                // In its mouth, and back to her.
                this.go('back');
            } else if (this.state === 'back') {
                this.fruit?.setPosition(g.x + g.dir * LEAD.mouth[0], d.y - LEAD.mouth[1]);
                if (there || Math.abs(p.x - g.x) < 22) this.drop();
            } else if (this.state === 'walk' && there) {
                this.go('sit', Phaser.Math.Between(1800, 3800));
            } else if (this.state === 'wind' && there) {
                this.wound();
            } else if (this.state === 'lick' && there) {
                this.go('lickwait');
            }
        } else if (this.state === 'lickwait') {
            this.lickWait(time);
        } else if (this.state === 'sit' || this.state === 'sat') {
            // (`sat`: sitting already, as their picture left it.)
            if (this.state === 'sit' && !P.anim(g, 'sit', { loop: false })) g.sprite.setFrame(g.meta.stand);
            if (time > this.at) {
                const apart = this.together;
                if (apart) this.apart();
                const r = this.range();
                this.target = Phaser.Math.Between(r.lo + 10, r.hi - 10);
                // (Out of the loops round her legs it trots off away from her, never back through
                // them; walking from the first frame it is its own.)
                if (apart) {
                    const side = this.windSide, from = this.owner.x + side * 40;
                    const end = side > 0 ? r.hi - 10 : r.lo + 10;
                    this.target = (side > 0 ? end > from : end < from) ? Phaser.Math.Between(Math.min(from, end), Math.max(from, end)) : end;
                }
                this.go('walk');
                if (apart) {
                    g.dir = Math.sign(this.target - g.x) || g.dir;
                    P.anim(g, 'walk');
                }
            }
        } else if (this.state === 'aside' && time > this.at) {
            this.go('sit', 1500);
        }
        P.place(g);
        // (She faces the dog; tossing the ball, her; round her legs, as their picture is.)
        const o = this.owner, face = this.tossDir || (this.together ? this.windSide : g.x < o.x ? -1 : 1);
        if (o.dir !== face) {
            o.dir = face;
            P.place(o);
        }
        this.drawLead(time);
        this.trip(p, time);
    }

    // The tangerine at her feet, hers again; three of them and its owner hands her the tennis ball.
    drop() {
        const s = this.scene, d = this.def;
        const img = this.fruit;
        this.fruit = null;
        if (img) {
            s.loose.make({ x: img.x, y: d.y - 3, route: 'inside' }, true);
            img.destroy();
        }
        this.fetches += 1;
        this.go('sit', 2500);
        if (this.fetches >= 3 && !this.world.save.keeps.includes(d.gives) && !this.tossDir) {
            const o = this.owner;
            this.world.pop(o.x, d.y - PLAYER.height - 6, 'heart', 1500);
            sfx.at(o.x, d.y).giggle();
            this.toss();
        }
    }

    // The tennis ball out of her pocket and tossed to her (TOSS): turned to her, her lead in her other
    // fist as always; the ball in her hand is the clip's until her hand opens, then the game's.
    toss() {
        const s = this.scene, o = this.owner, P = this.world.people, key = `people-${o.who}-toss`;
        this.tossDir = Math.sign(s.player.x - o.x) || o.dir;
        o.dir = this.tossDir;
        P.place(o);
        const open = (anim, frame) => {
            if (anim.key !== key || frame.index - 1 < TOSS.release) return;
            o.sprite.off('animationupdate', open);
            this.fly();
        };
        o.sprite.on('animationupdate', open);
        this.ownerClip('toss', () => {
            o.sprite.off('animationupdate', open);
            this.tossDir = 0;
            P.idle(o);
        });
    }

    // The ball from her hand to her chest, a lob over the corridor (behind the owner's fingers as it
    // leaves them, then in front of her); where it reaches her, it is hers.
    fly() {
        const s = this.scene, o = this.owner, p = s.player, d = this.def;
        const x0 = Math.round(o.x) + o.dir * TOSS.from[0], y0 = o.sprite.y - TOSS.from[1];
        const ball = s.add.image(x0, y0, 'things', 'tennis-ball').setDepth(s.DEPTH.props + 0.065);
        this.world.add([ball]);
        const [k, lo, hi] = TOSS.top, g = TOSS.g, dx = p.x - x0, ty = p.y - TOSS.chest;
        const top = Phaser.Math.Clamp(Math.abs(dx) * k, lo, hi), vy = -Math.sqrt(2 * g * top);
        const T = -vy / g + Math.sqrt(Math.max(0, 2 * (ty - (y0 - top)) / g)), vx = dx / T;
        // (On the scene's clock, frame by frame: a tween keeps a clock of its own.)
        const start = s.time.now;
        const fly = () => {
            const t = Math.min(T, (s.time.now - start) / 1000);
            ball.setPosition(Math.round(x0 + vx * t), Math.round(y0 + vy * t + g * t * t / 2));
            // (Out of the owner's fingers, it comes on in front of her: it reaches her, and its
            // sparkle is over her, the user, 2026-11-17.)
            if (Math.abs(ball.x - x0) > 6) ball.setDepth(p.depth + 0.01);
            if (t < T) return;
            s.events.off('update', fly);
            ball.destroy();
            this.world.giveKeep(d.gives, ball.x, ball.y);
        };
        s.events.on('update', fly);
    }

    // She tripped on its lead and lies there: it runs to her face and licks it (LICK), her
    // checkpoint waiting for it (`down.holds`). Not if her face is out of its lead's reach, nor
    // while it is busy (a tangerine in its mouth, round its owner's legs).
    lick() {
        const s = this.scene, p = s.player, g = this.dog;
        if (!g || !s.down || !FREE.has(this.state)) return;
        const face = p.flipX ? -1 : 1, spot = Math.round(p.x) + face * LICK.dog, r = this.range();
        if (spot < r.lo || spot > r.hi) return;
        let done;
        s.down.holds.push(new Promise(resolve => { done = resolve; }));
        this.licked = { face, done, giveUp: s.time.now + 4000 };
        this.target = spot;
        this.go('lick');
    }

    // At her face, standing, turned to her: their picture takes over when hers is at its frame
    // (her dazed loop's second, the picture's first: the butterflies where they were).
    lickWait(time) {
        const s = this.scene, p = s.player, g = this.dog, L = this.licked;
        g.dir = -L.face;
        g.sprite.anims.stop();
        g.sprite.setFrame(g.meta.stand);
        if (p.anims.currentAnim?.key === 'her-dazed-lie' && p.anims.currentFrame?.index === 2) {
            const gag = s.add.sprite(Math.round(p.x) + L.face * LICK.gag, p.y + s.herDropPx(), 'her-mishaps')
                .setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth);
            s.worldLayer.add(gag);
            p.setVisible(false);
            g.sprite.setAlpha(0);
            this.lickGag = gag;
            this.go('licking');
            s.gagEnd = () => {
                gag.destroy();
                this.lickGag = null;
                p.setVisible(true);
                g.sprite.setAlpha(1);
                this.go('sit', 1500);
            };
            gag.play('gag-dog-lick');
            gag.once('animationcomplete-gag-dog-lick', () => L.done());
        } else if (time > L.giveUp || !s.down) {
            L.done();
            this.go('sit', 1500);
        }
    }

    // The lead in the picture's own pixels: a line of its red-brown with its dark outline round it,
    // down from her fist to just over the carpet and up to the collar, or after her
    // cry round her feet and along the carpet.
    drawLead(time) {
        // (Round her legs it is in their picture.)
        if (this.together) {
            this.lead.clear();
            return;
        }
        const floor = this.def.y - 1, pts = this.curve(time);
        // Whole px, joined side by side (no diagonal gaps), then a dark px under each: 2 px thick (the
        // picture's 3, its outline on both sides, was too thick, the user).
        const core = new Map();
        let last = null;
        for (const q of pts) {
            const x = Math.floor(q.x), y = Math.round(q.y);
            if (last && last.x !== x && last.y !== y) core.set(`${x},${last.y}`, [x, last.y]);
            core.set(`${x},${y}`, [x, y]);
            last = { x, y };
        }
        // (Lying round her feet after her cry the dog is at her feet too: the lead under it then.
        // Licking her face, the dog is in her picture: over it, as always, when its owner is on that
        // side of her; from the other side it comes from under her, as it lay when she tripped.)
        const s = this.scene, gag = this.lickGag;
        const over = gag && Math.sign(this.owner.x - s.player.x) === this.licked.face;
        const g = this.lead.clear().setDepth(over ? gag.depth + 0.01 : s.DEPTH.props + (time < this.flatUntil ? 0.04 : 0.06));
        g.fillStyle(LEAD.edge, 1);
        for (const [x, y] of core.values()) {
            if (y + 1 <= floor && !core.has(`${x},${y + 1}`)) g.fillRect(x, y + 1, 1, 1);
        }
        g.fillStyle(LEAD.core, 1);
        for (const [x, y] of core.values()) g.fillRect(x, y, 1, 1);
    }

    // The lead where it lies on the carpet: crossed on her feet, she trips on it (a stagger, slowed
    // a moment); hopped, or in a lunge, it is nothing.
    trip(p, time) {
        const s = this.scene, d = this.def, m = this.sag();
        if (s.isLunging() && here(s, d) && Math.abs(p.x - this.dog.x) < 20 && FREE.has(this.state) && this.state !== 'aside') this.jumpAside(p);
        const side = Math.sign(p.x - m.x) || 1;
        // (Only crossing the line itself, from right beside it: a teleport or a fright's walk back
        // across it is no trip.)
        const crossed = this.side && side !== this.side && Math.abs(p.x - m.x) < 24;
        if (crossed && time >= this.flatUntil && here(s, d) && !s.isLunging() && p.y >= d.y - 6) {
            sfx.at(this.dog.x, d.y).bark();
            // (From behind her: she goes on the way she was going, forward.)
            s.scareContact(p.x - side * 10, 'lead');
            // (Down on her belly: it comes and licks her face.)
            this.lick();
        }
        this.side = side;
    }

    jumpAside(p) {
        const s = this.scene, g = this.dog, d = this.def;
        this.go('aside', 900);
        sfx.at(g.x, d.y).bark();
        const r = this.range(), to = Phaser.Math.Clamp(g.x + (g.x < p.x ? -1 : 1) * 40, r.lo, r.hi);
        s.tweens.add({ targets: g, x: to, duration: 300, ease: 'Quad.easeOut' });
    }
}

// The paper round (population: `haz_papers_5`): a steward with a stack of folded papers walks a
// cabin corridor and skims one along the carpet to each door. A paper sliding is a thing to hop:
// stepped on, she slips, and it shoots on from under her foot to its door. A moment after it
// stops there, the door opens a crack and a hand takes it in (the user, 2026-11-16: lying there
// it looked like a thing to pick up). At the end of the round he turns and walks back. Her cry:
// he stands aside a while. A tangerine thrown to him: he catches it and
// stands aside to eat it (spent). In a lunge she is through the papers.
export class Skimmer {
    static SPEED = 5.5 * M;     // a paper's slide, px/s (about 260)
    static BRAKE = Skimmer.SPEED * Skimmer.SPEED / M;   // stopping in the last half metre to its door
    static REACH = 9;           // px between its middle and hers when her foot is on it
    static OVER = 42;           // px up her feet clear the steward (a line's person's, `Queue`)
    static REACH_BODY = 8;      // px round the steward's middle, past half her body
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        // (His round is one corridor's: short of any door or wall across the deck, ShipScene `stopShort`.)
        const span = s.spanOn((def.x0 + def.x1) / 2, def.x0, def.x1, def.y, 10);
        this.def = def = { ...def, x0: span.lo, x1: span.hi };   // { x0, x1, y, v (m/s), who, doors: [x] }
        // (`inWay`: the steward stands in her way, in full colour: the user's play, 2026-11-29, of the stewardess of the
        // second round, "Remove the wash from her and make her an obstacle too"; of the first round's steward, "Both of
        // them".)
        // (`dy`: drawn that much higher, -1 a px lower: deck 5's, level with her, the user, 2026-12-03.)
        this.p = world.people.add({ id: def.id, who: def.who, x: def.x0, y: def.y, route: 'inside', face: 1, owned: true, inWay: true, dy: def.dy ?? 0 });
        this.x = def.x0;
        this.dir = 1;
        this.until = 0;
        this.papers = [];
        this.next = 0;              // the door whose paper is next
    }

    heard() {
        const s = this.scene, d = this.def;
        if (!this.p || !this.world.hears(this.x, d.y)) return;
        this.until = Math.max(this.until, s.time.now + CRY.startleMs);
        // (Turned to the wall, out of her way, as a line's people at her cry: the user, 2026-12-09.)
        this.criedUntil = this.until;
        this.world.pop(this.x, d.y - PLAYER.height - 6, 'alert', 1200);
        sfx.at(this.x, d.y).oh();
    }

    // A tangerine thrown to him: caught, and eaten standing aside.
    offered(t) {
        const s = this.scene, d = this.def, p = this.p;
        if (!p || !t.thrown || this.flicking || !s.loose.near(t, this.x, d.y, 14, 50)) return false;
        const img = s.loose.claim(t).setDepth(p.sprite.depth + 0.01);
        this.until = s.time.now + 8000;
        this.eating = true;
        sfx.at(this.x, d.y).take();
        this.world.people.eat(p, img, () => { this.eating = false; });
        return true;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.p;
        if (!p || !nearby(s, d)) return;
        // (As the people of a line, `Queue` in src/world/hazards.js: with a load near, the steward stands aside, back
        // turned, and is out of its way; and never walks into her standing in the way: a wait there.)
        const on = s.route === 'inside' && s.mode === 'play' && Math.abs(her.y - d.y) < 60;
        if (!on || s.viewing) this.graceUntil = time + 1000;
        this.aside = on && ((!!this.world.carry && Math.abs(her.x - this.x) < 62) || time < (this.criedUntil ?? 0));
        const ahead = (her.x - this.x) * this.dir;
        if (this.aside || (on && ahead > 0 && ahead < 40 && Math.abs(her.body.velocity.x) < 20 && her.y > d.y - Skimmer.OVER))
            this.until = Math.max(this.until, time + 250);
        if (time >= this.until && !this.flicking) {
            this.x += this.dir * d.v * M * dt;
            if (this.x >= d.x1) { this.x = d.x1; this.dir = -1; this.until = time + 1200; this.next = 0; }
            else if (this.x <= d.x0) { this.x = d.x0; this.dir = 1; this.until = time + 1200; this.next = 0; }
            // A door's paper is sent from five metres short of it (the user: from further away), both
            // ways: going back he skims them to the doors behind him (the user: a constant obstacle).
            const doors = realDoors(s, d);
            const ahead = this.dir > 0 ? doors.filter(x => x - 5 * M >= d.x0) : doors.filter(x => x + 5 * M <= d.x1).reverse();
            const door = ahead[this.next];
            if (door !== undefined && (this.x - (door - this.dir * 5 * M)) * this.dir >= 0) this.flick(door);
        }
        if (!this.flicking && !this.eating) {
            if (time < this.until) {
                p.sprite.anims.stop();
                p.sprite.setFrame(this.aside ? p.meta.back ?? p.meta.stand : p.meta.stand);
            } else P.anim(p, 'walk');
        }
        p.x = this.x;
        p.dir = this.dir;
        P.place(p);
        // (Eating a tangerine thrown to them they are out of her way, as the porter is with his: the user, 2026-11-29,
        // "when they eat, they become passable".)
        p.blocking = !this.aside && !this.eating;
        this.block(time, her, time >= this.until && !this.flicking && !this.eating);
        this.slide(dt, her);
    }

    // In her way, as a passenger of a line is (`Queue.hold`): over the steward's head she is clear; run into, she
    // bounces off (10f) and it is her checkpoint; else she is held at the steward's side.
    block(time, her, walking) {
        const s = this.scene, d = this.def, p = this.p;
        if (!p.blocking || s.route !== 'inside' || s.mode !== 'play' || s.endThrow) return;
        const dx = her.x - this.x, reach = PLAYER.bodyWidth / 2 + Skimmer.REACH_BODY;
        if (Math.abs(dx) >= reach || her.y <= d.y - Skimmer.OVER || Math.abs(her.y - d.y) >= 60) return;
        // (In her dash she is through: he turns to the wall a while, as at her cry; the user, 2026-12-09.)
        if (s.lungeSafe()) {
            if (time >= (this.criedUntil ?? 0)) sfx.at(this.x, d.y).oh();
            this.criedUntil = Math.max(this.criedUntil ?? 0, time + CRY.startleMs);
            this.until = Math.max(this.until, this.criedUntil);
            return;
        }
        if (time > (this.graceUntil ?? 0) && her.body.velocity.x * -dx > 0 && Math.abs(her.body.velocity.x) > 20 && time > (this.bouncedAt ?? 0)) {
            this.bouncedAt = time + 1500;
            if (s.scareContact(this.x, 'carrier', { vx: walking ? this.dir * d.v * M : 0, dir: this.dir })) return;
        }
        const side = dx === 0 ? (her.flipX ? 1 : -1) : Math.sign(dx);
        const to = this.x + side * reach;
        her.body.x += to - her.x;
        her.x = to;
        if (her.body.velocity.x * side < 0) her.body.velocity.x = 0;
    }

    // He bends and sends one along the carpet to the door.
    flick(door) {
        const s = this.scene, d = this.def, p = this.p;
        this.next += 1;
        this.flicking = true;
        this.world.people.play(p, 'flick').then(() => { this.flicking = false; });
        s.time.delayedCall(220, () => {
            // (The paper the user picked of two generated, `assets/source/things/paper-sliding.png`;
            // its curled edge trailing, as in the first picture of her clips with it.)
            const dir = Math.sign(door - (this.x + this.dir * 10)) || 1;
            const img = s.add.image(this.x + this.dir * 10, d.y, 'things', 'paper-sliding').setOrigin(0.5, 1)
                .setFlipX(dir < 0).setDepth(s.DEPTH.props + 0.02);
            this.world.add([img]);
            sfx.at(this.x, d.y).paperSlide();
            this.papers.push({ img, v: Skimmer.SPEED, door, dir });
        });
    }

    // The papers on the carpet: sliding to their doors, where a hand takes each in.
    slide(dt, her) {
        const s = this.scene, d = this.def;
        for (const q of this.papers) {
            // Lying at its door until it is taken in, it is as slippery: stepped on, she slips (once).
            if (q.done) {
                if (!q.hit && !q.taking && this.under(q, her)) {
                    q.hit = true;
                    if (this.world.carry) this.world.carryBox.spill(q.img.x, false, 'papers', { vx: 0, lying: true });
                    else s.scareContact(q.img.x, 'papers', { vx: 0, lying: true, ride: this.onHer(q) });
                }
                continue;
            }
            const left = Math.abs(q.door - q.img.x);
            if (left < 0.5) {
                q.done = true;
                q.v = 0;
                q.img.x = q.door;
                s.time.delayedCall(2000, () => this.takeIn(q));
                continue;
            }
            // At a steady speed right to her foot (the user, 2026-11-17: slowing as it reached her,
            // her fall did not convince), braking only in its last half metre to its door.
            q.v = Math.min(Skimmer.SPEED, Math.sqrt(2 * Skimmer.BRAKE * left));
            q.img.x += q.dir * Math.min(Math.max(q.v, 20) * dt, left);
            // Under her foot as it slides: she slips (once); with a tangerine on her (no gag) it
            // goes on to its door.
            if (!q.hit && this.under(q, her)) {
                q.hit = true;
                // (From where it came: its middle may be a step past hers by the frame it is seen.)
                const from = q.img.x - q.dir * 20;
                if (this.world.carry) this.world.carryBox.spill(from, false, 'papers', { vx: q.dir * q.v });
                else s.scareContact(from, 'papers', { vx: q.dir * q.v, ride: this.onHer(q) });
            }
        }
    }

    // Her foot on a paper (not in a lunge: she is through them): its middle within a few px of
    // hers, where her clip's first picture has it (a foot on its near half).
    // (Only on its own deck: a jump on deck 4 under a sheet came within `here`'s 100 px and tripped her there, 144 px
    // under it; found with M1, plan-the-rest §7f, the user, 2026-12-02: "Yes to both". Her feet are never under its
    // floor on its deck, as the tag kids and the gallery's painting.)
    under(q, her) {
        const s = this.scene, d = this.def;
        return here(s, d) && !s.isLunging() && Math.abs(her.x - q.img.x) < Skimmer.REACH && her.y > d.y - 4 && her.y <= d.y + 4;
    }

    // The paper that hit her is the one in her gag (4a, 4b): her clip is set down by where it is
    // (`x`), and the world's own taken away (the ship scene's `fallGag` calls `hide`).
    onHer(q) {
        return {
            x: q.img.x,
            hide: () => {
                q.gone = true;
                q.img.destroy();
                this.papers = this.papers.filter(o => o !== q);
            },
        };
    }

    // A paper at its door taken in (`world.handPulls`: a hand pulls it in under the door, the user's NH, 2026-12-11).
    takeIn(q) {
        const s = this.scene, d = this.def;
        if (q.gone) return;
        this.world.handPulls(q.door, d.y, [q.img]);
        q.taking = true;
        s.time.delayedCall(560, () => { this.papers = this.papers.filter(o => o !== q); });
    }
}


// The breakfast round (population: `haz_breakfast_5`; the user, 2026-11-16: the stewardess with a
// tray given a purpose, an obstacle): a room-service stewardess takes breakfast door to door. Her
// trolley parked a step short of a door, she takes a breakfast tray from it and carries it to the
// door in both hands (her `carry` walk; the tray is a picture of its own, `breakfast-tray`), knocks,
// and a hand takes the tray in; she walks back empty-handed and wheels the trolley on to the next
// door (and at the last, back again). Only doors that are drawn (`realDoors`). The trolley is a low
// thing to hop; walked into with a tray, she drops it with a crash (a fright). Her cry: she stops and
// stands aside a while. A tangerine thrown to her: she catches it and puts it on the next tray, in
// with the breakfast (spent). In a lunge she is spun round.
export class Breakfast {
    // What is the round's own (the steward on his rounds is the same round with his own, `Rounds` below): the cart's
    // picture; the load carried to a door; where the hands hold the load in each frame of the `carry` walk (TRAY_HANDS);
    // the walker's middle from the cart's (HANDLE); the trolley's park a step short of a door; the pace; what of the
    // cart is solid, as its picture is (`TROLLEY`), each box { w, h, dx: px of its middle toward the cart's front,
    // up: px of its foot over the floor }.
    static KIT = {
        cart: 'service-cart', load: 'thing:breakfast-tray', hands: TRAY_HANDS, handle: HANDLE, park: 46,
        speed: 0.8 * M,
        solids: [{ w: TROLLEY.w, h: TROLLEY.h, dx: 0, up: 0 }, { w: TROLLEY.dome[0], h: TROLLEY.dome[1], dx: TROLLEY.dome[2], up: TROLLEY.h }],
    };

    constructor(world, def) {
        const s = world.scene, D = s.DEPTH, K = this.kit = this.constructor.KIT;
        this.world = world;
        this.scene = s;
        this.def = def;             // { doors: [x], y, who }
        this.i = 0;                 // the door she is at, or going to
        this.dir = 1;
        this.p = world.people.add({ id: def.id, who: def.who, x: def.doors[0] - 80, y: def.y, route: 'inside', face: 1, owned: true, inWay: true, dy: def.dy ?? 0 });
        if (this.p && def.washBy !== undefined) this.p.washBy = def.washBy;       // (a line's own, `Queue`)
        this.cartX = def.doors[0] - K.park;
        this.x = this.cartX - K.handle;
        // (Under her, a hair below her depth: her hands are on its handle.)
        this.cartDepth = D.props + 0.04;
        this.cart = world.image(this.cartX, def.y, K.cart).setOrigin(0.5, 1).setDepth(this.cartDepth);
        this.tray = world.image(0, 0, K.load).setOrigin(0.5, 1).setVisible(false);
        world.add([this.cart, this.tray]);
        // (A low thing to hop: solid, as the other carts on the decks are, by its shape: `TROLLEY`.)
        // (In a lunge she is past it, as past her: the user, 2026-11-16. Stood aside for a load, `aside`, she is past it
        // too: the steward on his rounds.)
        this.boxes = K.solids.map((b, k) => {
            const zone = s.add.zone(this.cartX + b.dx, def.y - b.up, b.w, b.h).setOrigin(0.5, 1);
            s.physics.add.existing(zone, true);
            world.solids.push({ id: `${def.id}_cart${k || ''}`, route: 'inside', zone, items: k ? [] : [this.cart], through: true,
                open: () => !!this.aside });
            return { ...b, zone };
        });
        this.state = 'push';
        this.until = 0;
        this.holding = false;
        this.d = { x: def.doors[0], y: def.y };
    }

    // (Only those she can wheel the trolley to from the first without a door across the deck: a
    // service cart does not go through one, ShipScene `stopShort`.)
    doors() {
        const s = this.scene, d = this.def;
        return (this.reach ??= realDoors(s, d).filter(x => s.stopShort(d.doors[0], x, d.y, 30) === x));
    }

    // Where the trolley stands for a door: a step short of it on the side she comes from.
    park() {
        return this.doors()[this.i] - this.dir * this.kit.park;
    }

    heard() {
        const s = this.scene, d = this.def;
        if (!this.p || !this.world.hears(this.x, d.y)) return;
        this.until = Math.max(this.until, s.time.now + CRY.startleMs);
        this.world.pop(this.x, d.y - PLAYER.height - 6, 'alert', 1200);
        sfx.at(this.x, d.y).oh();
    }

    // A tangerine thrown to her: caught, and onto the next tray, in with the breakfast.
    offered(t) {
        const s = this.scene, d = this.def;
        if (!this.p || !t.thrown || this.fruit || !s.loose.near(t, this.x, d.y, 14, 50)) return false;
        this.fruit = s.loose.claim(t).setAngle(0);
        sfx.at(this.x, d.y).take();
        return true;
    }

    walkTo(to, speed, dt) {
        const step = Math.sign(to - this.x) * Math.min(Math.abs(to - this.x), speed * dt);
        this.x += step;
        return step;
    }

    update(dt, time) {
        const s = this.scene, her = s.player, d = this.def, P = this.world.people, p = this.p;
        const doors = this.doors();
        if (!p || !doors.length || !nearby(s, this.d)) return;
        const door = doors[this.i], speed = this.kit.speed, K = this.kit;
        let moving = 0;
        if (time >= this.until) {
            if (this.state === 'push') {
                // Wheeling the trolley on to the next door, she behind it.
                const to = this.park(), step = Math.sign(to - this.cartX) * Math.min(Math.abs(to - this.cartX), speed * dt);
                this.cartX += step;
                this.x = this.cartX - this.dir * K.handle;
                moving = step;
                if (!step) {
                    // A tray from the trolley.
                    this.state = 'carry';
                    this.holding = true;
                    sfx.at(this.cartX, d.y).take();
                }
            } else if (this.state === 'carry') {
                // (Where her tray's end comes to the door's gap, the hand pulling it away from her: coming from aft, the tray's
                // forward end at the frame's inner edge; from forward, all of it short of the gap. `world.handPulls`, the
                // user's NH, 2026-12-11; she had stood 14 px short of the door either way, and from forward the tray was
                // pulled back toward her.)
                const reach = K.hands[0][0] + this.tray.width / 2, gap = door - HANDOVER.frame;
                moving = this.walkTo(this.dir < 0 ? gap + reach : gap - 1 - reach, speed, dt);
                if (!moving) this.serve(door);
            } else if (this.state === 'return') {
                moving = this.walkTo(this.cartX - this.dir * K.handle, speed, dt);
                if (!moving) {
                    // On to the next door; past the last, back the other way.
                    if (this.i + this.dir < 0 || this.i + this.dir >= doors.length) this.dir = -this.dir;
                    this.i = Phaser.Math.Clamp(this.i + this.dir, 0, doors.length - 1);
                    this.state = 'push';
                }
            }
        }
        p.x = this.x;
        p.dir = moving ? Math.sign(moving) : this.dir;
        // (Bumped from behind, she turns round to see.)
        if (time < (this.turnUntil ?? 0)) p.dir = this.turnTo;
        // (Wheeling her trolley, her hands on its handle, `push`: stopped, she holds its first frame.)
        const clip = this.holding ? 'carry' : this.state === 'push' && p.meta.anims.push ? 'push' : 'walk';
        if (moving) P.anim(p, clip);
        else if (clip !== 'walk') {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.anims[clip][0]);
        } else if (p.state !== 'acting') P.idle(p);
        // (Turned round to her, she stands, her hands down: in the push's first frame her arms were out at nothing, the
        // user, 2026-12-11, of the steward on his rounds: "That looks wrong"; "apply the same fix to the breakfast lady".)
        if (time < (this.turnUntil ?? 0) && !moving) {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.stand);
        }
        P.place(p);
        this.cart.setX(this.cartX).setFlipX(this.dir < 0);
        for (const b of this.boxes) {
            b.zone.x = this.cartX + (this.dir < 0 ? -1 : 1) * b.dx;
            b.zone.body.updateFromGameObject();
        }
        this.holdTray(p);
        this.bump(her, time);
        this.trolleyHit(her, time, this.state === 'push' ? moving : 0, dt);
    }

    // Her trolley met (the user, 2026-11-17: most of the round she wheels it): she runs into it,
    // wheeled or parked, or it is wheeled into her, on the floor by it (over it in a jump, or on it,
    // nothing). The stewardess stops a while; the trip is drawn under the world's own trolley
    // (`ride.hide()` raises it over her), set down by its middle.
    trolleyHit(her, time, step, dt) {
        const s = this.scene, d = this.def;
        if (!here(s, d) || time < (this.bumpedAt ?? 0) + 2500) return;
        if (her.y < d.y - 6 || her.y - PLAYER.bodyHeight >= d.y) return;
        const dx = her.x - this.cartX, side = Math.sign(dx) || 1;
        // (Against its solid's side: the cart's first box, its half width and its offset toward the front.)
        const box = this.kit.solids[0];
        if (Math.abs(dx) > box.w / 2 + Math.abs(box.dx) + PLAYER.bodyWidth / 2 + 2) return;
        const b = her.body, pressing = side < 0 ? b.touching.right || b.blocked.right : b.touching.left || b.blocked.left;
        const herInto = pressing || b.velocity.x * -side > 20, cartInto = step && Math.sign(step) === side;
        if (!herInto && !cartInto) return;
        this.bumpedAt = time;
        this.until = time + 1500;
        // (Someone just past it, where a trip over it would land: the stewardess behind it as she
        // wheels it, or at the door it is parked by.)
        const crowded = (this.x - this.cartX) * -side > 0 && Math.abs(this.x - this.cartX) < 90;
        s.scareContact(this.cartX, 'trolley', { vx: cartInto ? step / dt : 0, dir: this.dir, crowded, ride: {
            x: this.cartX, y: d.y, hide: () => this.cartOver(true), show: () => this.cartOver(false) } });
    }

    // The tray in her hands, at their height in each frame of her carry (TRAY_HANDS), in front of
    // her; a tangerine she caught on it.
    holdTray(p) {
        const show = this.holding && !this.giving;
        this.tray.setVisible(show);
        if (!show) {
            if (this.fruit && !this.giving) this.fruit.setPosition(this.cartX + 4, this.def.y - this.cart.height - 3).setDepth(this.cart.depth + 0.01);
            return;
        }
        const i = p.sprite.anims.isPlaying ? (p.sprite.anims.currentFrame?.index ?? 1) - 1 : 0;
        const H = this.kit.hands, [hx, hy] = H[i] ?? H[0];
        this.tray.setPosition(p.x + p.dir * hx, p.y - (p.dy ?? 0) - hy).setFlipX(p.dir < 0).setDepth(p.sprite.depth + 0.01);
        this.fruit?.setPosition(this.tray.x + p.dir * 9, this.tray.y - 3).setDepth(this.tray.depth + 0.01);
    }

    // At the door: a knock, a hand takes the tray in (and the tangerine on it), and back.
    serve(door) {
        const s = this.scene, d = this.def;
        this.state = 'serving';
        sfx.at(door, d.y).knock();
        s.time.delayedCall(170, () => sfx.at(door, d.y).knock());
        s.time.delayedCall(550, () => {
            // (Knocked out of her hands while she knocked: nothing to hand over.)
            if (this.state !== 'serving' || !this.holding) return;
            // (The tray handed over: a copy, taken from her hands where they hold it, her hands held out until it is gone,
            // `giving`.)
            const given = this.world.image(this.tray.x, this.tray.y, this.kit.load).setOrigin(0.5, 1)
                .setFlipX(this.tray.flipX).setDepth(this.tray.depth);
            this.world.add([given]);
            const fruit = this.fruit;
            this.fruit = null;
            this.giving = true;
            // (A hand pulls it in by its end, past the door frame: `world.handPulls`, the user's NH, 2026-12-11.)
            this.world.handPulls(door, d.y, [given, fruit].filter(Boolean), () => {
                this.state = 'return';
                this.until = s.time.now + 300;
            }, () => {
                this.holding = false;
                this.giving = false;
            });
        });
    }

    // Walked into: with a tray in her hands she drops it with a crash; a fright either way (with a
    // tray of her own, a spill).
    bump(her, time) {
        const s = this.scene, d = this.def;
        if (!here(s, d) || time < (this.bumpedAt ?? 0) + 2500) return;
        // (A tray in her hands meets her first: on its side, from its front edge, TRAY_HANDS' reach
        // and half the tray, 34 px ahead of her middle; else her body's edge, 13 px.)
        const ahead = (her.x - this.x) * (this.p?.dir ?? 1) > 0, carrying = this.holding && !this.giving;
        const reach = carrying && ahead ? PLAYER.bodyWidth / 2 + this.kit.hands[0][0] + this.tray.width / 2 + 6 : PLAYER.bodyWidth / 2 + 13;
        if (Math.abs(her.x - this.x) > reach || her.y <= d.y - 40 || her.y - PLAYER.bodyHeight >= d.y) return;
        this.bumpedAt = time;
        if (s.isLunging()) {
            // Spun round, and on again.
            s.time.addEvent({ delay: 90, repeat: 7, callback: () => this.p.sprite.setFlipX(!this.p.sprite.flipX) });
            sfx.at(this.x, d.y).oh();
            return;
        }
        // (With a tray in her hands, her gag with it: 10a, 10b, `GAGS` trayFront, trayBack.)
        const tray = this.holding && !this.giving;
        if (tray) {
            this.dropLoad();
            this.holding = false;
            this.state = 'return';
        }
        this.until = time + 1500;
        // (Her hands empty: she herself, 10f; with her back to her, she turns round.)
        if (!tray && (her.x - this.x) * (this.p?.dir ?? 1) < 0) {
            this.turnTo = Math.sign(her.x - this.x);
            this.turnUntil = time + 1500;
        }
        const name = this.hitName(tray);
        if (this.world.carry) this.world.carryBox.spill(this.x, false, name, { dir: this.p?.dir ?? 0 });
        else s.scareContact(this.x, name, { dir: this.p?.dir ?? 0, ride: { tray, y: d.y } });
    }

    // Which hit she takes from her (`MISHAPS`): with a tray in her hands, the tray's (10a, 10b); else herself (10f).
    hitName(tray) {
        return tray ? 'breakfast' : 'stewardess';
    }

    // Down the tray goes with a crash, and she goes back for another.
    dropLoad() {
        const s = this.scene, d = this.def;
        sfx.at(this.x, d.y).crash();
        const dropped = this.world.image(this.tray.x, this.tray.y, this.kit.load).setOrigin(0.5, 1).setDepth(this.tray.depth).setFlipX(this.tray.flipX);
        this.world.add([dropped]);
        // (Flat onto the carpet: turned on the way down, level as it lands, never into the floor.)
        s.tweens.add({ targets: dropped, angle: { from: 0, to: this.p.dir * 25 }, duration: 130, yoyo: true });
        s.tweens.add({ targets: dropped, y: d.y, duration: 260, ease: 'Quad.easeIn',
            onComplete: () => s.tweens.add({ targets: dropped, alpha: 0, delay: 1500, duration: 400, onComplete: () => dropped.destroy() }) });
        return dropped;
    }

    // The cart over her while her trip under it plays (`ride.hide()`), and back.
    cartOver(over) {
        this.cart.setDepth(over ? this.scene.player.depth + 0.02 : this.cartDepth);
    }
}

// The steward on his rounds (population: `ROUNDS`, `haz_steward_rounds`; made again, the user, 2026-12-11: "generate the
// steward and their cart from scratch. The mechanic should be similar" to the breakfast round): a housekeeping cabin
// steward wheels his cart door to door along deck 8's midships hallway, takes the towel stack (a towel swan on it) off
// its top shelf and carries it to the door in both hands, where the hand pulls it in (`world.handPulls`); back to his
// cart, a fresh stack on its top, on to the next, at the last back again. His cart is low and hopped as the trolley is
// (its trips, 10c to 10e); run into, the towels flop to the carpet and she bounces off him (10f, `carrier`), with them
// or without, and he goes back for a fresh stack. Her cry: he stops a while. In her dash she is through him and his
// cart; a lunge spins him round. A tangerine thrown to him: onto the next stack, in with the towels (spent).
// (His picture: assets/source/people/rounds-raw/README.md; it was a code-drawn dark doorway and a block across the
// hallway until then, the user's play: "I think he's utterly broken".)
// Where his hands hold the stack in each frame of his `carry`: its middle px ahead of his, its foot px over his feet,
// found by the stack's own picture in each frame (rounds-raw/cut.py); his carry drawn `SINK` px lower than its lowest
// row (the user: "Move his carry ground level 1px down"), the stack with it.
const ROUNDS_SINK = 1;
const STACK_HANDS = [30, 29, 29, 29, 28, 29, 30, 30].map(up => [16.5, up - ROUNDS_SINK]);
// The stack on the cart's top shelf: its middle px toward the cart's front from the cart's, its foot px over the floor.
const STACK_ON_CART = [4, 28];
// Where a tangerine lies on a stack: on the top towel by the swan's tail, px toward the front from the stack's middle,
// px over its foot (its picture hangs at 0.6 of its 10 px: its bottom row on the top towel).
const STACK_FRUIT = [7, 14];
// How fast a tangerine on a dropped stack rolls free, px/s forward (it falls with the stack, then rolls a little way).
const ROUNDS_ROLL = 70;
export class Rounds extends Breakfast {
    static KIT = {
        cart: 'thing:housekeeping-cart', load: 'thing:towel-stack-swan', hands: STACK_HANDS,
        // (His middle 29.5 px behind the cart's, his hands on its handle's top in every frame of `push`: the clip was
        // made with the cart there.)
        handle: 29.5, park: 56, speed: 0.83 * M,
        // (The cart's shelves, 30 x 28, its handle's post left out; on its top, the stack's towels and the swan.)
        solids: [{ w: 30, h: 28, dx: 1.5, up: 0 }, { w: 23, h: 10, dx: 4, up: 28, stack: true }, { w: 15, h: 13, dx: 2.5, up: 38, stack: true }],
    };

    constructor(world, def) {
        super(world, def);
        // (On the cart from the start: through the intro, before its first update, it hung at the world's corner, a speck in the sky.)
        const f = this.dir < 0 ? -1 : 1;
        this.onCart = world.image(this.cartX + f * STACK_ON_CART[0], def.y - STACK_ON_CART[1], this.kit.load).setOrigin(0.5, 1).setDepth(this.cartDepth + 0.005);
        world.add([this.onCart]);
    }

    // Her "Excuse me!" (her cry with a load): he stands aside for its while, as for a load near (`aside`); her cry with
    // her hands free stops him, as the breakfast round's.
    heard() {
        super.heard();
        if (this.p && this.world.carry && this.world.hears(this.x, this.def.y)) this.criedUntil = this.until;
    }

    update(dt, time) {
        const p = this.p, d = this.def, K = this.kit, s = this.scene, her = s.player;
        if (!p) return;
        // (A load in her hands within 62 px of him or his cart, or her "Excuse me!": he stops and stands aside, his back
        // to us while his hands are free (with the stack he holds it, still), washed as the place's props, and he and his
        // cart are passable; on again once she is past. His cart is higher than her hop with a load, and her dash is not
        // hers with one: the user, 2026-12-11, "I cannot pass the steward ... when I carry the flowers"; "Both", as the
        // paper rounds' stewards, docs/people-rules.md 21.)
        const on = s.route === 'inside' && s.mode === 'play' && Math.abs(her.y - d.y) < 60;
        const near = !!this.world.carry && Math.min(Math.abs(her.x - this.x), Math.abs(her.x - this.cartX)) < 62;
        this.aside = on && (near || time < (this.criedUntil ?? 0));
        if (this.aside) this.until = Math.max(this.until, time + 250);
        // (Turned back at the last door, he walks round his cart's front to its other end, `turn`, before he wheels it the
        // other way: the breakfast round has him there at once, 41 px in a frame.)
        let step = 0;
        if (this.state === 'turn' && time >= this.until && nearby(this.scene, this.d)) {
            step = this.walkTo(this.cartX - this.dir * K.handle, K.speed, dt);
            if (!step) this.state = 'push';
        }
        const was = this.state, dir = this.dir;
        super.update(dt, time);
        if (was === 'return' && this.state === 'push' && this.dir !== dir) this.state = 'turn';
        if (this.state === 'turn' && step) {
            p.dir = Math.sign(step);
            this.world.people.anim(p, 'walk');
            this.world.people.place(p);
        }
        // (A stack on the top shelf while he wheels it; taken off at the door's park, a fresh one when he is back.)
        const stacked = this.state === 'push';
        const f = this.dir < 0 ? -1 : 1;
        this.onCart.setVisible(stacked && this.cart.visible).setPosition(this.cartX + f * STACK_ON_CART[0], d.y - STACK_ON_CART[1]).setFlipX(f < 0);
        for (const b of this.boxes) if (b.stack) b.zone.body.enable = stacked;
        // (Stood aside: turned to the wall, his hands free; not while he hands a stack over at a door.)
        if (this.aside && !this.holding && this.state !== 'serving') {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.back ?? p.meta.stand);
            this.world.people.place(p);
        }
        p.blocking = !this.aside;
        // (His carry 1 px lower.)
        p.sprite.y = d.y - (p.dy ?? 0) + (this.holding ? ROUNDS_SINK : 0);
        // (One on the bare shelf onto the fresh stack as it comes, unless a caught one is there already: it stays on the
        // shelf, under it, until the next.)
        if (this.shelfFruit && stacked && !this.fruit) {
            this.fruit = this.shelfFruit;
            this.shelfFruit = null;
        }
        this.shelfFruit?.setPosition(this.cartX + f * STACK_ON_CART[0], d.y - STACK_ON_CART[1] - 4).setDepth(this.cart.depth + 0.001)
            .setVisible(!stacked);
        if (this.fruit && !this.giving) {
            const on = this.holding ? this.tray : this.onCart;
            this.fruit.setPosition(on.x + f * STACK_FRUIT[0], on.y - STACK_FRUIT[1]).setDepth(on.depth + 0.001);
        }
    }

    hitName() {
        return 'carrier';
    }

    // (Stood aside for her load, neither he nor his cart is met.)
    bump(her, time) {
        if (!this.aside) super.bump(her, time);
    }

    trolleyHit(her, time, step, dt) {
        if (!this.aside) super.trolleyHit(her, time, step, dt);
    }

    // A tangerine thrown to him goes onto a stack, so only while there is one to lay it on: in his hands (not yet in the
    // door's hand) or on his cart's top shelf. Without one (walking back, turning round, the stack in the door) it rolls
    // on by, hers to pick up. (It had been caught with no stack and hung in the air over the empty shelf: the user's
    // play, 2026-12-11.)
    offered(t) {
        // (One come down on the bare top shelf rides there, `shelfFruit`, until the fresh stack is on: its own, it would
        // have hung in the air as the cart was wheeled on.)
        const s = this.scene, top = this.def.y - STACK_ON_CART[1];
        if (t.resting && !this.onCart.visible && !this.shelfFruit && Math.abs(t.img.x - this.cartX) < 15 && Math.abs(t.img.y + 4 - top) < 3) {
            this.shelfFruit = s.loose.claim(t);
            return true;
        }
        const stack = this.holding ? !this.giving : this.state === 'push' && this.onCart.visible;
        return stack ? super.offered(t) : false;
    }

    // The towels flop to the carpet, soft, no crash; a tangerine on them falls with them and rolls free a little forward,
    // loose, hers to pick up (the user, 2026-12-11: "when the towel stack falls, the tangerine should fall with it and roll
    // free a little bit forward, becoming pickable"). On the carpet they are behind him and her as they cross them (a heap
    // that lands on the floor is behind whoever crosses it): drawn at the tray's depth, over him, they covered him as he
    // walked back to his cart (the user: "When he's moving around his cart, he should obscure the cart").
    dropLoad() {
        const s = this.scene, d = this.def;
        const dropped = this.world.image(this.tray.x, this.tray.y, this.kit.load).setOrigin(0.5, 1).setDepth(this.tray.depth).setFlipX(this.tray.flipX);
        this.world.add([dropped]);
        s.time.delayedCall(280, () => dropped.active && dropped.setDepth(this.cartDepth + 0.006));
        if (this.fruit) {
            const { x, y } = this.fruit;
            this.fruit.destroy();
            this.fruit = null;
            const t = s.loose.throw(x, y, this.p.dir * ROUNDS_ROLL, 0, false);
            t.thrown = false;       // (his own no more: not caught again by him or anyone answering a throw)
        }
        s.tweens.add({ targets: dropped, angle: { from: 0, to: this.p.dir * 12 }, duration: 140, yoyo: true });
        s.tweens.add({ targets: dropped, y: d.y, duration: 280, ease: 'Quad.easeIn', onComplete: () => {
            sfx.at(dropped.x, d.y).towelFlump();
            s.tweens.add({ targets: dropped, alpha: 0, delay: 1500, duration: 400, onComplete: () => dropped.destroy() });
        } });
        return dropped;
    }

    cartOver(over) {
        super.cartOver(over);
        this.onCart.setDepth(this.cart.depth + 0.005);
    }
}

// A look-out (population: `LOOKOUTS`; plan-the-rest §5 3.1, docs/plan-three-uses.md §4.3): standing
// still half a second on its spot eases the camera from her to the view, and opens the decks the view
// is of (`world.lookOpen`, read by the ship scene's cut-away); it holds while she is still and comes
// back when she moves. Nothing is counted. The camera's way is one number, `k` (0 her, 1 the view),
// and everything a smooth function of it, as the intro's.
export const LOOK = { still: 0.5, out: 1.8, back: 0.7, open: 0.25, close: 0.5 };    // (still: 2 s in the plan; 0.5, the user, 2026-11-23)
export class Lookout {
    constructor(world, def) {
        this.world = world;
        this.scene = world.scene;
        this.def = def;
        this.still = 0;
        this.k = 0;
        this.drop = 0;
        this.from = null;
        this.shown = {};
    }

    reset() {
        this.k = 0;
        this.still = 0;
        this.drop = 0;
        this.from = null;
        for (const deck of [...this.def.open, ...(this.def.drop?.decks ?? [])]) delete this.world.lookOpen?.[deck];
        if (this.def.frame) this.unzoom();
    }

    // (A zoomed look-out gives the camera back as it found it: play's zoom, its bounds.)
    unzoom() {
        const cam = this.scene.cameras.main;
        this.world.lookFar = 0;
        cam.setZoom(VIEW.zoom);
        cam.setBounds(...this.bounds);
    }

    // Where a zoomed look-out's frame stands: its x from and to, the waterline at 77% down it (as the outside view, the
    // ship low, the sky over it).
    framed() {
        const s = this.scene, [x0, x1] = this.def.frame, zoom = s.cameras.main.width / (x1 - x0);
        const h = s.cameras.main.height / zoom;
        return { x: (x0 + x1) / 2, y: s.waterY - h * 0.27, zoom };
    }

    onFloor() {
        const b = this.scene.player.body;
        return b.blocked.down || b.touching.down;
    }

    // She is on the spot, on her feet, in play, not moving and not about to.
    standing() {
        const s = this.scene, p = s.player, d = this.def;
        return s.route === 'inside' && s.mode === 'play' && !s.viewing && !s.intro
            && Math.abs(p.x - d.x) <= d.reach && Math.abs(p.y - d.y) < 4 && this.onFloor() && Math.abs(p.body.velocity.x) < 1;
    }

    // In the air from the spot or over the drop, on her way down to the deck under it.
    airborne() {
        const s = this.scene, p = s.player, d = this.def, D = d.drop;
        if (!D || s.route !== 'inside' || this.onFloor()) return false;
        return p.x >= d.x - d.reach && p.x <= D.x1 && p.y < D.floor - 2 && p.y > d.y - 150;
    }

    // (The camera is the look-out's while it is away from her: the follow's deadzone would hold back
    // the first px of any offset. Its middle is `from`, her middle as the follow keeps it (where the
    // camera stood when she stopped, eased on to her), and the view, mixed by the eased `k`; at 0 the
    // follow takes it back where it stands.)
    update(dt) {
        const s = this.scene, d = this.def, p = s.player, cam = s.cameras.main;
        if (!nearby(s, d) && this.k === 0 && this.drop === 0) return;
        // (Something else took the camera while she looked (the outside view, a scene, a checkpoint): the view is
        // over, without a move of its own; she stands still again for it.)
        if (this.k > 0 && cam._follow) this.reset();
        const standing = this.standing(), air = this.airborne();
        this.still = standing ? this.still + dt : 0;
        // (Once the view is out, standing keeps it, and a jump from it holds it till she lands.)
        const goal = this.still >= LOOK.still || (this.k > 0 && (standing || air)) ? 1 : 0;
        // Over the drop: the deck under her opens at once from its dim, and stays so, with the one she left, till
        // she has landed; then the one she left closes, dimmed.
        // (From the deck the drop starts on, not a jump on the deck under it: then it holds till she lands.)
        const over = air && d.drop && p.x > d.drop.x0 && (this.drop > 0 || p.y <= d.y + 8);
        if (over) this.drop = Math.min(1, this.drop + dt / LOOK.open);
        // (Landed, the deck she left closes once the cut-away has the one she is on open.)
        else if (this.drop > 0 && !air && s.viewDeck !== null && Math.abs(s.viewDeck - d.drop.decks[1]) < 0.01) {
            this.drop = Math.max(0, this.drop - dt / LOOK.close);
        }
        if (goal !== this.k) {
            const her = { x: p.x, y: p.y - PLAYER.height / 2 };
            if (this.k === 0) {
                this.from = { x: cam.midPoint.x, y: cam.midPoint.y };
                this.view = d.frame ? this.framed() : { x: her.x + d.dx, y: her.y + d.dy };
                cam.stopFollow();
                if (d.frame) {
                    const b = cam.getBounds();
                    this.bounds = [b.x, b.y, b.width, b.height];
                    cam.removeBounds();
                }
            }
            this.k = goal > this.k ? Math.min(1, this.k + dt / LOOK.out) : Math.max(0, this.k - dt / LOOK.back);
            const f = 1 - Math.pow(0.85, dt * 60);
            this.from.x += (her.x - this.from.x) * f;
            this.from.y += (p.y - CAMERA.level - this.from.y) * f;
            if (this.k === 0) {
                if (d.frame) this.unzoom();
                s.followHer();
            } else {
                const e = ease(this.k);
                // (Zoomed: the zoom goes by its ratio, so the shrinking is even; the middle by the screen's share of the
                // way, so the frame closes on the view as the zoom does.)
                let m = e;
                if (d.frame) {
                    const z = VIEW.zoom * (this.view.zoom / VIEW.zoom) ** e;
                    cam.setZoom(z);
                    this.world.lookFar = e;
                    m = (1 / z - 1 / VIEW.zoom) / (1 / this.view.zoom - 1 / VIEW.zoom);
                }
                cam.centerOn(Math.round(this.from.x + (this.view.x - this.from.x) * m), Math.round(this.from.y + (this.view.y - this.from.y) * m));
            }
        }
        // The decks opened: the view's by the camera's way, the drop's by its own.
        const e = ease(this.k), dropE = ease(this.drop), open = this.world.lookOpen ??= {};
        const want = {};
        for (const deck of d.open) want[deck] = e;
        for (const deck of d.drop?.decks ?? []) want[deck] = Math.max(want[deck] ?? 0, dropE);
        for (const [deck, v] of Object.entries(want)) {
            // (Her own deck is the cut-away's, open already: never dimmed under her.)
            const hers = s.viewDeck !== null && Math.abs(s.viewDeck - deck) < 0.01;
            if (v > 0 && !hers) open[deck] = v;
            else delete open[deck];
        }
    }
}
const ease = k => k * k * (3 - 2 * k);

// The party's balloons drifted across deck 8's corridor by its door (part 11's item 14, the user, 2026-11-28; population:
// `BALLOONS`): generated, each lying or upright on the floor, in front of her or behind. Among them she wades at half her
// speed (`wading`, as in the ball pit); the ones by her roll aside and back; a landing on them pops one. No fright. Gone by
// the evening of the catch, so the walk home is not slowed.
const BALLOON_HUES = { red: 0xe83b3b, yellow: 0xf9c22b, blue: 0x4d9be6, green: 0x1ebc73, pink: 0xf68181 };
// Deck 4's housekeeper in a hurry (47; the user, 2026-11-30: "a cleaning lady will run in a hurry between two adjacent
// rooms, carrying a heap of dirty laundry. The door opens a bit ..., the lady is running to the next door, it open a bit,
// the lady is in. In two seconds or so, the lady returns back the same way. This is a running obstacle, and gag should be
// appropriate (running NPC's)"; "The heap as shown in the chosen picture should not prevent us from hopping over her, so
// a well-timed hop should work". Population: `HURRIES`). One clock: her door opens a little (the corridor's own door, its
// ajar twin), she comes out running, the other door opens a little as she reaches it, her back to us a moment and she is
// in, it shuts; `inside` s later the same back. Running she is in Bumbusik's way (the jogger's rule, `runner`: head on the
// spin, at her back the shove, into hers the bounce; she runs on); over her heap a hop clears her (`over`).
export class Hurry {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { a, b: the two doors' middles (px), y, v px/s, open, turn, inside (s), over, reach }
        this.p = world.people.add({ id: `${def.id}_1`, who: def.who, x: def.a, y: def.y, route: 'inside', face: 1, owned: true,
                                    layer: 'back', inWay: true });
        const run = Math.abs(def.b - def.a) / def.v;
        // (Her round: out of a, across, in at b, a wait; out of b, across, in at a, a wait.)
        this.legs = [];
        for (const [from, to] of [[def.a, def.b], [def.b, def.a]]) {
            this.legs.push({ what: 'open', s: def.open, at: from }, { what: 'run', s: run, from, to },
                           { what: 'turn', s: def.turn, at: to }, { what: 'in', s: def.inside, at: to });
        }
        this.round = this.legs.reduce((t, l) => t + l.s, 0);
        this.ajar = new Set();
    }

    // (Out in the corridor and just ahead of a ride going `dir` at x: it ends there, `Trays.ride`.)
    inPath(x, dir, y) {
        const q = this.p;
        return !!q?.sprite.visible && y === this.def.y && (q.x - x) * dir > 0 && Math.abs(q.x - x) < 30;
    }

    where(time) {
        let t = ((time / 1000 + (this.def.offset ?? 0)) % this.round + this.round) % this.round;
        for (const l of this.legs) {
            if (t < l.s) return [l, t];
            t -= l.s;
        }
        return [this.legs[0], 0];
    }

    door(x, on) {
        if (on === this.ajar.has(x)) return;
        if (on) this.ajar.add(x); else this.ajar.delete(x);
        this.world.ajarDoor(x, this.def.y, on);
        if (!on) sfx.at(x, this.def.y).doorShut();
    }

    update(dt, time) {
        const s = this.scene, d = this.def, her = s.player, q = this.p, P = this.world.people;
        if (!q) return;
        const [l, t] = this.where(time);
        // Her doors: open while she comes out, and as she reaches one and goes in (its first moments).
        const open = new Set();
        if (l.what === 'open' || l.what === 'turn') open.add(l.at);
        if (l.what === 'in' && t < d.open) open.add(l.at);
        if (l.what === 'run' && t < 0.25) open.add(l.from);
        if (l.what === 'run' && l.s - t < 0.25) open.add(l.to);
        for (const x of [d.a, d.b]) this.door(x, open.has(x));
        let out = true;
        q.moving = 0;
        if (l.what === 'run') {
            q.dir = Math.sign(l.to - l.from);
            q.x = l.from + (l.to - l.from) * (t / l.s);
            q.moving = q.dir * d.v;
            P.anim(q, 'run');
        } else if (l.what === 'turn') {
            q.x = l.at;
            q.sprite.anims.stop();
            q.sprite.setFrame(q.meta.back ?? q.meta.stand);
        } else if (l.what === 'open') {
            q.x = l.at;
            q.dir = Math.sign((l.at === d.a ? d.b : d.a) - l.at);
            out = false;
        } else out = false;
        q.sprite.setVisible(out);
        q.blocking = out && l.what === 'run';
        P.place(q);
        if (!q.blocking || s.mode !== 'play' || s.route !== 'inside' || Math.abs(her.y - d.y) > 60) return;
        // In her way: over her heap a hop clears her (`over`); else run into, the jogger's gags (she runs on).
        if (Math.abs(her.x - q.x) >= PLAYER.bodyWidth / 2 + d.reach || her.y <= d.y - d.over || time < (this.hitAt ?? 0)) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(q.x, false, 'runner');
        s.scareContact(q.x, 'runner', { vx: q.moving, dir: q.dir, ride: { person: q } });
    }
}

// Deck 4's electrician at his power board (46; the user, 2026-11-30: "an electrician working on some power board on the
// wall in the corridor ... Sparks are coming out of the open board, and if not timed right, we're struck with electricity
// (new gag)"; then "The electrician stands at the board with his back to the screen. A small animation of his arm moving
// ... He doesn't bounce her. Him and the board are a little bit washed"; of the sparks drawn first: "they look like
// confetti. Make electricity discharge instead". Population: `SPARKERS`). The board on the wall above the handrail (the
// generated piece washed 20%), he in front of it, his back to us, washed as much by his sheet; she passes in front of him.
// A clock: the tell (he jerks his hand back, `flinch`; small arcs at the board's open edges, a crackle), the discharge
// (jagged bolts from the board's edges to the floor and the handrail across `z0` to `z1`, drawn anew each frame), quiet
// (his arm at work). In the discharge she is shocked (29, her gag `shock`: stiff and trembling, flickering electric blue,
// a bolt from the board into her, down to sit with her hair frizzed and smoking, dizzy); a load is spilt. Drawn only
// while she is on its deck, as the sprinklers' rain.
const ARC = [0x4680ff, 0xffffff];           // a bolt's glow and its core
export class Sparker {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: the cabinet's middle, y, left, top, z0, z1, period, tell, burst, offset }
        this.board = s.add.image(def.left, def.top, 'things', 'power-board').setOrigin(0, 0).setDepth(D.decor + 0.12);
        this.g = s.add.graphics().setDepth(D.player + 0.05);
        world.add([this.board, this.g]);
        // (In full colour by the highlight's rule, `inWay`: his own wash is his sheet's, 20%, as the board's.)
        this.man = world.people.add({ id: `${def.id}_man`, who: 'electrician', x: def.x, y: def.y, route: 'inside', face: 1,
                                      owned: true, layer: 'back', inWay: true });
        if (this.man) world.people.place(this.man);
        this.was = null;
    }

    phase(time) {
        const d = this.def, t = ((time / 1000 + d.offset) % d.period + d.period) % d.period;
        return t < d.tell ? ['tell', t] : t < d.tell + d.burst ? ['burst', t - d.tell] : ['quiet', t - d.tell - d.burst];
    }

    // A pixel line, Bresenham's, in whole px (Graphics' own lines blur at this size).
    px(x0, y0, x1, y1) {
        const g = this.g;
        x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1);
        const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
        let e = dx + dy;
        for (;;) {
            g.fillRect(x0, y0, 1, 1);
            if (x0 === x1 && y0 === y1) break;
            const e2 = 2 * e;
            if (e2 >= dy) { e += dy; x0 += sx; }
            if (e2 <= dx) { e += dx; y0 += sy; }
        }
    }

    // A bolt from a to b: its knees pushed across the way by up to `amp` px (less at the ends), a blue glow a px either
    // side of a white core; now and then a short branch.
    bolt(ax, ay, bx, by, amp = 5, branch = true) {
        const g = this.g, L = Math.max(1, Math.hypot(bx - ax, by - ay)), nx = -(by - ay) / L, ny = (bx - ax) / L;
        const n = Math.max(3, Math.floor(L / 6)), pts = [];
        for (let i = 0; i <= n; i++) {
            const k = i / n, off = i === 0 || i === n ? 0 : (Math.random() * 2 - 1) * amp * Math.sqrt(Math.sin(Math.PI * k));
            pts.push([Math.round(ax + (bx - ax) * k + nx * off), Math.round(ay + (by - ay) * k + ny * off)]);
        }
        g.fillStyle(ARC[0], 1);
        for (const [ox, oy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
            for (let i = 0; i < n; i++) this.px(pts[i][0] + ox, pts[i][1] + oy, pts[i + 1][0] + ox, pts[i + 1][1] + oy);
        }
        g.fillStyle(ARC[1], 1);
        for (let i = 0; i < n; i++) this.px(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]);
        if (branch && n > 4) {
            const [qx, qy] = pts[2 + Math.floor(Math.random() * (n - 3))];
            this.bolt(qx, qy, qx + (Math.random() * 20 - 10), qy + 4 + Math.random() * 8, 3, false);
        }
    }

    // Small arcs: zigzags of three strokes, pale blue with a white core, at the edges of [x0, x1] between rows y0 and y1.
    arcs(x0, x1, y0, y1, n = 3) {
        const g = this.g;
        for (let i = 0; i < n; i++) {
            const right = Math.random() < 0.5;
            let x = (right ? x1 : x0) + Math.round(Math.random() * 4 - 2), y = y0 + Math.round(Math.random() * (y1 - y0));
            for (let j = 0; j < 3; j++) {
                const nx = x + (right ? 1 : -1) * (Math.random() < 0.5 ? 3 : -1), ny = y + 2 + Math.round(Math.random());
                g.fillStyle(0x96dcff, 1);
                this.px(x, y, nx, ny);
                g.fillStyle(0xffffff, 1);
                g.fillRect(nx, ny, 1, 1);
                x = nx; y = ny;
            }
        }
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player, P = this.world.people;
        const [ph] = this.phase(time);
        if (this.man) {
            if (ph === 'tell' && this.was !== 'tell') P.anim(this.man, 'flinch', { loop: false });
            else if (ph !== 'tell') P.anim(this.man, 'work');
            P.place(this.man);
        }
        const near = Math.abs(p.x - d.x) < 800 && s.route === 'inside' && Math.abs(p.y - d.y) <= 72;
        if (ph !== this.was && near) {
            if (ph === 'tell') sfx.at(d.x, d.y).crackle();
            if (ph === 'burst') sfx.at(d.x, d.y).zap(d.burst);
        }
        this.was = ph;
        this.g.clear();
        if (!near) return;
        if (ph === 'tell') this.arcs(d.x - 12, d.x + 12, d.y - 75, d.y - 46);
        if (ph !== 'burst') return;
        // The discharge: two or three bolts out of the board's open edges either side of him, to the floor across the
        // zone or to the handrail.
        const k = Math.random() < 0.33 ? 2 : 3;
        for (let i = 0; i < k; i++) {
            const side = (i + Math.floor(time / 100)) % 2 ? -1 : 1;
            const sx = d.x + side * 12, sy = d.y - 74 + Math.random() * 30;
            const rail = Math.random() < 0.3;
            const tx = rail ? d.x + side * (18 + Math.random() * 22) : side < 0 ? d.z0 + Math.random() * (d.x - 14 - d.z0) : d.x + 14 + Math.random() * (d.z1 - d.x - 14);
            this.bolt(sx, sy, tx, rail ? d.y - 33 : d.y - 1);
        }
        this.arcs(d.x - 13, d.x + 13, d.y - 76, d.y - 40);
        // In it: shocked (a load spilt). Not in a dash (`lungeSafe`), nor in the air over it (the bolts go down).
        if (s.mode !== 'play' || time < (this.hitAt ?? 0)) return;
        if (p.x < d.z0 || p.x > d.z1 || Math.abs(p.y - d.y) > 4) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(p.x, false, 'sparks');
        s.scareContact(d.x, 'sparks', { ride: this.ride() });
    }

    // Her gag (`thingGag`): her own clip where she stands, a bolt from the board into her while she trembles, then her
    // dizzy loop; `done` after `GAGS.shock.dazedMs`.
    ride() {
        const s = this.scene, d = this.def, g = GAGS.shock;
        let pic = null, on = null;
        return {
            play: (done) => {
                const p = s.player;
                pic = s.add.sprite(p.x, p.y, 'her-mishaps').setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth);
                s.worldLayer.add(pic);
                s.seated(pic, g);
                pic.play('gag-shock');
                on = s.time.addEvent({ delay: 60, loop: true, callback: () => {
                    const f = pic.anims.currentFrame?.index ?? 99;
                    if (f >= 2 && f <= 13 && Math.random() < 0.8) this.bolt(d.x + Math.sign(pic.x - d.x) * 12, d.y - 60, pic.x, d.y - 40, 4, false);
                } });
                pic.once('animationcomplete-gag-shock', () => {
                    on?.remove();
                    pic.play('gag-shock-dazed');
                    s.time.delayedCall(g.dazedMs, done);
                });
            },
            show: () => {
                on?.remove();
                pic?.destroy();
                pic = null;
            },
        };
    }
}

// The Stardust balcony's stage tech on his ladder at the lamp (row 93; the user, 2026-12-06: "an electrician on a ladder,
// fixing a lamp above? Sparks flying down, and an electricity discharge from above shocks us. The discharge has to look a
// bit differently from the one that we already have, it has to cover a narrower area, clear of the sitting neighbors").
// Population: `LAMPS`; pictures: tools/build_stagetech.py (the ladder, the lamp, his `work` and `flinch`, all in one
// frame placed at `left`, `top`), in front of the three empty seats and behind her. A round of `period` s on its own
// clock: the tell (`tell` s: sparks out of the lamp's lens falling to the floor, a crackle; his flinch, his hands to his
// chest and a look round, held), the discharge (`burst` s: two thin bolts out of the lamp's two ends to the floor, a white
// core with an orange glow on its outer side, a glow at the lamp, a splash of sparks at each foot: the user's AT made
// over, "two thinner lines ... further apart and less straight"), then his hands back up and his work. Under it, between
// `z0` and `z1` (on the floor or in the air), she is shocked: her gag 29 as at deck 4's board (the user's BA), the bolts
// into her from the lamp; a load is spilt. Drawn only while she is on its deck, as the sprinklers' rain.
const LAMP_ARC = { glow: 0xffb030, core: 0xfffad2, splash: 0xffd25a, spark: 0xff9628, head: 0xfff5c8, halo: 0xffe696 };
export class LampSparker {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: the lamp's middle, y: the floor, left, top, lensY, z0, z1, tell, burst, period, offset }
        const at = (f, dz) => s.add.image(def.left, def.top, 'stagetech', f).setOrigin(0, 0).setDepth(D.decor + dz);
        this.ladder = at(0, 0.15);
        this.lamp = at(1, 0.16);
        this.man = at(2, 0.17);
        this.g = s.add.graphics().setDepth(D.player + 0.05);
        world.add([this.ladder, this.lamp, this.man, this.g]);
        this.sparks = [];
        this.emitAt = 0;
        this.was = null;
    }

    phase(time) {
        const d = this.def, t = ((time / 1000 + d.offset) % d.period + d.period) % d.period;
        return t < d.tell ? ['tell', t] : t < d.tell + d.burst ? ['burst', t - d.tell] : ['quiet', t - d.tell - d.burst];
    }

    // His frame by the round's clock: the flinch's 1..3 in 0.25 s, its 3..6 over and over while the lamp sparks, its 7 and
    // 8 back to the lamp in 0.2 s, then his work, a loop of eight at 8 a second.
    frame(time) {
        const d = this.def, t = ((time / 1000 + d.offset) % d.period + d.period) % d.period;
        const hot = d.tell + d.burst;
        if (t < 0.25) return 10 + 1 + Math.min(2, Math.floor(t / (0.25 / 3)));
        if (t < hot) return 10 + 3 + Math.floor((t - 0.25) * 6) % 4;
        if (t < hot + 0.2) return 10 + 7 + Math.floor((t - hot) / 0.1);
        return 2 + Math.floor((t - hot - 0.2) * 8) % 8;
    }

    // A pixel line, Bresenham's, in whole px.
    px(x0, y0, x1, y1) {
        Sparker.prototype.px.call(this, x0, y0, x1, y1);
    }

    // A thin bolt from (ax, ay) to (bx, by): its knees pushed across by up to `amp` px (none at the ends, most in the
    // middle), a white core, one px of orange glow on its `side` (-1 left, 1 right).
    bolt(ax, ay, bx, by, amp, side) {
        const g = this.g, n = Math.max(3, Math.floor((by - ay) / 5)), pts = [];
        for (let i = 0; i <= n; i++) {
            const k = i / n, off = i === 0 || i === n ? 0 : (Math.random() * 2 - 1) * amp * Math.sqrt(Math.sin(Math.PI * k));
            pts.push([Math.round(ax + (bx - ax) * k + off), Math.round(ay + (by - ay) * k)]);
        }
        g.fillStyle(LAMP_ARC.glow, 1);
        for (let i = 0; i < n; i++) this.px(pts[i][0] + side, pts[i][1], pts[i + 1][0] + side, pts[i + 1][1]);
        g.fillStyle(LAMP_ARC.core, 1);
        for (let i = 0; i < n; i++) this.px(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]);
    }

    // The tell's sparks: out of the lens, falling, a short trail, one bounce on the floor (px a second, 60 a second's step).
    stepSparks(dt, time, emit) {
        const d = this.def, g = this.g, fy = d.y - 1;
        if (emit && time >= this.emitAt) {
            this.emitAt = time + 1000 / 15;
            const k = 1 + Math.floor(Math.random() * 3);
            for (let i = 0; i < k; i++) {
                this.sparks.push({ x: d.x + Math.random() * 6 - 3, y: d.lensY, vx: (Math.random() * 3.2 - 1.6) * 15,
                                   vy: (Math.random() * 2 - 1) * 15, b: 0 });
            }
        }
        const s = dt / 1000;
        for (const p of this.sparks) {
            p.vy = Math.min(p.vy + 135 * s, 105);
            p.x += p.vx * s;
            p.y += p.vy * s;
            if (p.y >= fy) { p.y = fy; p.vy = -p.vy * 0.3; p.b++; }
            const v = Math.hypot(p.vx, p.vy) || 1, k = Math.min(1, 3 / (v / 15));
            g.fillStyle(LAMP_ARC.spark, 1);
            this.px(p.x - p.vx / 15 * k, p.y - p.vy / 15 * k, p.x, p.y);
            g.fillStyle(LAMP_ARC.head, 1);
            g.fillRect(Math.round(p.x), Math.round(p.y), 1, 1);
        }
        this.sparks = this.sparks.filter(p => p.b < 2);
    }

    // The discharge: two bolts out of the lens's ends to the floor 9 px either side, a splash at each foot, a glow at the lamp.
    discharge() {
        const d = this.def, g = this.g, fy = d.y - 1;
        g.fillStyle(LAMP_ARC.halo, 0.35);
        g.fillEllipse(d.x, d.lensY, 18, 12);
        for (const side of [-1, 1]) {
            const x1 = d.x + side * 9;
            this.bolt(d.x + side * 4, d.lensY, x1, fy, 7, side);
            g.fillStyle(LAMP_ARC.splash, 1);
            for (let i = 0; i < 2; i++) {
                const a = -0.5 - Math.random() * 2.1, r = 3 + Math.random() * 3;
                this.px(x1, fy, x1 + Math.cos(a) * r, fy + Math.sin(a) * r);
            }
        }
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player;
        const [ph] = this.phase(time);
        this.man.setFrame(this.frame(time));
        const near = Math.abs(p.x - d.x) < 800 && s.route === 'inside' && Math.abs(p.y - d.y) <= 72;
        if (ph !== this.was && near) {
            if (ph === 'tell') sfx.at(d.x, d.y).crackle();
            if (ph === 'burst') sfx.at(d.x, d.y).zap(d.burst);
        }
        this.was = ph;
        this.g.clear();
        if (!near) { this.sparks.length = 0; return; }
        this.stepSparks(dt, time, ph === 'tell');
        if (ph !== 'burst') return;
        this.discharge();
        // Under it, on the floor or in the air under the lamp: shocked (a load spilt).
        if (s.mode !== 'play' || time < (this.hitAt ?? 0)) return;
        if (p.x < d.z0 || p.x > d.z1 || p.y > d.y + 4 || p.y < d.lensY) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(p.x, false, 'sparks');
        s.scareContact(d.x, 'lampsparks', { ride: this.ride() });
    }

    // Her gag (`thingGag`): her own clip where she stands, the bolts from the lamp into her while she trembles, then her
    // dizzy loop; `done` after `GAGS.shock.dazedMs`.
    ride() {
        const s = this.scene, d = this.def, g = GAGS.shock;
        let pic = null, on = null;
        return {
            play: (done) => {
                const p = s.player;
                pic = s.add.sprite(p.x, p.y, 'her-mishaps').setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth);
                s.worldLayer.add(pic);
                s.seated(pic, g);
                pic.play('gag-shock');
                on = s.time.addEvent({ delay: 60, loop: true, callback: () => {
                    const f = pic.anims.currentFrame?.index ?? 99;
                    this.g.clear();
                    if (f >= 2 && f <= 13 && Math.random() < 0.8) {
                        this.bolt(d.x - 4, d.lensY, pic.x - 2, d.y - 44, 4, -1);
                        this.bolt(d.x + 4, d.lensY, pic.x + 2, d.y - 44, 4, 1);
                    }
                } });
                pic.once('animationcomplete-gag-shock', () => {
                    on?.remove();
                    pic.play('gag-shock-dazed');
                    s.time.delayedCall(g.dazedMs, done);
                });
            },
            show: () => {
                on?.remove();
                pic?.destroy();
                pic = null;
            },
        };
    }
}

// Deck 6's blues guitarist (part 11's third round, step 5; the user, 2026-12-01: "Middle-aged bald man, playing hard
// blues solos on his guitar"; "She's blown back by his solo, and also she can trip over his cable"; the blast "On his own
// clock"; placed by the user in the editor, docs/editor/take-windjammer). He is a standing line of one (`QUEUES`
// `haz_guitar_6`: he bounces her, his riff his idle); this is his amp at the wall, his cable (drawn by rule as the user
// described it: tools' deck6_cable_rule.py) and his clock: every `period` s he leans back into a solo (`tell`, his clip
// `solo`), then the blast sweeps the floor forward of him from `z1` to `z0` (`burst`), drawn as waves rolling along the
// floor; in it, on her feet or low, she is blown back (31, her gag `blast`). His cable's floor run (`trip`, px) trips her
// when she runs onto it (30, her built trip). A load is spilt. Drawn only while she is on its deck, inside.
// (He, his amp and his cable washed 10% toward the wash's own cream, src/highlight.js's WALL: the user, 2026-12-01, "he,
// the cable, and the amp", then "in the middle of before and now"; toward the dark wall they hardly changed.)
const WASH_WALL = 0xe9dfcc, WASH = 0.1;
// Her trip over his cable (30): her own trip and lie, carried forward as she goes down so that her feet stay where they
// met the cable (the user: "the feet should stay at that spot ... she should fall forward. That's how people trip"); in her
// sheet's frames her feet are 25 px behind her middle once she lies.
export const TRIP_FEET = { 'her-tripfall': [0, 8, 16, 25, 25, 25, 25, 25], 'her-dazed-lie': [25, 25, 25, 25, 25, 25] };
export class Blaster {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: him, y, line, amp: [x, y], cable: [x, y], z0, z1, trip: [x0, x1], period, tell, burst, offset }
        // (The amp at the background's depth, behind the floor's edge; the cable in front of the floor: the user's layering.)
        this.amp = s.add.image(def.amp[0], def.amp[1], 'things', 'guitar-amp').setOrigin(0, 0).setDepth(D.decor + 0.1);
        this.cable = s.add.image(def.cable[0], def.cable[1], 'things', 'guitar-cable').setOrigin(0, 0).setDepth(D.props + 0.01);
        this.g = s.add.graphics().setDepth(D.player + 0.05);
        world.add([this.amp, this.cable, this.g]);
        // (Washed 20% as he is, toward the Windjammer's wall: a copy of each filled with the wall's colour over it, as the
        // wash is made; the user, 2026-12-01: "he, the cable, and the amp".)
        for (const o of [this.amp, this.cable]) {
            world.add([s.add.image(o.x, o.y, o.texture.key, o.frame.name).setOrigin(0, 0).setDepth(o.depth + 0.0005)
                .setTint(WASH_WALL).setTintMode(Phaser.TintModes.FILL).setAlpha(WASH)]);
        }
        this.was = null;
        this.manWash = null;
    }

    // His wash: a copy of his frame filled with the cream at 10%, kept on him each update.
    washMan(man) {
        const s = this.scene, o = man?.sprite;
        if (!o) return;
        if (!this.manWash) {
            this.manWash = s.add.image(o.x, o.y, o.texture.key, o.frame.name).setTint(WASH_WALL).setTintMode(Phaser.TintModes.FILL).setAlpha(WASH);
            this.world.add([this.manWash]);
        }
        this.manWash.setTexture(o.texture.key, o.frame.name).setOrigin(o.originX, o.originY).setPosition(o.x, o.y)
            .setFlipX(o.flipX).setDepth(o.depth + 0.0005).setVisible(o.visible);
    }

    // His riff (`play`), his lean back into the solo (`tell`), the blast (`burst`), his solo held on while he comes upright
    // (`tail`: the user, 2026-12-02, the blast "a bit earlier with his bend").
    phase(time) {
        const d = this.def, tail = d.tail ?? 0, t = ((time / 1000 + d.offset) % d.period + d.period) % d.period;
        const a = d.period - d.tell - d.burst - tail, b = a + d.tell, c = b + d.burst;
        return t < a ? ['play', t] : t < b ? ['tell', t - a] : t < c ? ['burst', t - b] : ['tail', t - c];
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player;
        const [ph, t] = this.phase(time);
        const man = this.world.people.byId[d.line];
        // His solo over his riff, from his lean back to the blast's end (the standing line plays `idleOverride`).
        if (man) man.idleOverride = ph === 'play' ? null : 'solo';
        this.washMan(man);
        const near = Math.abs(p.x - d.x) < 800 && s.route === 'inside' && Math.abs(p.y - d.y) <= 72;
        // (The blast's sound as soon as he bends back, the tell's start: the user, 2026-12-01, "Make the sound blast earlier,
        // as soon as he bends back".)
        if (ph !== this.was && near && ph === 'tell') {
            sfx.at(d.x, d.y).gust(d.tell + d.burst);
            sfx.at(d.x, d.y).bluesSolo(d.tell + d.burst + (d.tail ?? 0));
        }
        // (His riff while he plays, again every 2.4 s, its length: never a sound each frame.)
        if (near && ph === 'play' && time >= (this.riffAt ?? 0) && d.period - d.tell - d.burst - (d.tail ?? 0) - t > 1.0) {
            this.riffAt = time + 2400;
            sfx.at(d.x, d.y).bluesRiff();
        }
        this.was = ph;
        this.g.clear();
        if (!near) return;
        if (ph === 'burst') this.waves(t / d.burst);
        if (s.mode !== 'play' || time < (this.hitAt ?? 0)) return;
        const onFloor = Math.abs(p.y - d.y) <= 2 && (p.body.blocked.down || p.body.touching.down);
        // In the blast, on her feet or low: blown back (over 40 px up, its waves pass under her).
        if (ph === 'burst' && p.x >= d.z0 && p.x <= d.z1 && d.y - p.y < 40) {
            this.hitAt = time + 1500;
            if (this.world.carry) return this.world.carryBox.spill(p.x, false, 'blast');
            return s.scareContact(d.x, 'blast', { ride: this.ride() });
        }
        // His cable's floor run, run onto: tripped.
        if (onFloor && p.x >= d.trip[0] && p.x <= d.trip[1] && Math.abs(p.body.velocity.x) > 30) {
            this.hitAt = time + 1500;
            if (this.world.carry) return this.world.carryBox.spill(p.x, false, 'cable');
            const dir = Math.sign(p.body.velocity.x);
            return s.scareContact(p.x - dir * 10, 'cable', { vx: 0, dir, ride: this.tripRide(dir) });
        }
    }

    // The blast: waves rolling forward along the floor from him, each a pale arc bowed forward, thinning as it goes.
    waves(k) {
        const g = this.g, d = this.def, span = d.z1 - d.z0;
        for (let i = 0; i < 5; i++) {
            const r = k * 1.4 - i * 0.12;
            if (r < 0 || r > 1) continue;
            const x0 = d.z1 - r * span, a = 0.85 * (1 - r);
            for (let y = 2; y <= 44; y++) {
                const bow = Math.round(6 * Math.sin(Math.PI * (y - 2) / 42));
                g.fillStyle(y % 3 ? 0xfff0d8 : 0xffffff, a).fillRect(Math.round(x0 - bow), d.y - y, 1, 1);
            }
        }
    }

    // Her trip over his cable (`thingGag`): her own trip, then lying dazed, facing the way she ran, her picture carried
    // forward frame by frame (`TRIP_FEET`) so that her feet stay on the spot; drawn 1 px under her foot, 2 once she lies,
    // as her built falls are.
    tripRide(dir) {
        const s = this.scene, g = GAGS.cableTrip;
        let pic = null;
        return {
            play: (done) => {
                const p = s.player, x0 = p.x, y0 = p.y;
                pic = s.add.sprite(x0, y0 + 1, 'her').setOrigin(0.5, 1).setFlipX(dir < 0).setDepth(p.depth);
                s.worldLayer.add(pic);
                pic.on('animationupdate', (a, f) => {
                    const k = TRIP_FEET[a.key]?.[f.index - 1] ?? 25;
                    pic.x = x0 + dir * k;
                    pic.y = y0 + (k >= 25 ? 2 : 1);
                });
                pic.play('her-tripfall');
                pic.once('animationcomplete-her-tripfall', () => {
                    pic.play('her-dazed-lie');
                    s.time.delayedCall(g.dazedMs, done);
                });
            },
            show: () => {
                pic?.destroy();
                pic = null;
            },
        };
    }

    // Her gag (`thingGag`): her own clip where she stands, pushed back from him over its first frames, then her plain
    // dazed sit; `done` after `GAGS.blast.dazedMs`.
    ride() {
        const s = this.scene, d = this.def, g = GAGS.blast;
        let pic = null;
        return {
            play: (done) => {
                const p = s.player, x0 = p.x, away = Math.sign(p.x - d.x) || -1;
                // (Facing the way she faced when it caught her, all through the gag: the user, "She is supposed to face the
                // same direction during the gag"; pushed away from him whichever way that is.)
                pic = s.add.sprite(p.x, p.y, 'her-mishaps').setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth);
                s.worldLayer.add(pic);
                s.seated(pic, g);
                pic.on('animationupdate', (a, f) => {
                    if (a.key === 'gag-blast') pic.x = x0 + away * g.back * Math.min(1, (f.index - 1) / 9);
                });
                pic.play('gag-blast');
                pic.once('animationcomplete-gag-blast', () => {
                    pic.play('her-dazed-sit-plain');
                    s.time.delayedCall(g.dazedMs, done);
                });
            },
            show: () => {
                pic?.destroy();
                pic = null;
            },
        };
    }
}

// Deck 4's garment rail (43; plan-the-rest §7f "Deck 4 filled", the user of the proposal: "Good idea, in"; population:
// `WADES`): a rail of pressed uniforms from the laundry parked in the corridor, inside the first vacuum's round. Not solid:
// she wades through the clothes at half her speed (the balloons' `wading`), drawn in front of her, the clothes swaying a
// px as she goes and a moment after (its picture cut in two, tools: assets/source/things/tries/deck4/rail_cut.py: the
// clothes inside the rail at its x 5, row 4). A load goes through it whole; the vacuum passes under it.
export class GarmentRail {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { xs: each rack's middle, y, look }
        // (Racks side by side, one wade: the user, 2026-11-30, "put two dry racks together, one after the other".)
        // (`look`: another rack's pictures, { frame, clothes, w, h, at }: deck 6's dress rack in the gift shop, the user's D8
        // of 2026-12-02, "the same slowing-down logic as those two racks on deck 4". Its frame stands where the map's piece
        // stood, its lowest row carried a px down over her lowest one, `withFoot`; its dresses at `at` in it.)
        const L = def.look, top = def.y + PLAYER.sink - 59;
        this.racks = (def.xs ?? [def.x]).map(x => {
            let clothes, rail;
            if (L) {
                const left = Math.round(x - L.w / 2);
                clothes = s.add.image(left + L.at[0], def.y - L.h + L.at[1], 'things', L.clothes).setOrigin(0, 0).setDepth(D.player + 0.04);
                rail = s.withFoot(s.add.image(left, def.y, 'things', L.frame).setOrigin(0, 1)).setDepth(D.player + 0.041);
            } else {
                const left = Math.round(x - 28);
                clothes = s.add.image(left + 5, top + 4, 'things', 'garment-rail-clothes').setOrigin(0, 0).setDepth(D.player + 0.04);
                rail = s.add.image(left, top, 'things', 'garment-rail').setOrigin(0, 0).setDepth(D.player + 0.041);
            }
            world.add([clothes, rail]);
            // (Over her layer, so behind the ship's side from outside: shown as far as deck 4 is cut open, as the
            // corridor's things are; seen through the closed side from deck 5 before, tools/check_layers.py.)
            s.behindShell(clothes, x, def.y);
            s.behindShell(rail, x, def.y);
            return { x, cx: clothes.x, clothes };
        });
        this.inside = false;
        this.amp = 0;
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player;
        const inside = s.route === 'inside' && s.mode === 'play' && Math.abs(p.y - d.y) < 4 && this.racks.some(r => Math.abs(p.x - r.x) < 26);
        if (inside !== this.inside) {
            this.inside = inside;
            s.wading = inside;
            if (inside) sfx.at(d.x, d.y).cloth();
        }
        // (The sway: a px either way while she pushes through, dying away after.)
        if (inside && Math.abs(p.body.velocity.x) > 10) this.amp = 1;
        else this.amp = Math.max(0, this.amp - dt * 0.9);
        const off = this.amp > 0.15 ? Math.round(Math.sin(time / 110) * this.amp * 1.4) : 0;
        for (const r of this.racks) r.clothes.x = r.cx + (Math.abs(p.x - r.x) < 40 ? off : 0);
    }
}

export class Balloons {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { y, items: [{ colour, frame, x, up, front }], x0, x1 }
        this.balloons = def.items.map(b => {
            const img = s.add.image(b.x, def.y - b.up + (b.front ? PLAYER.sink : 0), 'balloons', b.frame).setOrigin(0.5, 1)
                .setDepth(b.front ? D.player + 0.04 : D.decor + 0.14);
            return { ...b, img, off: 0, popped: false };
        });
        world.add(this.balloons.map(b => b.img));
        // (Those over her layer are behind the ship's side from outside: shown as far as deck 8 is cut open, as the
        // corridor's things are; seen through the closed side from deck 7 before, tools/check_layers.py.)
        for (const b of this.balloons) if (b.img.depth > D.exterior && b.img.depth < D.deckDim) s.behindShell(b.img, b.x, def.y);
        // (Not in the world's things: its refresh shows a thing's pictures again, popped ones too; their showing is kept here.)
        this.inside = false;
        this.air = false;
    }

    get gone() { return this.world.progress.has(BALLOONS.until); }

    // Back at her checkpoint after a scare: those she popped lie on the floor again, where they lay at first (a reload
    // too: their popping is not saved). After the catch they stay gone (the user, 2026-12-06: "22. Respawn").
    respawned() {
        if (this.gone) return;
        for (const b of this.balloons) {
            b.popped = b.pushed = false;
            b.off = 0;
            b.img.x = b.x;
        }
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player;
        if (this.gone) {
            if (!this.cleared) {
                this.cleared = true;
                for (const b of this.balloons) b.img.setVisible(false);
                if (this.inside) s.wading = this.inside = false;
            }
            return;
        }
        for (const b of this.balloons) b.img.setVisible(!b.popped);
        // (Those in front of her go under the shaft's dark while it is up: it is drawn under her, so they lay over it, bright
        // in the black under the shaft, the user, 2026-12-07. Its party grille's cone shows them with the rest.)
        const dark = this.world.shaft?.dark, under = !!dark?.visible;
        if (under !== !!this.under) {
            this.under = under;
            for (const b of this.balloons) if (b.front) b.img.setDepth(under ? dark.depth - 0.001 : s.DEPTH.player + 0.04);
        }
        const near = s.route === 'inside' && s.mode === 'play' && Math.abs(p.y - d.y) < 40;
        // (Wading only where one still lies: by a popped one she walks as anywhere, the user, 2026-11-28.)
        const inside = near && Math.abs(p.y - d.y) < 4
            && this.balloons.some(b => !b.popped && Math.abs(b.img.x - p.x) < b.img.width / 2 + BALLOONS.wade);
        if (inside !== this.inside) {
            this.inside = inside;
            s.wading = inside;
        }
        // A landing on them pops the one under her (one a landing).
        const onFloor = p.body.blocked.down || p.body.touching.down;
        if (near && onFloor && this.air && p.x > d.x0 && p.x < d.x1) {
            const under = this.balloons.filter(b => !b.popped && Math.abs(b.img.x - p.x) < BALLOONS.pop)
                .sort((a, b) => Math.abs(a.img.x - p.x) - Math.abs(b.img.x - p.x))[0];
            if (under) this.pop(under);
        }
        this.air = !onFloor;
        // The ones by her roll away from her and back; a squeak as one starts to go.
        const moving = Math.abs(p.body.velocity.x) > 10;
        for (const b of this.balloons) {
            if (b.popped) continue;
            const dx = b.x - p.x;
            const want = near && Math.abs(dx) < BALLOONS.reach && Math.abs(p.y - d.y) < 30
                ? Math.sign(dx || 1) * Math.min(BALLOONS.give, (BALLOONS.reach - Math.abs(dx)) * 0.7) : 0;
            if (want && !b.pushed && moving && time > (this.squeakAt ?? 0)) {
                this.squeakAt = time + 380;
                sfx.at(b.x, d.y).balloonSqueak();
            }
            b.pushed = !!want;
            b.off += (want - b.off) * BALLOONS.ease;
            if (Math.abs(b.off - want) < 0.05) b.off = want;
            b.img.x = Math.round(b.x + b.off);
        }
    }

    pop(b) {
        const s = this.scene;
        b.popped = true;
        b.img.setVisible(false);
        sfx.at(b.img.x, this.def.y).balloonPop();
        // A few scraps of it, down to the floor.
        for (let i = 0; i < 4; i++) {
            const g = s.add.rectangle(b.img.x + Phaser.Math.Between(-5, 5), b.img.y - 10, 2, 1, BALLOON_HUES[b.colour] ?? 0xe83b3b)
                .setDepth(s.DEPTH.player + 0.05);
            this.world.add([g]);
            s.tweens.add({ targets: g, x: g.x + Phaser.Math.Between(-10, 10), y: this.def.y - 1, angle: Phaser.Math.Between(-90, 90),
                duration: Phaser.Math.Between(260, 420), ease: 'Quad.easeIn', onComplete: () => s.time.delayedCall(1500, () => g.destroy()) });
        }
    }
}

// The Art Gallery's painting (part 11's item 10, the user, 2026-11-28; population: `GALLERY_PAINTING`;
// tools/build_painting.py): two art handlers carry a large framed painting to and fro along her lane, one at each side
// holding it, and at each end set it down against the wall, wipe their brows and pick it up the other way (the way is
// free while it is down). Her cry, or her dash, sets it down where they are; they go on as they were going. She bumps
// into the one on her side while they carry it, or comes down onto it from a hop: startled, they drop it (it falls to
// the floor), and she plays her usual dizzy sit (scenario 28; the user, 2026-11-28: "Let them just drop the picture
// when we either bump into them or jump onto them"). A hop near the top of her jump clears it (in the air only the
// painting stops her). Their clips are one picture of them with the painting's place empty; the game draws its one
// painting there, so it is the same in every frame.
export class GalleryPainting {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { id, x0, x1: its middle's ends, y }
        this.m = s.cache.json.get('handlers-meta');
        const depth = D.decor + 0.12;                   // (where people walking behind her are)
        this.pic = s.add.image(0, 0, 'painting').setOrigin(0, 0).setDepth(depth);
        this.men = s.add.sprite(0, 0, 'handlers', 0).setOrigin(0, 0).setDepth(depth + 0.001);
        world.add([this.pic, this.men]);
        this.x = def.x0;
        this.dir = 1;
        this.state = 'carry';
        this.play('walkE');
        this.hitAt = 0;
        this.washK = 0;
        // (In their place from the start: until she first came near they stood at the world's corner, (0, 0), in the sky
        // the intro's view from afar shows; the user circled them there, 2026-11-30.)
        this.place(this.frame(s.time.now));
    }

    // The two and the painting where they are, in the clip's frame `f`.
    place(f) {
        const m = this.m, left = Math.round(this.x - 63.5), top = this.def.y - m.floor;
        this.men.setPosition(left, top).setFrame(f);
        this.pic.setPosition(left + m.panel[f][0], top + m.panel[f][1]);
    }

    // A clip from its start: `then` once it has played through.
    play(clip, then = null) {
        this.clip = clip;
        this.t0 = this.scene.time.now;
        this.then = then;
    }

    heard(cry) {
        if (cry?.route === 'inside' && this.world.hears(this.x, this.def.y)) this.setDown(PAINTING.cryS, this.dir);
    }

    lunged(kind) {
        if (kind !== 'painting') return false;
        this.setDown(PAINTING.cryS, this.dir);
        return true;
    }

    // Down against the wall (`how`: 'down', set down; 'drop', dropped), their rest (their brows wiped), then up toward
    // `next`, `sec` s from the start.
    setDown(sec, next, how = 'down') {
        if (this.state !== 'carry') return;
        const E = this.dir > 0 ? 'E' : 'W', clip = `${how}${E}`;
        this.state = 'down';
        if (how === 'drop') this.scene.time.delayedCall(PAINTING.landAt * 1000 / PAINTING.fps, () => sfx.at(this.x, this.def.y).frameDrop());
        this.play(clip, () => {
            if (how === 'down') sfx.at(this.x, this.def.y).frameDown();
            this.state = 'rest';
            this.play('wipe', () => {
                this.clip = 'rest';
                this.scene.time.delayedCall(Math.max(0, sec * 1000 - this.ms('wipe') - this.ms(clip)), () => {
                    if (this.state !== 'rest') return;
                    this.dir = next;
                    this.state = 'up';
                    this.play(next > 0 ? 'upE' : 'upW', () => {
                        this.state = 'carry';
                        this.play(next > 0 ? 'walkE' : 'walkW');
                    });
                });
            });
        });
    }

    ms(clip) {
        return this.m.clips[clip].length * 1000 / PAINTING.fps;
    }

    // The frame of the clip now, in the sheet (a walk loops; the rest is the set-down's last frame, facing us).
    frame(time) {
        const C = this.m.clips;
        if (this.clip === 'rest') return C.downE[C.downE.length - 1];
        const list = C[this.clip], walk = this.clip.startsWith('walk');
        const k = Math.floor((time - this.t0) * (walk ? PAINTING.walkFps : PAINTING.fps) / 1000);
        if (walk) return list[k % list.length];
        if (k >= list.length) {
            const then = this.then;
            this.then = null;
            then?.();
            return list[list.length - 1];
        }
        return list[k];
    }

    update(dt, time) {
        const s = this.scene, d = this.def, P = PAINTING, her = s.player, m = this.m;
        if (Math.abs(her.y - d.y) > 300 || Math.abs(her.x - this.x) > 900) return;
        if (this.state === 'carry') {
            this.x += this.dir * P.speed * 48 * dt;
            if ((this.dir > 0 && this.x >= d.x1) || (this.dir < 0 && this.x <= d.x0)) {
                this.x = Phaser.Math.Clamp(this.x, d.x0, d.x1);
                this.setDown(P.restS, -this.dir);
            }
        }
        // (The painting's middle is the canvas's column 63.5: its left column at 41, 46 wide.)
        this.place(this.frame(time));
        // (Put down, she walks by them: the two and the painting washed as the gallery's props are, as everyone out of her
        // way is; in full colour again as they begin to lift it. The user, 2026-12-18.)
        const down = this.state === 'down' || this.state === 'rest';
        this.washK = Phaser.Math.Clamp(this.washK + (down ? 1 : -1) * dt * 1000 / P.washMs, 0, 1);
        for (const o of [this.pic, this.men]) s.highlight?.restPicture(o, this.washK, this.x, d.y);
        // Into them while they carry it: on the floor, the one on her side; in the air, only the painting, and over its
        // top she is clear.
        // (Only on its own deck: within 100 px either way it hit her through the floor from deck 6 in a jump, 144 px
        // under it; the user, 2026-12-01: "Fix". Her feet are never under its floor on its deck.)
        if (this.state !== 'carry' || !['play', 'scripted'].includes(s.mode) || s.route !== 'inside' || her.y > d.y + 4 || d.y - her.y > 100 || time < this.hitAt) return;
        const dx = her.x - this.x, up = d.y - her.y;
        const hit = up < P.ground ? Math.abs(dx) <= P.reach : Math.abs(dx) < P.over && up < P.top - P.toe;
        if (!hit) return;
        // (At her look at the cat's portrait: the look ends, and they are into her the next moment.)
        if (s.mode !== 'play') {
            this.world.story.lookCut = s.time.now;
            return;
        }
        this.hitAt = time + 1500;
        this.setDown(P.cryS, this.dir, 'drop');
        if (this.world.carry) this.world.carryBox.spill(this.x, false, 'painting');
        else s.scareContact(this.x, 'painting', { vx: this.dir * P.speed * 48, dir: this.dir });
    }
}

// Deck 6's fill, 60 (part 11's third round, step 5; the preview approved 2026-12-02): the Library's cleaner dusts the
// shelves (her `dust`), and every `period` s shakes her feather duster out (her `shake`, the tell): a cloud of pale dust
// drifts forward along her lane, `drift` px over `last` s from `start` px forward of her (solid puffs, as approved). Run into it,
// head-on as it comes or from behind, she has a fit of violent coughing standing in it, then her checkpoint (32, her
// clip `cough`; the user, 2026-12-02: "Maybe she shouldn't sit after coughing. More sense would make her just violently
// coughing and then respawning"). The cleaner is out of her way, washed as the Library's props. Drawn only while she is
// inside on its deck. Its clock and its cloud are the approved preview's (docs/part-11-round-3/deck6_preview.py, `c60`).
const DUST = 0xe2d6be;
export class Duster {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: her middle, y, period, shake, cloud, last, drift, start }
        // (Over the cleaner and the Library's furniture, under her: she coughs in front of it, as the approved preview.)
        this.g = s.add.graphics().setDepth(D.props + 0.1);
        world.add([this.g]);
        this.man = world.people.add({ id: `${def.id}_cleaner`, who: 'duster', x: def.x, y: def.y, route: 'inside', face: 1,
                                      owned: true, layer: 'back' });
        if (this.man) world.people.place(this.man);
        this.was = null;
    }

    // Where her round is: `q` s into it; the cloud's way along (0 to 1) while it drifts, else null.
    phase(time) {
        const d = this.def, q = ((time / 1000) % d.period + d.period) % d.period;
        const c = q >= d.cloud ? q - d.cloud : q + d.period - d.cloud;
        return { q, k: c < d.last ? c / d.last : null };
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player, P = this.world.people, m = this.man;
        const { q, k } = this.phase(time);
        if (m?.on) {
            const meta = m.meta;
            if (q < d.shake) P.anim(m, 'dust');
            else {
                m.sprite.anims.stop();
                const n = meta.anims.shake;
                m.sprite.setFrame(n[Math.min(n.length - 1, Math.floor((q - d.shake) * (meta.fps.shake ?? 6)))]);
            }
            P.place(m);
        }
        const near = Math.abs(p.x - d.x) < 800 && s.route === 'inside' && Math.abs(p.y - d.y) <= 72;
        const shaking = q >= d.shake;
        if (near && shaking && this.was !== 'shake') sfx.at(d.x, d.y).paperSlide();      // (her duster shaken out: a rustle)
        this.was = shaking ? 'shake' : 'dust';
        this.g.clear();
        if (!near || k === null) return;
        // The cloud: nine soft puffs of pale dust, drifting forward and thinning.
        // (Solid, as the approved preview drew it.)
        const a = 1, t = time / 1000;
        for (let i = 0; i < 9; i++) {
            const cx = d.x - 14 - k * d.drift + (i % 5) * 9;
            const cy = d.y - 50 + Math.floor(i / 5) * 10 + Math.trunc(4 * Math.sin(i + t * 3));
            this.g.fillStyle(DUST, a).fillCircle(Math.round(cx), cy, 6 + (i % 3));
        }
        // In it, on her deck: her coughing fit (a load is spilt). Its box: the puffs' own, while it is still thick.
        if (s.mode !== 'play' || time < (this.hitAt ?? 0) || k > 0.85) return;
        const x0 = d.x - 14 - k * d.drift - 6, x1 = x0 + 36 + 14, top = d.y - 58, bottom = d.y - 32;
        const hx0 = p.x - PLAYER.bodyWidth / 2, hx1 = p.x + PLAYER.bodyWidth / 2;
        if (hx1 < x0 || hx0 > x1 || p.y - PLAYER.bodyHeight > bottom || p.y < top || Math.abs(p.y - d.y) > 60) return;
        this.hitAt = time + 1500;
        if (this.world.carry) return this.world.carryBox.spill(p.x, false, 'dust');
        s.scareContact(x0, 'dust', { ride: this.ride() });
    }

    // Her coughing fit (`thingGag`): her own clip where she stands, facing the way she faced, 1 px under her foot as her
    // own picture is; then her checkpoint, her last frame held through the screen's fade (the user, 2026-12-02, D4: "She
    // doesn't vanish from the screen").
    ride() {
        const s = this.scene;
        let pic = null;
        return {
            play: (done) => {
                const p = s.player;
                pic = s.add.sprite(p.x, p.y + PLAYER.sink, 'her-mishaps').setOrigin(0.5, 1).setFlipX(p.flipX).setDepth(p.depth);
                s.worldLayer.add(pic);
                pic.play('gag-cough');
                pic.once('animationcomplete-gag-cough', () => done());
            },
            show: () => {
                pic?.destroy();
                pic = null;
            },
        };
    }
}

// Deck 6's fill, 75: a deckhand hosing the promenade's planks at its rail, out of her way (she passes in front of him),
// his hose from a brass tap low on the wall aft of him along the planks to his hands; the spray from his nozzle (measured
// in each frame of his clip) onto the planks ahead of him, drawn behind him so that his hose covers where it starts; the
// wet planks on the floor's face, their glints flowing out both ways from where the spray lands. Run onto the water, she
// slips (1, as deck 5's cleaner's wet floor); walked or hopped, nothing. His clip 3 a second, only its frames whose nozzle
// stays within 2 px (the user, 2026-12-02: "even slower, and reduce the moving amplitude"). On the promenade, behind its
// rail as she is; drawn only while she is out there. The approved preview's (docs/part-11-round-3/deck6_preview.py, `d75`).
// (His nozzle's tip in each frame of his `hosing`: px ahead of his middle, the way he faces, and up from the floor.)
const NOZZLE = [[18, 23], [19, 23], [20, 23], [19, 23]];
const HOSE = [0x36803c, 0x1f5428];
export class Hose {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: him, y, tap, tapUp, x0, x1: the water, land }
        const depth = world.depthFor('promenade');
        this.tap = s.add.image(Math.round(def.tap), def.y - def.tapUp, 'things', 'hose-tap').setOrigin(0.5, 1).setDepth(depth);
        this.g = s.add.graphics().setDepth(depth + 0.001);
        // (The water's row on the floor's line over the deck's edge, which hides the lowest row of whoever stands out
        // there (`promenade.edge`), as the approved preview drew it; nobody's feet show on that row.)
        this.edgeRow = s.add.graphics().setDepth(s.DEPTH.exterior + 0.136);
        world.add([this.tap, this.g, this.edgeRow]);
        // (He faces forward, to the planks he hoses.)
        this.man = world.people.add({ id: `${def.id}_deckhand`, who: 'deckhand', x: def.x, y: def.y, route: 'promenade', face: -1, owned: true });
        if (this.man) world.people.place(this.man);
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player, P = this.world.people, m = this.man, g = this.g;
        const on = s.route === 'promenade';
        this.tap.setVisible(on);
        g.clear();
        this.edgeRow.clear();
        if (!on || Math.abs(p.x - d.x) > 800) return;
        if (m?.on) {
            P.anim(m, 'hosing');
            P.place(m);
        }
        const t = time / 1000, y = d.y, a = Math.round(d.x0), b = Math.round(d.x1), land = d.land;
        // The wet planks: on the floor's face, seen a little from above (the user, 2026-12-02: "the water surface has to be
        // higher in order for us to see it between the rail poles", then 2 px lower, its bottom line taken out).
        g.fillStyle(0x609ed6, 1);
        for (let r = y - 5; r <= y; r++) {
            const l = a + (y + 2 - r), rr = b - Math.floor((y + 2 - r) / 2);
            (r === y ? this.edgeRow.fillStyle(0x609ed6, 1) : g).fillRect(l, r, rr - l + 1, 1);
        }
        // Its flow out both ways from where the spray lands ("two directions out of that point").
        for (let i = 0; i < 10; i++) {
            const way = i % 2 ? 1 : -1, reach = way > 0 ? b - 4 - land : land - a - 4;
            const gx = Math.floor(land + way * ((i * 23 + t * 24) % reach)), gy = y - 1 - (i * 3) % 4;
            g.fillStyle(0xe8f6ff, 1).fillRect(gx, gy, 1, 1);
            g.fillStyle(0xe8f6ff, 1).fillRect(gx + way, gy, 1, 1);
        }
        // His hose from the tap's coupling along the planks to his hands' end of it.
        const tapLeft = Math.round(d.tap) - Math.floor(this.tap.width / 2), cx = tapLeft + 12, end = Math.floor(d.x + 31);
        g.fillStyle(HOSE[0], 1).fillRect(end, y - 2, cx - end + 1, 1).fillRect(cx, y - 6, 1, 5);
        g.fillStyle(HOSE[1], 1).fillRect(end, y - 1, cx - end + 1, 1).fillRect(cx + 1, y - 6, 1, 5);
        // The spray: a fan of drops from his nozzle onto the planks ahead of him ("actual water spraying out of the hose").
        const i = m?.on ? Math.max(0, (m.sprite.anims.currentFrame?.index ?? 1) - 1) : 0, [nx, ny] = NOZZLE[i % NOZZLE.length];
        const tx0 = d.x - nx, ty0 = y - ny;
        for (let j = 0; j < 30; j++) {
            const u = (t * 2.2 + j / 30) % 1;
            const sx = Math.trunc(tx0 - u * (tx0 - land) + ((j % 3) - 1) * u * 7);
            const sy = Math.trunc(ty0 - 4 * u + (y - 1 - ty0 + 4) * u * u), al = 1;
            g.fillStyle(0x5494d6, al).fillRect(sx, sy, 2, 1);
            if (j % 3 === 0) g.fillStyle(0xe8f6ff, al).fillRect(sx, sy - 1, 1, 1);
        }
        // Run onto the water: a slip, as on deck 5's wet floor (a load is spilt).
        const onFloor = p.body.blocked.down || p.body.touching.down;
        if (s.mode === 'play' && onFloor && Math.abs(p.y - y) < 3 && p.x > d.x0 && p.x < d.x1 && Math.abs(p.body.velocity.x) > 20
            && time >= (this.hitAt ?? 0)) {
            this.hitAt = time + 1500;
            if (this.world.carry) this.world.carryBox.spill(p.x, false, 'hose');
            else if (s.lungeSafe()) this.world.lunged('hose', p.x);
            else {
                sfx.slip();
                s.scareContact(p.x - Math.sign(p.body.velocity.x) * 10, 'hose');
            }
        }
    }
}

// Deck 6's fill, 76: a reader in his deck chair by the promenade's wall, out of her way; every `period` s a gust flutters
// the top of his paper (his clip `flutter`, 8 a second, straight through) and at its peak a sheet leaves the paper's top,
// comes down to the planks and slides aft along them to `to`, where it lies a moment (`lie` s) and blows away. Under her
// foot as it slides or lies, she slips: the paper rounds' slip (4a, 4b). The approved preview's (`r76`).
// (Where the sheet leaves his paper in his clip's peak frame: px from his middle, up from the floor.)
const SHEET_FROM = [1, 44];
export class Reader {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: his middle, y, period, peak, to, lie }
        this.man = world.people.add({ id: `${def.id}_reader`, who: 'reader6', x: def.x, y: def.y, route: 'promenade', face: 1, owned: true });
        if (this.man) world.people.place(this.man);
        this.sheets = [];
        this.round = null;
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player, m = this.man;
        const on = s.route === 'promenade';
        const t = time / 1000, n = Math.floor(t / d.period), q = t - n * d.period;
        if (m?.on) {
            const f = Math.floor(q * (m.meta.fps.flutter ?? 8)), fr = m.meta.anims.flutter;
            m.sprite.anims.stop();
            m.sprite.setFrame(f < fr.length ? fr[f] : m.meta.stand);
            this.world.people.place(m);
        }
        // A sheet each gust, from its peak.
        if (on && q >= d.peak && this.round !== n && Math.abs(p.x - d.x) < 800) {
            this.round = n;
            sfx.at(d.x, d.y).gust(0.8);
            sfx.at(d.x, d.y).paperSlide();
            const img = s.add.image(d.x + SHEET_FROM[0], d.y - SHEET_FROM[1], 'things', 'reader-sheet').setOrigin(0.5, 1)
                .setDepth(this.world.depthFor('promenade'));
            this.world.add([img]);
            this.sheets.push({ img, t0: t, x0: d.x + SHEET_FROM[0] });
        }
        const slide = d.period - d.peak;
        for (const q2 of [...this.sheets]) {
            const k = Math.min(1, (t - q2.t0) / slide);
            const x = q2.x0 + k * (d.to - q2.x0), up = Math.max(0, Math.trunc(SHEET_FROM[1] * (1 - Math.min(1, k * 2.5)) - 3 * Math.sin(k * 16)));
            q2.img.setPosition(Math.round(x), d.y - up).setVisible(on);
            const left = d.lie - (t - q2.t0 - slide);
            if (k >= 1) q2.img.setAlpha(left < 0.7 && Math.floor(t / 0.09) % 2 ? 0.35 : 1);
            if (left <= 0 || q2.gone) {
                q2.img.destroy();
                this.sheets = this.sheets.filter(o => o !== q2);
                continue;
            }
            // Under her foot, on the planks: she slips (once), as on the paper rounds' sheets.
            // (On the planks: its bob along them is 3 px at the most.)
            if (on && !q2.hit && up <= 3 && k > 0.4 && s.mode === 'play' && !s.isLunging() && Math.abs(p.x - x) < 9 && p.y > d.y - 4
                && Math.abs(p.y - d.y) < 20) {
                q2.hit = true;
                const v = k < 1 ? (d.to - q2.x0) / slide : 0, from = k < 1 ? x - 20 : x;
                const ride = { x, hide: () => { q2.gone = true; q2.img.setVisible(false); } };
                if (this.world.carry) this.world.carryBox.spill(from, false, 'papers', { vx: v, lying: k >= 1 });
                else s.scareContact(from, 'papers', { vx: v, lying: k >= 1, ride });
            }
        }
    }
}
