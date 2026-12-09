// Deck 6's sleepwalker (part 11's third round, rows 85 and 86; the user's plan, 2026-12-03, and every answer after it:
// docs/part-11-round-3-log.md, the section "85 and 86: the sleepwalker, the user's plan"). A middle-aged bald man in green
// plaid pyjamas, the ship's white duvet over his head like a hood, its end dragging, asleep on his feet, arms out. He
// shuffles to and fro on his round (`fwd` to `aft`: forward the user's "A", aft short of the cafe's glass door), turning
// through facing us at each end; his cabin's door (60.9 m) stands ajar in the middle of it, two pillows by it.
//   In her way he is a passenger: run into, the bounce (10f) and her checkpoint; pressed against, held at his side; and
// "She cannot hop him": in the air she is held back and comes down in front of him. Standing in his way, he turns back
// short of her. A tangerine rolls past him ("no effect").
//   Her cry wakes him (as the plan's first answer): a start and a yawn, turned to us; aside 3 s, washed, she passes in
// front; back asleep, and on.
//   His cabin (`room`): E at the alarm clock on his nightstand. "She hits the alarm, it rings loudly, and he enters the
// cabin. The controls are returned when he entered the cabin": it rings `ringMs` and stops by itself; she is held while he
// hurries home awake and yawning (washed, out of her way), in at his door (the corridor's covered by the cabin's picture);
// he comes in through the cabin's door as it swings open ("simultaneously, without a delay"), from behind its right jamb,
// she is hers again; he lies down on his bed and sleeps while she is in the cabin. `outMs` after she has left he
// sleepwalks out of his corridor door (it swings into the cabin, its leaf over him until he is through) and on his round.
//   His frames: the people's sheet (`sleepwalker`), each clip on an 80 px window of its 96 px canvas (`SLEEP.win`); he is
// placed by his axis `b` (the canvas's column 48, the generator's mirror line, so the game's flip and his turn's mirrored
// end agree). His lying down and his doors: tools/build_sleeper.py.

import { PLAYER, SLEEP as S, CRY } from '../config.js';
import { sfx } from '../sfx.js';

const JAMB = 195;              // (the cabin's door's right edge, room px: he comes in from behind it)
const ENTER = 214;             // (his axis as he starts in, room px: his front, 19 px ahead of it, at the jamb as the door opens)
const BED = 113;               // (his axis where his lying down starts, room px)
const NIGHT = 15;
const ROOM_TOP = 128;
const CORRIDOR_DOOR_K = 0.35, CORRIDOR_WALL = 0xe9dfcc;   // (src/highlight.js's `-bg`, WALL)          // (a room's picture stands with its row 128 on the floor: world.js `ROOM.height`)
const KNOCK = 70;             // (px a second: a hop that meets him knocks her back, as the walkers' do)              // (the clock's middle on the nightstand, room px, its foot 30 px over the floor)

export class Sleeper {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { fwd, aft, door, room, roomX0, pillows, y }
        this.b = def.fwd;
        this.dir = 1;
        this.state = 'walk';
        this.t0 = 0;
        this.p = world.people.add({ id: `${def.id}_1`, who: 'sleepwalker', x: def.fwd, y: def.y, route: 'inside', face: 1,
                                    owned: true, dy: S.dy });
        const q = this.p;
        if (q) q.touch = null;
        // His lying down, 160 x 96 in the room's px, its top the room's row 40 (washed with him: one of his pictures).
        const floor = def.y;
        this.lie = s.add.sprite(def.roomX0, floor - ROOM_TOP + 40, 'sleeper-lie', 0).setOrigin(0, 0).setDepth(D.exterior + 0.135).setVisible(false);
        // The cabin's door swinging (over the room's picture, which has it ajar), the corridor's door and its leaf.
        this.cdoor = s.add.sprite(def.roomX0 + 167, floor - ROOM_TOP + 48 - 6, 'sleeper-cdoor', 0).setOrigin(0, 0)
            .setDepth(D.exterior + 0.125).setVisible(false);
        this.corr = s.add.sprite(def.door - 17, floor, 'sleeper-corr', 0).setOrigin(0, 1).setDepth(D.props + 0.001).setVisible(false);
        this.leaf = s.add.sprite(def.door - 17, floor, 'sleeper-leaf', 0).setOrigin(0, 1).setDepth(D.props + 0.06).setVisible(false);
        // The two pillows by his door (/_), behind him.
        this.pillows = s.add.image(def.pillows, floor, 'sleeper-pillows').setOrigin(0.5, 1).setDepth(D.props - 0.01);
        // The alarm clock on his nightstand, and its ringing drawn by rule.
        this.clock = s.add.image(def.roomX0 + NIGHT, floor - 30, 'sleeper-clock').setOrigin(0.5, 1).setDepth(D.exterior + 0.13)
            .setVisible(false);
        this.rings = s.add.graphics().setDepth(D.exterior + 0.131);
        world.add([this.lie, this.cdoor, this.corr, this.leaf, this.pillows, this.clock, this.rings]);
        // (His corridor door swinging is washed as the game washes it at rest, a copy filled with the wall's colour over it:
        // 35% toward the corridor wall, as the cabin doors beside it. The cabin's door needs none: the game's own wash of
        // the room's door, a picture over its box, stays over the frames that swing there.)
        this.washes = [[this.corr, CORRIDOR_DOOR_K, CORRIDOR_WALL],
                       [this.leaf, CORRIDOR_DOOR_K, CORRIDOR_WALL]].map(([o, k, wall]) => {
            const c = s.add.sprite(o.x, o.y, o.texture.key, 0).setOrigin(o.originX, o.originY).setDepth(o.depth + 0.0005)
                .setTintMode(Phaser.TintModes.FILL).setAlpha(k).setVisible(false);
            if (wall !== null) c.setTint(wall);
            world.add([c]);
            return { o, c, wall };
        });
        if (q) q.items.push(this.lie);
        world.things.push({ id: 'sleep_clock', x: def.roomX0 + NIGHT, y: floor, route: def.room, items: [this.clock], reach: 16,
                            interact: () => this.alarm() });
    }

    // The corridor's door as the world built it (its ajar picture), hidden while his own swings in its place.
    doorPic() {
        return this.world.rooms?.[this.def.room]?.outside?.[0] ?? null;
    }

    // E at the clock: it rings; he comes home. (Not while he is home, on his way or in.)
    alarm() {
        const s = this.scene;
        if (['home', 'enter', 'lie', 'sleep'].includes(this.state)) return;
        this.ringUntil = s.time.now + S.ringMs;
        this.ringNext = 0;
        this.go('home');
        this.dir = this.def.door >= this.b ? 1 : -1;
        s.mode = 'scripted';
        s.player.body.setVelocity(0, 0);
        s.pose?.('stand');
        this.held = true;
    }

    go(state) {
        this.state = state;
        this.t0 = this.scene.time.now;
    }

    // His frame of a clip at his axis `b`, facing `dir` (flipped facing forward), `dy` px lower than his frames.
    show(clip, k, flip) {
        const q = this.p, fs = q.meta.anims[clip], a = S.win[clip];
        q.sprite.anims.stop();
        // (Turned by a scale of -1, not flipX: Phaser 4 crops a flipped picture wrong, and he is cut at his doors' jambs.)
        q.sprite.setFrame(fs[Math.max(0, Math.min(fs.length - 1, k))]).setFlipX(false).setScale(flip ? -1 : 1, 1);
        q.sprite.x = this.b + (flip ? 8 - a : a - 8);
        q.sprite.y = this.def.y - S.dy;
        q.x = this.b;
        q.dir = this.dir;
    }

    // Hidden past `right` (world px): behind a door's jamb, in the doorway.
    cutRight(right) {
        const sp = this.p.sprite, fw = sp.frame.width, fh = sp.frame.height;
        if (sp.scaleX < 0) {
            // (Turned: frame column j is drawn at x + 39 - j.)
            const j = Math.max(0, Math.min(fw, Math.round(sp.x + 39 - right)));
            sp.setCrop(j, 0, fw - j, fh);
        } else {
            sp.setCrop(0, 0, Math.max(0, Math.min(fw, Math.round(right - sp.x + 40))), fh);
        }
    }

    // (Walking his round, just ahead of a ride going `dir` at x: it ends there, `Trays.ride`, as at the technician.)
    inPath(x, dir, y) {
        return !!this.p?.blocking && y === this.def.y && (this.b - x) * dir > 0 && Math.abs(this.b - x) < 30;
    }

    heard(cry) {
        const s = this.scene, time = s.time.now;
        if (!['walk', 'turn'].includes(this.state) || time < (this.deafUntil ?? 0)) return;
        if (!this.world.hears(this.b, this.def.y, 'inside')) return;
        this.deafUntil = time + CRY.deafMs;
        this.world.pop(this.b, this.def.y - S.dy - PLAYER.height - 18, 'alert', 1200);
        this.go('wake');
    }

    update(dt, time) {
        const s = this.scene, d = this.def, q = this.p;
        if (!q) return;
        const t = (time - this.t0) / 1000, sp = q.sprite;
        sp.setCrop();
        let blocking = false, room = false;
        this.lie.setVisible(false);
        this.cdoor.setVisible(false);
        this.corr.setVisible(false);
        this.leaf.setVisible(false);
        const door = this.doorPic();
        door?.setVisible(true);
        switch (this.state) {
        case 'walk': {
            blocking = true;
            this.b += this.dir * S.speed * dt;
            const end = this.dir > 0 ? d.aft : d.fwd;
            if ((this.b - end) * this.dir >= 0) { this.b = end; this.go('turn'); }
            else if (this.meets()) this.go('turn');
            this.show('walk', Math.floor(time / 1000 * S.walkFps) % 8, this.dir < 0);
            break;
        }
        case 'turn': {
            blocking = true;
            const k = Math.floor(t * S.turnFps);
            if (k >= 7) { this.dir = -this.dir; this.go('walk'); this.show('walk', 0, this.dir < 0); break; }
            this.show('turn', k, this.dir < 0);
            break;
        }
        case 'wake': {
            const k = Math.floor(t * S.wakeFps);
            if (k >= 12) { this.go('aside'); }
            this.show('wake', k, this.dir < 0);
            break;
        }
        case 'aside':
            if (t * 1000 >= S.asideMs) this.go('doze');
            this.show('aside', 0, this.dir < 0);
            break;
        case 'doze': {
            const k = Math.floor(t * S.dozeFps);
            if (k >= 7) { this.go('walk'); this.show('walk', 0, this.dir < 0); break; }
            this.show('doze', k, this.dir < 0);
            break;
        }
        case 'home': {
            // (Awake, washed, out of her way; hidden once at his door, under the cabin's picture.)
            this.b += this.dir * S.homeSpeed * dt;
            const k = Math.floor(time / 1000 * S.homeSpeed / S.homeStep) % 8;
            this.show('home', k, this.dir < 0);
            if ((this.b - d.door) * this.dir >= 0) {
                this.b = d.roomX0 + ENTER;
                this.dir = -1;
                this.go('enter');
                this.setRoute(d.room);
                if (this.held) { this.held = false; if (s.mode === 'scripted') s.mode = 'play'; }
                // (This frame already his first in the cabin: at its jamb, cut there, its door starting to open; not one
                // frame of him whole at his corridor place, which the cabin's picture now shows.)
                room = true;
                this.show('home', k, true);
                this.cutRight(d.roomX0 + JAMB);
                this.swing(this.cdoor, 0, true);
                if (s.route !== d.room) this.cdoor.setVisible(false);
            }
            break;
        }
        case 'enter': {
            room = true;
            this.b -= S.homeSpeed * dt;
            const k = Math.floor(time / 1000 * S.homeSpeed / S.homeStep) % 8;
            this.show('home', k, true);
            this.cutRight(d.roomX0 + JAMB);
            this.swing(this.cdoor, t, this.b > d.roomX0 + JAMB - 40);
            if (s.route !== d.room) this.cdoor.setVisible(false);    // (only in his cabin's view)
            if (this.b <= d.roomX0 + BED) { this.b = d.roomX0 + BED; this.go('lie'); }
            break;
        }
        case 'lie': case 'sleep': {
            room = true;
            const k = this.state === 'lie' ? Math.floor(t * S.lieFps) : 10;
            if (this.state === 'lie' && k >= 10) this.go('sleep');
            sp.setVisible(false);
            this.lie.setFrame(Math.min(10, k)).setY(d.y - ROOM_TOP + 40 + this.dropOf(k)).setVisible(s.route === d.room);
            // (Asleep while she is in his cabin; out again `outMs` after she has left it.)
            if (this.state === 'sleep') {
                if (s.route === d.room) this.leftAt = null;
                else if ((this.leftAt ??= time) && time - this.leftAt >= S.outMs) {
                    this.leftAt = null;
                    this.setRoute('inside');
                    this.b = d.door + 18;
                    this.dir = -1;
                    this.go('out');
                }
            }
            break;
        }
        case 'out': {
            this.b -= S.speed * dt;
            this.show('walk', Math.floor(time / 1000 * S.walkFps) % 8, true);
            this.cutRight(d.door + 11);
            this.swing(this.corr, t, this.b > d.door - 37, door);
            this.leaf.setFrame(this.corr.frame.name).setVisible(true);
            if (this.b < d.door - 17) blocking = true;
            // (On his round once his door has swung back to ajar behind him: `swingMs` past the frame's left edge.)
            if (this.b < d.door - 37 - S.speed * S.swingMs / 1000 - 2) this.go('walk');
            break;
        }
        }
        if (!['lie', 'sleep'].includes(this.state)) sp.setVisible(q.on && (!room || s.route === d.room));
        q.blocking = blocking;
        q.leg = this.state;
        this.ring(time);
        this.clock.setVisible(s.route === d.room);
        for (const w of this.washes) {
            w.c.setFrame(w.o.frame.name).setVisible(w.o.visible);
        }
        if (blocking) this.hold(time);
    }

    // A door swinging open with him (`swingMs`) and back to ajar once he is clear of it (`open` false), over the picture
    // that has it ajar (`under`, hidden meanwhile).
    swing(pic, t, open, under = null) {
        const n = 4;
        if (open) this.swungAt = t;
        const opening = Math.min(1, t * 1000 / S.swingMs);
        const closing = open ? 0 : Math.min(1, (t - (this.swungAt ?? t)) * 1000 / S.swingMs);
        const k = Math.round(n * opening * (1 - closing));
        pic.setFrame(k).setVisible(true);
        under?.setVisible(false);
    }

    // His lying down set as his standing is where his feet are on the floor (3 px), not at all on the bed: by frame.
    dropOf(k) {
        return k < 6 ? 3 : k === 6 ? 2 : 0;
    }

    setRoute(route) {
        const q = this.p, D = this.scene.DEPTH;
        q.route = route;
        q.washAt = null;
        q.sprite.setDepth(route === 'inside' ? D.props + 0.05 : D.exterior + 0.135);
        q.on = this.world.people.shown(q);
    }

    // The alarm: it rings `ringMs`, shaking a px each way, its rings drawn by rule, and stops by itself.
    ring(time) {
        const g = this.rings.clear(), on = time < (this.ringUntil ?? 0);
        const x0 = this.def.roomX0 + NIGHT, y0 = this.def.y - 30;
        const shake = on ? (Math.floor(time / 50) % 2 ? 1 : -1) : 0;
        this.clock.setX(x0 + shake);
        if (!on) return;
        if (time >= (this.ringNext ?? 0)) {
            this.ringNext = time + 600;
            sfx.at(x0, this.def.y, this.def.room).alarmClock();
        }
        if (this.scene.route !== this.def.room) return;
        const big = Math.floor(time / 100) % 2;
        g.lineStyle(1, 0xf9c22b, 1);
        for (const r of big ? [5, 8] : [7, 10]) g.beginPath().arc(x0, y0 - 7, r, Math.PI * 1.1, Math.PI * 1.9).strokePath();
    }

    // Standing in his way on his floor, she makes him turn back short of her (a walker never walks into her standing).
    meets() {
        const her = this.scene.player, d = this.def;
        if (this.scene.route !== 'inside' || Math.abs(her.y - d.y) > 4 || Math.abs(her.body.velocity.x) > 20) return false;
        const ahead = (her.x - this.b) * this.dir;
        return ahead > 0 && ahead < S.stopShort + S.half + S.ahead;
    }

    // In her way: run into, the bounce and her checkpoint; pressed against or come at in the air, held at his side.
    hold(time) {
        const s = this.scene, her = s.player, d = this.def;
        if (s.mode !== 'play' || s.route !== 'inside' || Math.abs(her.y - d.y) > 80) return;
        const dx = her.x - this.b, side = dx === 0 ? (her.flipX ? 1 : -1) : Math.sign(dx);
        const reach = PLAYER.bodyWidth / 2 + S.half + (side === this.dir ? S.ahead : 0);
        if (Math.abs(dx) >= reach) return;
        // (In her dash she is through him: the user, 2026-12-09, "the NPC's should be passable on dash".)
        if (s.lungeSafe()) return;
        const onFloor = her.y > d.y - 6;
        // (Met in the air: knocked back as the walkers knock her, 70 px a second away from him, and she comes down in front
        // of him; her landing is not a run into him.)
        if (!onFloor) this.knockedUntil = time + 600;
        if (onFloor && time > (this.knockedUntil ?? 0) && time > (this.bouncedAt ?? 0) && her.body.velocity.x * -dx > 0
            && Math.abs(her.body.velocity.x) > 20) {
            this.bouncedAt = time + 1500;
            if (s.scareContact(this.b, 'passenger', { vx: this.p.blocking ? this.dir * S.speed : 0, dir: this.dir })) return;
        }
        const to = this.b + side * reach;
        her.body.x += to - her.x;
        her.x = to;
        if (!onFloor) her.body.velocity.x = side * KNOCK;
        else if (her.body.velocity.x * side < 0) her.body.velocity.x = 0;
        if (time > (this.bumpAt ?? 0)) {
            this.bumpAt = time + 1500;
            sfx.at(this.b, d.y).grumble();
        }
    }
}
