// Deck 8 forward's conga line (part 11's third round, row 52; the user, 2026-12-09: docs/part-11-round-3-log.md, the
// section "52: the conga line"). Three party guests in paper hats (JM, JR, one height), each with their hands on the
// shoulders of the one ahead, the leader's up, do the conga to and fro along the stretch: three steps and a kick, at a
// walk. At each end the line snakes round (JV): the leader turns through facing us and walks back past the others on our
// side of them, and each follows the leader's own trail.
//   She is swept in (JQ), a nuisance, not a hit: walking into the last kid from behind, she takes its shoulders and goes
// with the line, stepping in time (`her-conga`), to the stretch's end; as the line turns there she lets go, a dizzy shake
// (`her-conga-shake`), and is hers again. Coming at it head-on, the line snakes round in front of her, 40 px short, as a
// walker turns short of her (docs/people-rules.md 19), and walks away her way: she takes the tail as it goes (the user:
// "she grabs the last kid and is carried forward in her own direction to the stretch's end"). Pressed against a kid
// otherwise, she is held at its side; over their heads she is clear.
//   A tangerine: the leader catches it; the line stops and the three share it, their backs to us, then go on.
//   Gone with the catch, as the party's balloons.

import { CONGA as C, PLAYER } from '../config.js';
import { sfx } from '../sfx.js';

const KIDS = ['conga_bowtie', 'conga_yellow', 'conga_dungarees'];

export class Conga {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x0, x1 (the stretch), y (the floor), route }
        this.meta = s.cache.json.get('people-meta')?.people ?? {};
        this.ok = KIDS.every(k => this.meta[k]);
        this.her = s.cache.json.get('her-meta').anims;
        this.far = D.props + 0.05;      // (walking one way: behind her, as the people are)
        this.near = D.props + 0.06;     // (walking back after a turn: on our side of the others, still behind her, as the approved
                                        // animatic had her in front of the fold as she lets go)
        this.kids = this.ok ? KIDS.map(k => {
            const sp = s.add.sprite(def.x0, def.y + 1, 'people', this.meta[k].stand).setOrigin(0.5, 1).setDepth(this.far);
            world.add([sp]);
            return sp;
        }) : [];
        // The leader's trail, a point every px he walks: [x, dir, lane, the turn's angle or null].
        this.ends = [def.x0 + C.rad, def.x1 - C.rad];
        this.x = (this.ends[0] + this.ends[1]) / 2;
        this.dir = -1;
        this.lane = 0;
        this.turn = null;
        this.trail = [];
        for (let i = C.gap * 2 + 60; i > 0; i--) this.trail.push([this.x - this.dir * i, this.dir, this.lane, null]);
        this.trail.push([this.x, this.dir, this.lane, null]);
        this.carry = 0;
        this.t = 0;                      // (the step's own clock, s: paused while they share a tangerine)
        this.state = 'dance';            // dance, share
        this.she = null;                 // null, 'on' (in the line), 'shake'
        this.freeUntil = 0;
    }

    gone() { return this.world.cond('flag:catch'); }

    here() {
        const s = this.scene, p = s.player;
        return s.route === this.def.route && Math.abs(p.y - this.def.y) < 60;
    }

    // A place on the leader's trail, px behind him.
    at(back) {
        return this.trail[Math.max(0, this.trail.length - 1 - Math.round(back))];
    }

    // The leader walks a px: on along the stretch, or round a turn (a half circle on the floor's depth, `rad` px out past
    // where it begins), at an end or where she stands in his way (`turnAt`).
    walk(turnAt) {
        if (!this.turn) {
            const end = this.dir < 0 ? this.ends[0] : this.ends[1];
            if (this.dir * (this.x - end) >= 0 || turnAt) this.turn = { th: 0, x0: this.x, d0: this.dir };
        }
        if (this.turn) {
            const t = this.turn;
            t.th += 1 / C.rad;
            if (t.th >= Math.PI) {
                this.turn = null;
                this.dir = -t.d0;
                this.x = t.x0;
                this.lane = 1 - this.lane;
            } else this.x = t.x0 + t.d0 * C.rad * Math.sin(t.th);
        } else this.x += this.dir;
        this.trail.push([this.x, this.dir, this.lane, this.turn ? this.turn.th : null]);
        if (this.trail.length > 600) this.trail.splice(0, this.trail.length - 600);
    }

    // Each kid at its place on the trail: its frame (the step, or turned to us in a turn's middle, or its back while they
    // share), its facing, its depth.
    draw() {
        const step = Math.floor(this.t * C.fps) % 8;
        this.kids.forEach((sp, i) => {
            const [x, d, lane, th] = this.at(i * C.gap), m = this.meta[KIDS[i]];
            const face = th === null || th <= Math.PI / 2 ? d : -d;
            let frame = m.anims.conga[step];
            if (this.state === 'share') frame = m.back;
            else if (th !== null && th > Math.PI / 3 && th < 2 * Math.PI / 3) frame = m.front;
            sp.setFrame(frame).setFlipX(face < 0).setPosition(Math.round(x), this.def.y + 1);
            sp.setDepth((lane ? this.near : this.far) - i * 0.001);
        });
    }

    update(dt, time) {
        if (!this.ok) return;
        const s = this.scene, p = s.player, d = this.def;
        const gone = this.gone();
        this.kids.forEach(k => k.setVisible(!gone));
        if (gone) {
            if (this.she) this.letGo(true);
            return;
        }
        if (this.state === 'share') {
            if (time >= this.shareUntil) this.state = 'dance';
            this.draw();
            return;
        }
        // Standing or walking in his way on the floor, ahead of the leader: he turns 40 px short of her.
        const onFloor = this.here() && Math.abs(p.body.bottom - d.y) < 3;
        // (In her dash she passes through them, people-rules 29; the user, 2026-12-09: "We just pass them". No turn for her.)
        const ahead = !this.she && onFloor && !this.turn && !s.lungeSafe?.() && this.dir * (p.x - this.x) > 0 && Math.abs(p.x - this.x) < C.short;
        this.t += dt;
        this.carry += C.speed * dt;
        while (this.carry >= 1) {
            this.carry -= 1;
            this.walk(ahead);
        }
        this.draw();
        this.herPart(time);
    }

    // Her part, after the line has stepped: in it, letting go, held at a kid's side, or taking the tail.
    herPart(time) {
        const s = this.scene, p = s.player, d = this.def;
        if (this.she === 'on') {
            const [x, dir] = this.at(this.back), tail = this.at(2 * C.gap);
            // (The line turns at the stretch's end: she lets go there, going her way.)
            if (tail[3] !== null) return this.letGo();
            p.body.reset(Math.round(x), p.y);
            p.setFlipX(dir < 0);
            const fs = this.her.conga;
            p.setFrame(fs[Math.floor(this.t * C.herFps) % fs.length]);
            return;
        }
        if (this.she === 'shake') {
            const fs = this.her['conga-shake'], i = Math.floor((time - this.shook) / 1000 * C.shakeFps);
            if (i < fs.length) p.setFrame(fs[i]);
            else {
                this.she = null;
                s.mode = 'play';
                s.pose?.('stand');
            }
            return;
        }
        if (s.mode !== 'play' || !this.here() || time < this.freeUntil) return;
        if (p.body.bottom < d.y - C.over) return;          // (over their heads)
        // (In her dash she passes through them: neither taken into the line nor held; the user, 2026-12-09: "We just pass them".)
        if (s.lungeSafe?.()) return;
        const tail = this.at(2 * C.gap), [tx, tdir, , tth] = tail;
        const gap = (tx - p.x) * tdir, vx = p.body.velocity.x;
        // Walking into the last kid from behind, on her feet, with nothing in her hands: she takes its shoulders.
        if (tth === null && gap > 0 && gap <= C.herGap + 4 && vx * tdir > 20 && Math.abs(p.body.bottom - d.y) < 3 && !this.world.carry) {
            return this.join(gap);
        }
        // Against any of them otherwise: held at its side.
        const reach = PLAYER.bodyWidth / 2 + C.reach;
        for (let i = 0; i < 3; i++) {
            const kx = this.at(i * C.gap)[0], dx = p.x - kx;
            if (Math.abs(dx) >= reach) continue;
            const side = dx === 0 ? (p.flipX ? 1 : -1) : Math.sign(dx);
            const to = kx + side * reach;
            p.body.x += to - p.x;
            p.x = to;
            if (p.body.velocity.x * side < 0) p.body.velocity.x = 0;
            if (time > (this.grumbleAt ?? 0)) {
                this.grumbleAt = time + 1500;
                sfx.at(kx, d.y).giggle();
            }
            break;
        }
    }

    // In the line: held (scripted), her place on the trail `gap` px behind the tail.
    join(gap) {
        const s = this.scene, p = s.player;
        this.she = 'on';
        this.back = 2 * C.gap + Math.max(C.herGap, gap);
        s.mode = 'scripted';
        p.anims.stop();
        p.body.setVelocity(0, 0);
        sfx.at(p.x, this.def.y).giggle();
    }

    // Let go: a dizzy shake where she stands (`now`: at once, hers again).
    letGo(now = false) {
        const s = this.scene, p = s.player;
        this.freeUntil = s.time.now + C.grace;
        if (now) {
            this.she = null;
            s.mode = 'play';
            s.pose?.('stand');
            return;
        }
        this.she = 'shake';
        this.shook = s.time.now;
        p.body.setVelocity(0, 0);
    }

    // A tangerine within the leader's reach: he catches it, the line stops and the three share it, backs to us.
    offered(t) {
        const s = this.scene, d = this.def;
        if (!this.ok || this.gone() || this.state !== 'dance' || this.she || this.turn) return false;
        if (!s.loose.near(t, this.x, d.y - 26, 12, 30, d.route)) return false;
        const img = s.loose.claim(t);
        s.tweens.add({ targets: img, alpha: 0, duration: 300, onComplete: () => img.destroy() });
        this.state = 'share';
        this.shareUntil = s.time.now + C.share;
        sfx.at(this.x, d.y).take();
        return true;
    }

    state_() {
        return { x: this.x, dir: this.dir, turn: !!this.turn, she: this.she, state: this.state,
                 kids: this.kids.map(k => [Math.round(k.x), k.flipX ? -1 : 1, k.depth > this.far + 0.005 ? 1 : 0]) };
    }
}
