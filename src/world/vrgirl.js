// The Arcade's girl boxing in a VR headset (deck 7's play-test, 7; the user, 2026-12-07: GD, HK, HP). Her round: she marches along with
// her fists up, throws two punches ahead and a third round behind her, and bends over, catching her breath, washed, when Bumbusik
// slips by (`puff`); the next goes the other way. Her planted foot stays where it is: her walk and her punches move her on by what it
// goes back in each frame (the user: "Why is she sliding?"). A punch, or bumping into her while her fists are up: facing her,
// 41, thrown back onto her bottom (the jogger's throw to its landing, then the funnel stairway's last scene, her head swaying under the
// butterflies: the user's HV); her back to her, 41b, the jogger's shove onto her belly. The girl jumps for joy, sure she has won, until
// her checkpoint. A hop over her head is clear at any time. A tangerine comes at her fists: punched right back; in the breather she eats
// it, her headset up. Her cry: a breather at once. Until the catch. A `QUEUES` line of one (tools/population.py `haz_vrgirl_7`,
// `vrgirl`). Her pictures: tools/build_vrgirl.py.

import { Queue } from './hazards.js';
import { VRGIRL as C, GAGS } from '../config.js';
import { sfx } from '../sfx.js';

const FLURRY = C.flurry.reduce((n, [, ms]) => n + ms, 0);
const CYCLE = C.step[C.step.length - 1];                // px a round of her walk carries her
const ROUNDS = C.step.length - 1;                       // its frames

export class VrGirl extends Queue {
    constructor(world, def) {
        super(world, def);
        const p = this.people[0];
        p.until = def.until;        // (else the people's own refresh shows her again after the catch)
        this.stage = 'walk';        // 'walk', 'swing', 'puff', 'win'
        this.t0 = world.scene.time.now;
        this.way = -1;
        this.base = def.x1;         // where this stage began
        this.rounds = C.rounds;     // how many rounds of her walk this time
        this.k = 0;                 // her flurry's frame
        this.gag = null;            // Bumbusik's, while it plays
        this.hitAt = 0;
        p.x = def.x1;
        p.dir = -1;
        world.people.place(p);
    }

    go(stage, time) {
        this.stage = stage;
        this.t0 = time;
        this.base = this.people[0].x;
    }

    // Off on another walk, toward the end that is further: as many whole rounds of it as leave room for her punches.
    off(time) {
        const d = this.def, x = this.people[0].x;
        this.way = d.x1 - x > x - d.x0 ? 1 : -1;
        this.fit();
        this.go('walk', time);
    }

    fit() {
        const d = this.def, x = this.people[0].x, room = this.way > 0 ? d.x1 - x : x - d.x0;
        this.rounds = Math.max(0, Math.min(C.rounds, Math.round((room - C.push[C.push.length - 1]) / CYCLE)));
    }

    set(frame, x = this.people[0].x) {
        const p = this.people[0];
        p.x = x;
        p.sprite.anims.stop();
        p.sprite.setFrame(frame);
        this.world.people.place(p);
        p.sprite.x = Math.round(x);
    }

    browse(dt, time) {
        const p = this.people[0], A = p.meta.anims, d = this.def;
        // (Far off she stands still: on from where she was.)
        if (this.last && time - this.last > 400) this.t0 += time - this.last;
        this.last = time;
        // (Her wash in the breather: 24% toward the Arcade's own wall, as its props, the approved preview.)
        p.washAt = { x: p.x, k: C.wash, wall: C.wall };
        p.moving = 0;
        if (this.busy(p, time)) {
            this.ate = true;
            return;
        }
        if (this.ate) {
            // (Eaten: a little breather more.)
            this.ate = false;
            this.stage = 'puff';
            this.t0 = time - C.puffMs + C.afterMs;
        }
        const t = time - this.t0;
        if (this.stage === 'walk') this.walk(p, A, t, time);
        if (this.stage === 'swing') this.swing(p, A, time - this.t0, time);
        if (this.stage === 'puff') this.puff(p, A, time - this.t0, time);
        if (this.stage === 'win') this.win(p, A, time - this.t0);
        p.blocking = this.stage !== 'puff';
        if (p.blocking && this.stage !== 'win') this.touch(p, time, d);
    }

    walk(p, A, t, time) {
        // (A tangerine come at her: a punch at it where she is, then on.)
        if (this.jab) {
            const u = time - this.jab;
            if (u < C.jabMs) return this.set(A.swing[u < 120 ? 2 : u < 210 ? 3 : 4]);
            this.t0 += u;
            t -= u;
            this.jab = 0;
        }
        p.dir = this.way;
        const j = Math.floor(t * C.walkFps / 1000);
        if (j >= this.rounds * ROUNDS + (this.rounds ? 0 : 6)) {
            p.x = this.base + this.way * this.rounds * CYCLE;
            return this.go('swing', time);
        }
        if (t < C.turnMs) return this.set(p.meta.front);
        if (!this.rounds) return this.set(p.meta.stand);
        this.set(A.walk[j % ROUNDS], this.base + this.way * (Math.floor(j / ROUNDS) * CYCLE + C.step[j % ROUNDS]));
    }

    swing(p, A, t, time) {
        let at = 0, k = C.flurry.length - 1;
        for (const [i, [, ms]] of C.flurry.entries()) {
            if (t < at + ms) { k = i; break; }
            at += ms;
        }
        const f = C.flurry[k][0];
        if (f !== this.k && C.out[f]) sfx.at(p.x, this.def.y).whoosh();
        this.k = f;
        p.dir = this.way;
        this.set(A.swing[f], this.base + this.way * C.push[f]);
        if (t >= FLURRY) {
            this.k = 0;
            this.go('puff', time);
        }
    }

    puff(p, A, t, time) {
        if (t >= C.puffMs) return this.off(time);
        const P = A.puff, j = Math.floor(t / 100);
        // (Down into it, panting to and fro, up again.)
        this.set(C.puffMs - t < 200 ? P[1] : j < 5 ? P[j + 1] : P[6 + [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1][Math.floor((t - 500) / 125) % 12]]);
    }

    // The punch that caught her, seen through, then jumping for joy, until Bumbusik is back at her checkpoint.
    win(p, A, t) {
        const s = this.scene;
        if (t < C.punchMs) return this.set(A.swing[(this.behind ? [11, 12, 13] : [2, 3, 4])[t < 120 ? 0 : t < 220 ? 1 : 2]]);
        if (!this.cheered) {
            this.cheered = true;
            p.dir = this.face;
            sfx.at(p.x, this.def.y).cheer();
        }
        this.set(A.win[3 + Math.floor((t - C.punchMs) / 1000 * 12) % 12]);
        if (t > 1500 && s.mode === 'play' && !s.scareFrom && !s.gagPending) this.go('puff', s.time.now);
    }

    // Is Bumbusik in a punch's reach, or bumped into her?
    touch(p, time, d) {
        const s = this.scene, her = s.player, up = d.y - her.y;
        if (s.mode !== 'play' || s.route !== 'inside' || s.gagPending || s.holding || s.viewing || time < this.hitAt || time < (this.graceUntil ?? 0)) return;
        if (up < -4 || up > C.over) return;
        const dx = her.x - p.x, ahead = dx * this.way, out = this.stage === 'swing' ? C.out[this.k] : 0;
        // (In a jump only what is drawn: over her fists she is clear of them, over her head of her.)
        const fist = up <= C.fistUp && (out > 0 ? ahead > 0 && ahead <= C.reach : out < 0 && ahead < 0 && -ahead <= C.back);
        if (!fist && Math.abs(dx) > C.body) return;
        this.hitAt = time + 1500;
        // (Punched, whatever she was at: ahead of her or, the third, behind.)
        const side = Math.sign(dx) || -this.way;
        this.behind = out < 0 && side === -this.way;
        this.face = side;
        if (!this.behind) this.way = side;
        p.dir = this.way;
        this.jab = 0;
        if (this.world.carry) {
            this.world.carryBox.spill(p.x, false, 'vrgirl');
        } else {
            const front = (p.x - her.x) * (her.flipX ? -1 : 1) >= 0;
            if (!s.scareContact(p.x, front ? 'vrgirl' : 'vrgirlBack', front ? { ride: this.ride() } : {})) return;
        }
        sfx.at(p.x, d.y).headBonk();
        this.cheered = false;
        this.go('win', time);
    }

    // --- Her gag (41, `thingGag`) -------------------------------------------------------------------

    ride() {
        const s = this.scene;
        return {
            play: done => {
                const h = s.player, pic = s.add.sprite(h.x, h.y, 'gags', 0).setDepth(h.depth), dir = Math.sign(h.x - this.people[0].x) || -this.way;
                s.worldLayer.add(pic);
                const way = Math.abs(s.stopShort(h.x, h.x + dir * GAGS.vrpunch.way, h.y, 12) - h.x) / GAGS.vrpunch.way;
                this.gag = { t0: s.time.now, x: h.x, y: h.y, dir, way, pic, done };
                h.setFlipX(dir > 0);
                this.showGag(s.time.now);
            },
            show: () => this.tidy(),
        };
    }

    showGag(time) {
        const s = this.scene, g = this.gag, G = GAGS.vrpunch, m = s.cache.json.get('gags-meta'), u = time - g.t0;
        g.pic.setFlipX(g.dir > 0);
        if (u < G.airMs) {
            // Off her feet, back, to the clip's landing (each seated frame nearer the floor's level).
            const j = Math.min(7, 1 + Math.floor(u * 14 / 1000));
            g.pic.setFrame(m.anims['jog-bowled'][j]).setOrigin(0.5, m.floor / m.cell)
                .setPosition(Math.round(g.x + g.dir * g.way * G.fly * u / G.airMs), g.y + (j < 4 ? 1 : 3));
            return;
        }
        if (!g.down) {
            g.down = true;
            sfx.thump();
        }
        g.pic.setFrame(m.anims['stairs-dazed'][Math.floor((u - G.airMs) / 110) % 8]).setOrigin(0.5, m.stairs.foot[1] / m.cell)
            .setPosition(Math.round(g.x + g.dir * g.way * G.way), g.y + 1);
        if (u > G.airMs + G.dazedMs && !g.ended) {
            g.ended = true;
            g.done();
        }
    }

    tidy() {
        this.gag?.pic.destroy();
        this.gag = null;
    }

    respawned() {
        this.tidy();
        if (this.stage === 'win') this.go('puff', this.scene.time.now);
    }

    // --- What comes at her ---------------------------------------------------------------------------

    // Her cry: a breather at once.
    heard() {
        if (!this.world.hears(this.people[0].x, this.def.y) || !['walk', 'swing'].includes(this.stage) || this.people[0].eating) return;
        this.jab = 0;
        this.go('puff', this.scene.time.now);
    }

    // A tangerine: in her breather eaten; else, coming at her, punched back the way it came.
    offered(t) {
        const s = this.scene, p = this.people[0], d = this.def, b = t.img.body, time = s.time.now;
        if (this.gone || !p.on) return false;
        if (this.stage === 'puff') {
            // (Her hand out to the side it comes from.)
            const was = p.dir;
            p.dir = Math.sign(t.img.x - p.x) || was;
            if (super.offered(t)) return true;
            p.dir = was;
            return false;
        }
        if (this.stage === 'win' || t.resting || time < (t.punchedAt ?? 0) + 500) return false;
        const side = Math.sign(t.img.x - p.x) || this.way;
        if (b.velocity.x * side > -20 || !s.loose.near(t, p.x + side * C.fistX, d.y - 22, 14, 34)) return false;
        t.punchedAt = time;
        b.setVelocity(side * C.punchV[0], C.punchV[1]);
        t.pickableAt = Math.min(t.pickableAt, time);
        sfx.at(p.x, d.y).bonk();
        if (this.stage === 'walk') {
            // (A punch at it where she is, turned to it, and on from there.)
            this.way = side;
            this.fit();
            this.go('walk', time);
            this.jab = time;
        }
        return false;
    }

    // --- Each frame ----------------------------------------------------------------------------------

    update(dt, time) {
        super.update(dt, time);
        if (this.gag) this.showGag(time);
    }

    // (For the tests.)
    state() {
        const p = this.people[0], g = this.gag;
        return { x: p.x, dir: p.dir, stage: this.stage, k: this.k, way: this.way, blocking: !!p.blocking, gone: !!this.gone, eating: !!p.eating, jab: !!this.jab,
                 gag: g && { down: !!g.down, at: [g.pic.x, g.pic.y], dir: g.dir } };
    }
}
