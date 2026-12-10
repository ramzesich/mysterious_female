// Deck 8's flamingo dad (row 62, part 11's fill; the user, 2026-12-10, every picture and clip approved one by one): a pool dad
// with a pink pool flamingo round his waist walks his stretch of the cabin corridor (153.2 to 157.3 m, past the corridor's
// towel cart, MN) and at his cabin's door (155.6 m) half turns to it, slides his hand into his side pocket, looks down at it and
// fumbles there for his card (MF; the user: "use the half-turned versions at the door"), and walks on. **His towel is on his right shoulder in every view, so nothing of his is
// mirrored**: facing left he has pictures and clips of his own (`-l`, `stand-l`, `turn-l`). Run or jumped into, his ring throws
// her about 1 m back onto her bottom (10g, LW: her `flamingo-walk`, or `flamingo-jump` for a jump into him, gags sheet), the
// ring bobbing; there is no hop over him (the ring is too big: `over` in the data). Her dash through him (rule 30, MI): the
// ring squeaks, he hugs it, and glances back after her if she went past behind him. A tangerine rolls by (the user, "It just
// rolls by, no effect"). With a load near him, or her cry, he turns his back a while, out of her way (the plan's "The vase:
// he turns his back"). His frames are set from one clock, as the polisher's. A `QUEUES` line of one (tools/population.py
// `haz_flamingo_8`, `flamingo`); his pictures: assets/source/people/flamingo-raw/ (setup.py, README.md).

import { Queue } from './hazards.js';
import { FLAMINGO as C, CRY } from '../config.js';
import { sfx } from '../sfx.js';

const here = (s, d) => s.route === (d.route ?? 'inside') && s.mode === 'play' && Math.abs(s.player.y - d.y) < 100;

export class Flamingo extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        this.stage = 'walk';         // 'walk', 'wait' (at an end), 'in' (turning to his door), 'fumble', 'out', 'react', 'back',
                                     // 'held' (stopped where she met his ring), 'ring'
        this.t0 = world.scene.time.now;
        p.x = def.x0 + 6;
        p.dir = 1;
        this.fumbled = false;        // at his door on this pass already
        this.show(p.meta.stand);
    }

    // His door's middle: the cabin door the corridor drew nearest his door's metre.
    door() {
        if (this.doorX !== undefined) return this.doorX;
        const s = this.scene, d = this.def;
        const near = (s.cabinDoorsDrawn ?? []).filter(c => Math.abs(c.y - d.y) < 4)
            .map(c => c.img.x + c.img.width / 2).sort((a, b) => Math.abs(a - d.doorAt) - Math.abs(b - d.doorAt))[0];
        if (near === undefined) return d.doorAt;      // (not drawn yet: asked again next frame)
        return (this.doorX = near);
    }

    // A frame of his, never mirrored (every picture of his has its own way).
    show(frame) {
        const p = this.people[0];
        this.world.people.place(p);
        p.sprite.setFlipX(false);
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
    }

    clip(name) {
        const p = this.people[0], A = p.meta.anims;
        return A[p.dir < 0 ? `${name}-l` : name];
    }

    stand() {
        const p = this.people[0];
        return p.dir < 0 ? this.clip('stand')[0] : p.meta.stand;
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
    }

    browse(dt, time) {
        const s = this.scene, p = this.people[0], d = this.def, her = s.player;
        // (Far off he stands still: on from where he was.)
        if (this.last && time - this.last > 400) this.t0 += time - this.last;
        this.last = time;
        p.moving = 0;
        const t = time - this.t0;
        // A load near him, or her "Excuse me!" with one: his back to her a while, out of her way.
        const loaded = !!this.world.carry && here(s, d) && Math.abs(her.y - d.y) < 60 && Math.abs(her.x - p.x) < C.load;
        if ((loaded || time < (this.criedUntil ?? 0)) && !['react', 'ring', 'held', 'fumble', 'in', 'out', 'back'].includes(this.stage)) {
            this.after = this.stage;
            this.go('back', time);
        }
        if (this.stage === 'held') {
            // (She met his ring: he stops there until she is thrown.)
            this.show(this.stand());
        } else if (this.stage === 'back') {
            this.show(p.meta.back);
            if (!loaded && time >= (this.criedUntil ?? 0) && t > C.backMs) this.go(this.after === 'wait' ? 'wait' : 'walk', time);
        } else if (this.stage === 'react' || this.stage === 'ring') {
            // (Her dash through him: his hug or his glance; her bounce: the ring's bob. Then on as he was.)
            const frames = this.clip(this.react), fps = this.stage === 'ring' ? C.ringFps : C.reactFps;
            const j = Math.floor(t * fps / 1000);
            if (j < frames.length) this.show(frames[j]);
            else this.go(this.after ?? 'walk', time);
        } else if (this.stage === 'in' || this.stage === 'out') {
            // (Half turned to his door, his three-quarter back, before his fumble there and after it.)
            this.show(this.clip('turn')[0]);
            if (t > C.turnMs) {
                if (this.stage === 'in') this.go('fumble', time);
                else this.go('walk', time);
            }
        } else if (this.stage === 'fumble') {
            const frames = this.clip('pocket'), j = Math.floor(t * C.fumbleFps / 1000);
            if (j < frames.length) this.show(frames[j]);
            else this.go('out', time);
        } else if (this.stage === 'wait') {
            this.show(this.stand());
            if (t > this.waitMs) this.go('walk', time);
        } else {
            const frames = this.clip('walk'), step = C.step * C.walkFps * dt;
            const door = this.door(), before = p.x;
            p.x += p.dir * step;
            p.moving = p.dir * C.step * C.walkFps;
            // (At his door once a pass: turned to it, his fumble, and on.)
            if (!this.fumbled && (before - door) * (p.x - door) <= 0) {
                p.x = door;
                this.fumbled = true;
                this.go('in', time);
                this.show(this.clip('turn')[0]);
            } else if (p.x <= d.x0 || p.x >= d.x1) {
                // (At an end he stands a moment and turns round.)
                p.x = Math.max(d.x0, Math.min(d.x1, p.x));
                p.dir = -p.dir;
                this.fumbled = false;
                this.waitMs = Phaser.Math.Between(C.endMs[0], C.endMs[1]);
                this.go('wait', time);
                this.show(this.stand());
            } else this.show(frames[Math.floor(t * C.walkFps / 1000) % frames.length]);
        }
        // (In her way walking or standing on his side; his back turned, at his door or for a load, and his reactions, not.)
        // (In full colour while she bounces off him too, `held` and `ring`, though he no longer holds her: washed the moment she
        // met him he read as fading.)
        p.blocking = ['walk', 'wait', 'held', 'ring'].includes(this.stage);
        if (this.stage === 'walk' || this.stage === 'wait') this.hold(p, time);
    }

    // Run or jumped into: his ring throws her back (10g), the ring bobbing.
    bump(p) {
        const s = this.scene;
        return s.scareContact(p.x, 'flamingo', { vx: p.moving ?? 0, dir: p.dir, ride: this.ride(!s.grounded) });
    }

    // Her bounce, played by him (the ship scene's `thingGag`; the user, 2026-12-10: seamless, no pause, "Let the bounce start from
    // when she is a bit closer to him, especially in mid-jump"): her clip from where she is, its first frame's middle on hers,
    // turned to face him; in a jump at once, from her height in the air (`now`), that height eased away frame by frame to her
    // landing. Its frames `bounceMs` each (her contact frame `contactMs`, the throw's first frames `throwMs`); his ring bobs
    // from the frame she is thrown.
    ride(air) {
        const s = this.scene, w = this.world, p = this.people[0], d = this.def, key = air ? 'jump' : 'walk';
        let pic = null, tick = null;
        return {
            now: air,
            play: (done) => {
                const meta = s.cache.json.get('gags-meta'), spec = meta.flamingo[key], her = s.player;
                const face = p.x >= her.x ? 1 : -1, frames = meta.anims[`flamingo-${key}`], cell = meta.cell, mid = spec.mid;
                // (Her landing: the first frame whose middle drops well down, sat.)
                let land = mid.findIndex((m, i) => i > 0 && m[1] - mid[i - 1][1] > 8);
                if (land < 0) land = mid.length - 1;
                const ms = frames.map((_, i) => i < spec.thrown ? C.contactMs : (C.throwMs[i - spec.thrown] ?? C.bounceMs));
                const ends = ms.map((_, i) => ms.slice(0, i + 1).reduce((a, b) => a + b, 0));
                const col = face > 0 ? mid[0][0] : cell - 1 - mid[0][0];
                // (Her feet now against the clip's first frame's lowest row: in a jump she is that much higher, eased away.)
                const lift = Math.min(0, her.body.bottom - (d.y + mid[0][2] + 1 - meta.floor));
                pic = s.add.sprite(her.x, d.y, 'gags', frames[0]).setOrigin(col / cell, meta.floor / cell).setFlipX(face < 0).setDepth(her.depth);
                w.add([pic]);
                const t0 = s.time.now;
                sfx.at(p.x, d.y).boing();
                this.after = ['walk', 'wait'].includes(this.stage) ? this.stage : 'walk';
                this.go('held', t0);
                tick = () => {
                    const t = s.time.now - t0;
                    let j = 0;
                    while (j < frames.length && ends[j] <= t) j++;
                    if (j >= frames.length) {
                        s.events.off('postupdate', tick);
                        tick = null;
                        done();
                        return;
                    }
                    if (j >= spec.thrown && this.stage === 'held') {
                        // (His ring bobs; he faces the way he was going.)
                        this.react = 'ring';
                        this.go('ring', s.time.now);
                    }
                    if (j === land && !this.landed) {
                        this.landed = true;
                        sfx.at(her.x, d.y).thump();
                    }
                    pic.setFrame(frames[j]);
                    pic.y = Math.round(d.y + lift * Math.max(0, 1 - j / land));
                };
                this.landed = false;
                tick();
                s.events.on('postupdate', tick);
            },
            show: () => {
                if (tick) s.events.off('postupdate', tick);
                tick = null;
                pic?.destroy();
                pic = null;
            },
        };
    }

    // Her cry: only "Excuse me!" with a load turns his back (the plan: "The vase: he turns his back"); her D with her hands free
    // is her dash, and his answer to it is `dashed` (the cry and the dash are one action).
    heard() {
        if (!this.world.carry || !this.world.hears(this.people[0].x, this.def.y)) return;
        this.criedUntil = this.scene.time.now + CRY.startleMs;
    }

    // A tangerine rolls by (the user, "It just rolls by, no effect").
    offered() {
        return false;
    }

    // (For the tests.)
    state() {
        const p = this.people[0];
        return { x: p.x, dir: p.dir, stage: this.stage, blocking: !!p.blocking, door: this.door(), frame: p.sprite.frame.name, flip: p.sprite.flipX };
    }
}
