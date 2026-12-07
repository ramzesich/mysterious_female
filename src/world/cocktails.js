// Magnum's cocktail waiter (deck 7; part 11's third round, row 32 made over, the user, 2026-12-06 and 07: "A waiter will
// serve cocktails between these two tables. The waiter is a bouncer, tangerine rolls past him. When he is serving (his
// back to the screen), he is passable"). A `QUEUES` line of one (tools/population.py `haz_cocktails_7`, `cocktails`):
// his round, his stops, the hold at his side and the grace after a door are the Queue's (src/world/hazards.js). Run into,
// her built bounce (35: `GAGS.cocktails`) and what is his: **"he bounces her and his tray flies off on top of her head, the
// glasses shatter on the floor"**, one behind her and one behind him, the tray on her head until her checkpoint; **from
// behind, "similar gag, just without a tray on her head. The tray just continues its trajectory and end on the floor,
// like the glasses"**. Meanwhile he scratches his head (the user: "let's generate him scratching his head, when the tray
// flies off his hand"), his frames set from one clock here. The pictures: tools/build_magnums.py.

import { Queue } from './hazards.js';
import { COCKTAILS as C, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

// From a to b by k (0 to 1), up to `top` (the y of its highest) on the way, as a thing thrown.
function arc(a, b, top, k) {
    const up = Math.sqrt(Math.max(0, a.y - top)), down = Math.sqrt(Math.max(0, b.y - top)), u = k * (up + down) - up;
    return { x: a.x + (b.x - a.x) * k, y: top + u * u };
}

export class Cocktails extends Queue {
    constructor(world, def) {
        super(world, def);
        this.gag = null;            // { t0, p, dir, front, ... } while the tray is off his hand
        this.struck = false;        // hit in the air, her gag to come as she lands: he stands
        // (Out of her way, washed more than Magnum's 8%: the user, 2026-12-07, "Add a little wash to him when he's serving the
        // tables and is passable".)
        for (const p of this.people) p.washBy = C.washBy;
    }

    bump(p) {
        const id = this.scene.scareContact(p.x, 'cocktails', { vx: p.moving ?? 0, dir: p.dir, ride: { hide: () => this.fly(p), show: () => this.tidy() } });
        if (id && !this.gag) this.struck = true;
        return id;
    }

    // Running at him on her feet she meets his tray, or his back, where the gag has her; else (over him, past him, stood
    // against him) the line's own reach.
    hold(p, time) {
        const s = this.scene, her = s.player, dx = her.x - p.x, v = her.body.velocity.x;
        const meets = s.grounded && time > (this.graceUntil ?? 0) && time > (this.bouncedAt ?? 0) && v * -dx > 0 && Math.abs(v) > 20;
        this.def.reach = meets ? (dx * p.dir > 0 ? C.meet.front : C.meet.back) - PLAYER.bodyWidth / 2 : undefined;
        super.hold(p, time);
    }

    // Off his hand: where everything comes down, by which side of him she is on.
    fly(p) {
        const s = this.scene, d = this.def, her = s.player, M = s.cache.json.get('magnums-meta');
        this.tidy();
        const dir = p.dir, front = (her.x - p.x) * dir >= 0, face = her.flipX ? -1 : 1, y = d.y;
        const from = { x: p.x + dir * C.palm[0], y: y - C.palm[1] };
        const depth = her.depth + 0.002;
        const pic = (key, frame) => {
            const img = s.add.sprite(from.x, from.y, key, frame).setDepth(depth);
            s.worldLayer.add(img);
            return img;
        };
        // (Her head as she sits: the bounce's last frame, its sprite `GAGS.cocktails.her` px behind her middle.)
        const head = { x: her.x - face * C.head[0], y: her.y - C.head[1] };
        const g = this.gag = {
            t0: s.time.now, p, dir, front, from, M,
            tray: pic('magnums-bits', 0),
            to: front ? head : { x: p.x + dir * C.ahead.tray, y: y - M.trayH / 2 + 1 },
            at: front ? C.head : C.ahead,
            landed: false,
            glasses: ['red', 'green'].map((name, i) => ({
                name, img: pic('magnums-bits', M[name]), dx: dir * (i ? 4 : -3), smashed: false,
                to: { x: front ? (i ? head.x + dir * C.by.her : p.x - dir * C.by.him) : p.x + dir * C.ahead[name], y: y - 4 },
                top: y - (front ? C.by : C.ahead).tops[i],
            })),
        };
        sfx.at(p.x, y).whoosh();
        this.draw(g.t0);
    }

    // Put away as she is back at her checkpoint, the tray in his hand again.
    tidy() {
        const g = this.gag;
        this.struck = false;
        if (!g) return;
        g.tray.destroy();
        for (const q of g.glasses) q.img.destroy();
        this.gag = null;
        g.p.waitUntil = this.scene.time.now + 600;
    }

    respawned() { this.tidy(); }

    update(dt, time) {
        const s = this.scene;
        if (this.struck && !this.gag && !s.gagPending) this.struck = false;
        if (!this.gag && !this.struck) return super.update(dt, time);
        const p = this.people[0];
        p.moving = 0;
        p.blocking = true;          // (in his colours: src/highlight.js; she is not held at his side, `hold` is not called)
        if (this.gag) this.draw(time);
        else {
            p.sprite.anims.stop();
            p.sprite.setFrame(p.meta.stand);
        }
        this.world.people.place(p);
    }

    draw(time) {
        const g = this.gag, d = this.def, M = g.M, t = (time - g.t0) / 1000, p = g.p;
        const trayS = g.front ? C.landS : C.aheadS, floor = d.y;
        // His hand empty, up to the back of his head, scratching on.
        const A = p.meta.anims.scratch, k = Math.floor(t * C.scratchFps);
        p.sprite.anims.stop();
        p.sprite.setFrame(A[k < A.length ? k : C.scratchFrom + (k - C.scratchFrom) % (A.length - C.scratchFrom)]);
        // The tray: turning over in the air, then flat: on her head, or on the floor with a small hop.
        if (t < trayS) {
            const q = arc(g.from, g.to, floor - (g.front ? C.trayTop : C.aheadTop), t / trayS);
            const turn = Math.floor((g.front ? 2 : 1.5) * M.turns * t / trayS);
            g.tray.setPosition(Math.round(q.x), Math.round(q.y)).setFrame(((g.dir < 0 ? turn : -turn) % M.turns + M.turns) % M.turns);
        } else {
            if (!g.landed) {
                g.landed = true;
                if (g.front) sfx.at(g.to.x, g.to.y).headBonk();
                sfx.at(g.to.x, g.to.y).trayClang();
            }
            const h = Math.min(1, (t - trayS) / C.hopS);
            const x = g.front ? g.to.x : g.to.x + g.dir * 5 * h, y = g.to.y - (g.front ? 0 : 16 * h * (1 - h));
            g.tray.setPosition(Math.round(x), Math.round(y)).setFrame(0);
        }
        // The glasses: by quarter turns in the air, then each smashed where it comes down, its pieces left lying.
        for (const q of g.glasses) {
            if (t < C.smashS) {
                const a = arc({ x: g.from.x + q.dx, y: g.from.y - 4 }, q.to, q.top, t / C.smashS), quarter = Math.floor(t / C.quarterS) % 4;
                q.img.setPosition(Math.round(a.x), Math.round(a.y)).setFrame(M[q.name] + quarter);
                continue;
            }
            if (!q.smashed) {
                q.smashed = true;
                q.img.setTexture('magnums-smash', 0).setOrigin(0.5, 1).setPosition(Math.round(q.to.x), floor + 1);
                sfx.at(q.to.x, floor).crash();
            }
            q.img.setFrame((q.name === 'green' ? M.smash : 0) + Math.min(M.smash - 1, Math.floor((t - C.smashS) * C.smashFps)));
        }
    }

    // (For the tests.)
    state() {
        const g = this.gag, p = this.people[0];
        return { x: p.x, dir: p.dir, blocking: !!p.blocking, serving: !!p.lookUntil, frame: p.sprite.frame.name, struck: this.struck,
                 gag: g && { front: g.front, landed: g.landed, tray: [g.tray.x, g.tray.y], smashed: g.glasses.filter(q => q.smashed).length, at: g.glasses.map(q => q.img.x) } };
    }
}
