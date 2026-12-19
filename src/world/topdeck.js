// Region 8, "Top deck + funnel" (GAME_DESIGN.md §6.1.3, docs/population.md deck 12, the roof, the
// funnel and §6.8): deck 12's own things (the old lady's are src/world/oldlady.js, the
// basketballs out of the sports court, Teppanyaki's flares, the gulls on the bow), the funnel's
// (gusts and circling gulls on its stairway, the horn, the telescope), and the region's part of
// the story, mixed into the Story: the old lady's mojito, the engineer's coffee, the horn and what
// it sets off (the security officer drops his card, the old lady bolts and leaves her parasol and
// her book, the gulls leave the bow, Bumbot runs for it), the engineer's book, the court's quirk.
// Places come from maps/world.json (`topdeck`).

import { PLAYER, GAGS, FLARE, HAND_OVER, HORN_FISTS, HORN_REST, COURT_SHOT, SCOPE } from '../config.js';
import { sfx } from '../sfx.js';
import { Shuffleboard } from './shuffle.js';
import { rumble, rumbleNow } from '../rumble.js';
import { t } from '../lang.js';
import { writeSave } from '../save.js';
import { Gusts, PerchGull, windsock } from './outside.js';
import { OldLady } from './oldlady.js';

const M = 48;
// A funnel gull's dive, px a second on average (speeding up as it comes): a fraction slower than the
// 470 its old dive from just over her head made (the user, 2026-11-18).
const FUNNEL_DIVE = 320;
const near = (s, x, y, dx = 900, dy = 320) => Math.abs(s.player.x - x) < dx && Math.abs(s.player.y - y) < dy;
// She is on the deck whose floor is y (in the air over it too). A thing drawn over her layer that belongs to a deck is
// drawn only then: from the deck under it, it showed through that deck's closed side (the court's ball, 2026-11-19).
const onDeck = (s, y) => s.player.y <= y + 4 && s.player.y > y - 140;
const onFloor = body => body.blocked.down || body.touching.down;

// The roof's edge the technical ladder goes up behind (`build`, below): px down to deck 12's back wall, and its colours, as the game draws them there.
const ROOF_EDGE = { h: 25, roof: 0xe8eaec, ceiling: 0xeae2d3 };

// The engineer's coffee (`engineerCoffee`): px she stands before him; the frame of `take` the cup leaves her saucer in, of `back` it is
// on it again; his book in `give`: from the frame, [px ahead of his middle, px up from his foot] of its edge nearer him and its top.
const ENGINEER = { stand: 32, lifts: 5, sets: 4, book: [[6, [4, 46]], [7, [13, 46]]] };

// The sushi chef's trade (§4 2.1, thing 7, the user's, 2026-11-20): a tangerine for Bumbot's tin of sardines (his
// flamingo since 2026-12-02, `sardine-tin` and `tin` by name).
// Measured in his built frames (px ahead of his middle, px up from his feet, facing east; the old master's since
// 2026-12-18, `assets/source/people/sushi-raw/clips.py` prints them): his palm's top at the end of `take` (the tangerine sits on it) and
// through `take-back`, his fist in `catch` (the tangerine behind it) and through `catch-back`, the tin's left and its
// bottom in `give`'s last frame (the world's tin, `thing:sardine-tin`, takes over there exactly); `under`: lower than that it is behind the case.
// She stands `spot` px before him, on his front, to hand it over.
const SUSHI = {
    id: 'amb_sushi_chef', item: 'keep_sardines', keep: 'keep:cat:sardines', spot: 48, reach: 58,
    palm: [24, 42], palmBack: [[24, 42], [24, 38], [17, 33], [12, 20], [12, 20]],
    fist: [[14, 66], [14, 66], [14, 68], [14, 66], [14, 66], [14, 66], [14, 66]], fistBack: [[14, 66], [9, 33], [8, 20], [8, 20]], under: 28,
    tin: { left: 19, w: 10, bottom: 35 },     // (Bumbot's flamingo since 2026-12-02, its legs hanging off his hand)
    // A throw that reaches him: within `hitX` px of his middle, between `top` and `low` px over his feet
    // (above the glass case: the case itself is not him).
    hitX: 22, top: 80, low: 38,
};

// Basketballs on the sports court (population: `haz_balls`), each hoop's own player shooting at it (the user,
// 2026-11-19: "place two different basketball players on either side ... and make them throw the balls through their
// respective rings"; `tools/build_court.py`). A round of `period` s, the two hoops half a round apart: the jump shot
// (its wind-up is the tell), the ball from the hand up through the ring, down, bouncing twice along the walk toward
// its player and lying at their feet ("Bonked" from the throw until it lands the second time); they pick it up (the ball the game's until
// their hands take it), dribble, and shoot again. Everything is a function of the round's clock. The ball in their
// hands is washed as they are: the game's ball turns to and from its washed picture at the hand-overs.
const SHOT_FPS = 12, IDLE_FPS = 4, PICK_FPS = 10, DRIB_FPS = 10;
const FLIGHT = 0.6, DROP = 0.26, PICK = 3.2;
export class Balls {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x: the hoop, y, dir, reach, period, offset }
        this.rim = { x: def.x + def.dir * 24, y: def.y - 93 };
        this.x0 = this.rim.x + def.dir * 8;
        this.restX = this.x0 + def.dir * def.reach;
        // The player: facing the hoop, the ball lying at their toes at the rest spot.
        const m = s.cache.json.get('court-meta');
        this.m = m;
        this.who = def.dir > 0 ? 'man' : 'woman';
        this.face = -def.dir;
        const rc = m.ball[this.who].rest[0];
        this.player = s.add.sprite(this.restX, def.y, 'court', m.anims[this.who].shoot[0])
            .setOrigin((this.face < 0 ? m.cell - 1 - rc : rc) / m.cell, (m.feet + 1) / m.cell)
            .setFlipX(this.face < 0).setDepth(D.props + 0.03);
        const [cx, cy] = m.ball[this.who].release;
        this.release = { x: this.restX + this.face * (cx - rc), y: def.y - 1 - (m.feet - cy) };
        this.tR = (m.release - 1) / SHOT_FPS;
        this.ball = s.add.image(this.rim.x, this.rim.y, 'shipart', 'basketball').setDepth(D.player + 0.03).setVisible(false);
        this.ballLt = s.add.image(this.rim.x, this.rim.y, 'shipart', 'basketball-lt').setDepth(D.player + 0.031).setVisible(false);
        this.shadow = s.add.ellipse(this.rim.x, def.y - 1, 10, 3, 0x2e222f, 0.4).setDepth(D.props + 0.01).setVisible(false);
        world.add([this.player, this.ball, this.ballLt, this.shadow]);
        // (Through the ring: behind the hoop's own picture, its rim's front and net drawn over it.)
        const hoop = [...s.children.list, ...(s.worldLayer?.list ?? [])]
            .find(o => o.frame?.name?.startsWith?.('basketball-hoop') && Math.abs(o.x - def.x) < 48 && Math.abs(o.y - def.y) < 160);
        this.behind = hoop ? hoop.depth - 0.001 : D.props;
        this.hitAt = 0;
        this.turn = null;
        this.sounded = {};      // (not `heard`: every mover's `heard()` answers her cry)
        // (`hold`: once she stands with the ball after her dribble she keeps it, her round stopped there, while the
        // court's secret has its ball in the air at her hoop: `lag`, the ms her round has stood.)
        this.hold = false;
        this.lag = 0;
        this.last = null;
    }

    // A lobbed tangerine coming down through the rim: it scores, a cheer, and it comes down again
    // (docs/plan-three-uses.md §2).
    offered(t) {
        const s = this.scene, r = this.rim, b = t.img.body;
        if (!t.thrown || !t.lob || t.scored || b.velocity.y <= 0 || Math.abs(t.img.x - r.x) > 8 || Math.abs(t.img.y - r.y) > 8) return false;
        t.scored = true;
        b.velocity.x *= 0.2;
        sfx.at(r.x, r.y).swish();
        sfx.at(r.x, r.y).cheer(1.4);
        this.world.sparkle(r.x, r.y + 6, 0xfbff86);
        return false;
    }

    // In a lunge she meets the ball: headed up and over, it comes down at its player's feet.
    lunged(kind, fromX) {
        const s = this.scene, d = this.def;
        if (kind !== 'ball' || !this.ball.visible || !this.turn || this.turn.off || Math.abs(this.ball.x - fromX) > 12) return false;
        sfx.at(this.ball.x, this.ball.y).bounce();
        this.away('headed', s.time.now, this.ball.x, d.y - 5 - this.ball.y, 0, false);
        return true;
    }

    // The ball sent off its way (off her in a hit, or headed in a lunge), back at its player's feet by the pick-up.
    away(kind, time, x, h, dir, front) {
        const T = this.turn, P = this.def.period;
        const at = this.clock(time);
        const o = { kind, at, x, h, dir, front };
        if (kind === 'rebound') {
            o.land = x + dir * 60;
            o.rest = Math.min(at + 0.6 + Math.abs(this.restX - o.land) / 120, P - 1.1);
        } else o.rest = Math.min(at + 0.7, P - 1.1);
        T.off = o;
        T.pickAt = Math.max(PICK, o.rest + 0.15);
    }

    clock(time) {
        return ((time - this.lag) / 1000 + this.def.offset) % this.def.period;
    }

    // Where in her round she stands holding the ball (after her dribble, or her pick-up when no dribble fits).
    holdAt() {
        const pk = this.turn.pickAt;
        return pk + 1.6 <= this.def.period ? pk + 1.6 : pk + 0.8;
    }

    // Where the ball is `t` s into the round: { x, h: px over the floor, lt: how washed (0 to 1), behind, hits,
    // rest } or null while it is in the player's hands.
    at(t) {
        const d = this.def, T = this.turn, grab = T.pickAt + (this.m.grab - 1) / PICK_FPS;
        if (t >= grab) return null;
        const washed = Math.max(0, Math.min(1, (t - (grab - 0.2)) / 0.2));
        const o = T.off;
        if (o && t >= o.at) {
            const k = t - o.at;
            if (o.kind === 'rebound') {
                if (k < 0.6) {
                    const u = k / 0.6;
                    return { x: o.x + (o.land - o.x) * u, h: o.h * (1 - u) + 4 * (o.front ? 30 : 40) * u * (1 - u), lt: 0 };
                }
                const u = Math.min(1, (t - o.at - 0.6) / Math.max(0.01, o.rest - o.at - 0.6));
                return { x: o.land + (this.restX - o.land) * u, h: 0, lt: washed, rest: u >= 1 };
            }
            const u = Math.min(1, k / Math.max(0.01, o.rest - o.at));
            return { x: o.x + (this.restX - o.x) * u, h: o.h * (1 - u) + 4 * 34 * u * (1 - u), lt: washed, rest: u >= 1 };
        }
        if (t < this.tR) return null;
        let k = t - this.tR;
        const drop = d.y - this.rim.y - 5, from = { x: this.release.x, h: d.y - 5 - this.release.y };
        if (k < FLIGHT) {
            // Up from the hand and down into the ring.
            const u = k / FLIGHT, peak = drop + 30;
            const h = u < 0.6 ? from.h + (peak - from.h) * (1 - (1 - u / 0.6) ** 2) : peak + (drop - peak) * ((u - 0.6) / 0.4) ** 2;
            return { x: from.x + (this.rim.x - from.x) * u, h, lt: Math.max(0, 1 - k / 0.2), hits: true };
        }
        k -= FLIGHT;
        // (Down through the net at the speed it came down into the ring (its flight's last 0.4 a parabola of 30 px),
        // falling faster, onto the walk.)
        const v = 2 * 30 / (0.4 * FLIGHT), g = 2 * (drop - v * DROP) / DROP ** 2;
        if (k < DROP) {
            const h = Math.max(0, drop - v * k - g * k * k / 2);
            return { x: this.rim.x + d.dir * 8 * (k / DROP), h, lt: 0, hits: true };
        }
        k -= DROP;
        const R = this.restX - this.x0;
        // (It hits her from the throw until it comes down on the walk the second time (the user, 2026-11-19): its first
        // hop, not the second or its roll.)
        const hop = (t0, len, hh, xa, xb, hits) => {
            const v = (k - t0) / len;
            return { x: this.x0 + R * (xa + (xb - xa) * v), h: 4 * hh * v * (1 - v), lt: 0, hits };
        };
        if (k < 0.56) return hop(0, 0.56, 44, 0, 0.5, true);
        if (k < 0.98) return hop(0.56, 0.42, 22, 0.5, 0.82, false);
        if (k < 1.4) return { x: this.x0 + R * (0.82 + 0.18 * ((k - 0.98) / 0.42)), h: 0, lt: washed };
        return { x: this.restX, h: 0, lt: washed, rest: true };
    }

    // The player's frame `t` s into the round.
    frame(t) {
        const A = this.m.anims[this.who], P = this.def.period, pk = this.turn.pickAt;
        if (t < 12 / SHOT_FPS) return A.shoot[1 + Math.floor(t * SHOT_FPS)];
        if (t < pk) return A.idle[Math.floor((t - 12 / SHOT_FPS) * IDLE_FPS) % 4];
        if (t < pk + 0.8) return A.pick[1 + Math.floor((t - pk) * PICK_FPS)];
        if (t < pk + 1.6 && pk + 1.6 <= P) return A.dribble[1 + Math.floor((t - pk - 0.8) * DRIB_FPS)];
        return A.shoot[0];
    }

    // A sound once a round, at its moment.
    once(key, t, at, play) {
        const n = this.turn.n;
        if (t >= at && this.sounded[key] !== n) {
            this.sounded[key] = n;
            play();
        }
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player;
        const last = this.last ?? time;
        this.last = time;
        if (!near(s, d.x, d.y, 700, 200) || !onDeck(s, d.y)) {
            this.ball.setVisible(false);
            this.ballLt.setVisible(false);
            this.shadow.setVisible(false);
            return;
        }
        if (this.hold && this.turn && this.clock(time) >= this.holdAt() && this.clock(last) >= this.holdAt()) this.lag += time - last;
        const t = this.clock(time), n = Math.floor(((time - this.lag) / 1000 + d.offset) / d.period);
        if (this.turn?.n !== n) this.turn = { n, pickAt: PICK, off: null };
        this.player.setFrame(this.frame(t));
        const q = this.at(t);
        this.ball.setVisible(!!q);
        this.ballLt.setVisible(!!q && q.lt > 0);
        this.shadow.setVisible(!!q);
        // (The swish through the net, each time it comes down on the walk, the dribble's bounce.)
        if (!this.turn.off) {
            this.once('toss', t, this.tR, () => sfx.at(this.release.x, this.release.y).toss());
            this.once('swish', t, this.tR + FLIGHT, () => sfx.at(this.rim.x, this.rim.y).swish());
            for (const [i, b] of [this.tR + FLIGHT + DROP, this.tR + FLIGHT + DROP + 0.56, this.tR + FLIGHT + DROP + 0.98].entries()) {
                this.once(`bounce${i}`, t, b, () => sfx.at(q ? q.x : this.restX, d.y).bounce());
            }
        }
        const pk = this.turn.pickAt;
        if (pk + 1.6 <= d.period) this.once('dribble', t, pk + 0.8 + 0.3, () => sfx.at(this.restX, d.y).bounce());
        if (!q) return;
        const y = d.y - 5 - q.h;
        // (In the ring and its net, behind the hoop's picture: its rim's front and the net over it. Above the rim it is
        // in front of the board, which stands over the net.)
        const inNet = Math.abs(q.x - this.rim.x) < 12 && y > this.rim.y + 1 && y < d.y - 62;
        const depth = inNet ? this.behind : s.DEPTH.player + 0.03;
        this.ball.setPosition(q.x, y).setAngle((q.x * 6) % 360).setDepth(depth);
        this.ballLt.setPosition(q.x, y).setAngle((q.x * 6) % 360).setDepth(depth + 0.001).setAlpha(q.lt);
        this.shadow.setPosition(q.x, d.y - 1).setAlpha(Math.max(0.15, 0.45 - q.h / 200));
        if (!q.hits || this.turn.off || s.mode !== 'play' || s.route !== 'inside' || time < this.hitAt) return;
        const hit = Math.abs(p.x - q.x) < PLAYER.bodyWidth / 2 + 5 && y > p.y - PLAYER.height - 3 && y < p.y + 2 && Math.abs(p.y - d.y) < 80;
        if (!hit) return;
        this.hitAt = time + 1500;
        sfx.bounce();
        if (this.world.carry) return this.world.carryBox.spill(q.x, false, 'ball');
        // (In her face, the side she faces, as the scenario reads it (14a): it bounces back off her, away in front of
        // her; on the back of her head (14b) it pops up higher and on over her as she goes down: the same way. Then it
        // rolls to its player's feet.)
        const face = p.flipX ? -1 : 1;
        this.away('rebound', time, q.x, q.h, face, (q.x - p.x) * face > 0);
        s.scareContact(q.x, 'ball');
    }
}

// A teppanyaki grill's flare (population: `haz_flare`): the chef's flourish, sparks on the plate,
// and a ball of flame over the counter and the way past it for a second: "Singed" (a tray is
// spilled; with nothing in her hands, her gag: `ride()`). With no one near, the two grills take
// turns by their clock. **The chef answers her coming** (the user, 2026-11-18: run past a clock's
// flare, it went up behind her): she runs at a quiet grill and his flourish starts so that the flame
// is up as she gets there (`FLARE`); stopped at the flourish, she lets it flare and passes in the
// lull after it (`coolMs`).
export class Flare {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, half, period, on, offset, chef }
        this.g = s.add.graphics().setDepth(D.player + 0.04);
        // (Its glow on the wall behind, by the flame's own size: `tall`.)
        const tall = def.tall ?? 1;
        // (A pan's, on a restaurant's dark wall, is round: the grills' rectangle showed there as a lit box. A grill's, on Teppanyaki's dark wall since 2026-12-18,
        // in rings one in another, so that it has no edge.)
        const rings = def.tall ? 1 : 7;
        this.glows = Array.from({ length: rings }, (_, i) => s.add.ellipse(def.x, def.y - 58 * tall - (def.up ?? 31) + 31, (def.half * 2 + 70 * tall) * (1 - i * 0.1), 110 * tall * (1 - i * 0.1), 0xf9c22b, 0).setDepth(D.decor + 0.3));
        this.glow = { setFillStyle: (c, a) => this.glows.forEach(o => o.setFillStyle(rings > 1 ? 0xf79617 : c, rings > 1 ? a * 0.28 : a)) };
        // (The smoke that wraps her, 19: over her and over the flame.)
        this.sg = s.add.graphics().setDepth(D.player + 0.05);
        world.add([this.g, ...this.glows, this.sg]);
        this.hitAt = 0;
        // (When the next flourish starts, ms of the scene's clock: the clock's own first, as the
        // grills took turns before, `offset` s apart; and when the lull after the last one ends.)
        const lead = (((def.period - def.on - FLARE.tellS - def.offset) % def.period) + def.period) % def.period;
        this.next = s.time.now + lead * 1000;
        this.coolUntil = 0;
    }

    // Her cry startles the chef: his next flare comes late (not one already alight).
    heard() {
        const s = this.scene, d = this.def;
        const now = s.time.now;
        if (!this.world.hears(d.x, d.y) || this.phase(now)[0] === 'on') return;
        this.next = Math.max(this.next, now) + FLARE.lateMs;
        this.coolUntil = Math.max(this.coolUntil, now + FLARE.lateMs);
        const chef = this.world.people.byId[d.chef];
        if (chef?.on) this.world.pop(chef.x, chef.y - (chef.dy ?? 0) - PLAYER.height - 6, 'alert', 1000);
    }

    // 19, the ship scene's `thingGag` (`gags` sheet, tools/build_gags.py): a puff of black smoke
    // wraps her where the flame caught her, and under it she jumps back out of its reach (`back` px
    // past it, `slideMs`; doors and walls stop her) and is in her soot picture; it thins (`clearMs`):
    // her face black, her hair on end and singed; she blinks, a wisp of smoke curling off her hair,
    // and coughs out a puff of smoke; then her checkpoint.
    ride() {
        const s = this.scene, d = this.def, p = s.player, g = GAGS.flare;
        return {
            play: (done) => {
                const m = s.cache.json.get('gags-meta');
                const dir = p.flipX ? -1 : 1, side = Math.sign(p.x - d.x) || -dir;
                const pic = s.add.sprite(p.x, d.y, 'gags', m.anims['flare-blink'][0])
                    .setOrigin(0.5, m.floor / m.cell).setFlipX(dir < 0).setDepth(p.depth);
                this.world.add([pic]);
                this.pic = pic;
                const x0 = pic.x, end = s.stopShort(x0, d.x + side * (d.half + g.back), d.y, 16);
                this.smoke = { x: x0, t: 0 };
                // (Drawn at once: she is in her soot picture from this very frame.)
                this.drawSmoke(this.sg.clear());
                sfx.yelpHot();
                let t = 0;
                s.time.delayedCall(g.coverMs + g.clearMs * 0.6 + g.holdSootMs, () => {
                    pic.play('gags-flare-blink');
                    pic.once('animationcomplete-gags-flare-blink', () => {
                        pic.play('gags-flare-cough');
                        s.time.delayedCall(g.coughAtMs, () => sfx.at(pic.x, d.y).herCough());
                        pic.once('animationcomplete-gags-flare-cough', () => done());
                    });
                });
                s.script = (dt) => {
                    t += dt * 1000;
                    const u = Math.min(1, t / g.slideMs);
                    pic.x = x0 + (end - x0) * (1 - (1 - u) * (1 - u));
                    this.smoke.x = x0 + (pic.x - x0) * 0.7;
                    this.smoke.t = t;
                    p.x = pic.x;
                };
            },
            show: () => {
                this.pic?.destroy();
                this.pic = null;
                this.smoke = null;
            },
        };
    }

    // The smoke round her (19): thick to `coverMs`, a few embers in it, then thinning and rising over
    // `clearMs`.
    drawSmoke(g) {
        const b = this.smoke, G = GAGS.flare;
        if (!b) return;
        const k = Math.max(0, (b.t - G.coverMs) / G.clearMs);
        if (k >= 1) return;
        const a = 1 - k * k, y = this.def.y;
        // (Three columns of five over her, her hair on end and all, so that nothing of her shows.)
        for (let i = 0; i < 15; i++) {
            const ox = (i % 3 - 1) * 15 + ((i * 7) % 5) - 2, oy = 8 + Math.floor(i / 3) * 17 + ((i * 11) % 5);
            const r = 13 + ((i * 13) % 5) + k * 8;
            g.fillStyle(i % 4 ? 0x3e3546 : 0x625565, a)
                .fillCircle(b.x + ox * (1 + k * 0.6), y - oy - k * 26 + Math.sin(b.t / 200 + i) * 2, r);
        }
        if (b.t > G.coverMs) return;
        for (let i = 0; i < 6; i++) {
            const e = (b.t / G.coverMs + i * 0.17) % 1;
            g.fillStyle(i % 2 ? 0xf9c22b : 0xf79617, 1 - e)
                .fillRect(b.x + Math.sin(i * 2.3) * (14 + e * 12), y - 30 - i * 9 - e * 18, 2, 2);
        }
    }

    onPlate(g, time, env, top) {
        const d = this.def;
        for (const [colour, alpha, sx, high] of [[0xe83b3b, 1, 1, 54], [0xf79617, 0.9, 0.82, 43], [0xf9c22b, 0.95, 0.62, 31], [0xfbff86, 1, 0.38, 19]]) {
            g.fillStyle(colour, alpha);
            for (let i = 0; i < 9; i++) {
                const f = (i - 4) / 4, lick = Math.sin(time / 55 + i * 1.9), r = d.plate * sx * 0.24;
                const x = d.x + f * (d.plate * sx - r), h = Math.max(3, high * (1 - Math.abs(f) ** 1.7 * 0.62 + lick * 0.08) * env);
                // A tongue: a round foot cut level on the plate, its sides drawn in to a point.
                const b = top + 1, m = Math.min(r, h * 0.45);
                g.fillPoints([[-r * 0.8, 0], [-r, -m * 0.55], [-r * 0.82, -m * 1.1], [-r * 0.66, -h * 0.76], [lick * 1.5, -h], [r * 0.66, -h * 0.76], [r * 0.82, -m * 1.1], [r, -m * 0.55], [r * 0.8, 0]].map(([u, v]) => ({ x: x + u, y: b + v })), true);
            }
        }
    }

    // 'calm', 'tell' (how far into it, 0-1) or 'on' (0-1).
    phase(time) {
        const d = this.def, t = (time - this.next) / 1000;
        if (t >= 0 && t < FLARE.tellS) return ['tell', t / FLARE.tellS];
        if (t >= FLARE.tellS && t < FLARE.tellS + d.on) return ['on', (t - FLARE.tellS) / d.on];
        return ['calm', 0];
    }

    update(dt, time) {
        const s = this.scene, d = this.def, p = s.player, g = this.g.clear();
        this.drawSmoke(this.sg.clear());
        // (A flare over: the lull, and the clock's next one.)
        if (time >= this.next + (FLARE.tellS + d.on) * 1000) {
            const end = this.next + (FLARE.tellS + d.on) * 1000;
            this.coolUntil = Math.max(this.coolUntil, end + FLARE.coolMs);
            this.next = end + (d.period - d.on - FLARE.tellS) * 1000;
        }
        if (!near(s, d.x, d.y, 700, 200) || !onDeck(s, d.y)) return;
        let [phase, k] = this.phase(time);
        // She runs at the quiet grill: the flourish starts now if the flame, once up, would meet her
        // as she gets to it (her speed, the flourish and the flame's rise: `riseS`). Not once she is
        // nearer than `nearK` of that: the flame would go up behind her.
        if (phase === 'calm' && time >= this.coolUntil && s.mode === 'play' && s.route === 'inside' && Math.abs(p.y - d.y) < 60) {
            const v = p.body?.velocity.x ?? 0, gap = Math.abs(p.x - d.x) - (d.half - 8);
            if (Math.abs(v) > 20 && Math.sign(v) === Math.sign(d.x - p.x) && gap <= Math.abs(v) * (FLARE.tellS + FLARE.riseS) && gap >= Math.abs(v) * (FLARE.tellS + FLARE.riseS) * FLARE.nearK) {
                this.next = time;
                [phase, k] = this.phase(time);
            }
        }
        // (`up`: the plate the flame stands on, px over the floor: a grill's, or the pan of La Cucina's waiter on deck
        // 5; `tall`: its height against a grill's.)
        const tall = d.tall ?? 1, top = d.y - (d.up ?? 31);
        if (phase === 'calm') {
            this.told = false;
            this.glow.setFillStyle(0xf9c22b, 0);
            // A little steam off the plate.
            const a = (time / 900) % 1;
            g.fillStyle(0xffffff, 0.5 * (1 - a)).fillRect(d.x - 6 + Math.sin(time / 300) * 2, top - 4 - a * 14, 2, 3);
            return;
        }
        if (phase === 'tell') {
            if (!this.told) {
                this.told = true;
                const chef = this.world.people.byId[d.chef];
                if (chef?.on && chef.state !== 'acting') this.world.people.play(chef, 'flourish');
                sfx.at(d.x, d.y).tick();
            }
            this.glow.setFillStyle(0xf9c22b, 0.1 * k);
            for (let i = 0; i < 7; i++) {
                const a = (time / 260 + i * 0.37) % 1;
                g.fillStyle(i % 2 ? 0xfbff86 : 0xf9c22b, 1 - a).fillRect(d.x + Math.sin(i * 2.4) * 14 + a * Math.sin(i) * 8, top - a * (10 + i * 3), 2, 2);
            }
            return;
        }
        // The flame: up fast, hanging, and gone.
        const env = k < 0.18 ? k / 0.18 : k > 0.75 ? Math.max(0, (1 - k) / 0.25) : 1;
        this.glow.setFillStyle(0xf9c22b, 0.22 * env);
        // (`plate`: half the hot plate, px. A grill's flame stands on it, every tongue's foot on the plate and none past its ends: the user, 2026-12-18, "The flame is misplaced";
        // it hung by its middle and reached half way down the counter.)
        if (d.plate) this.onPlate(g, time, env, top);
        const w = d.half * env, cy = top - 23 * tall;
        const blob = (colour, alpha, sx, sy, dy) => {
            if (d.plate) return;
            g.fillStyle(colour, alpha);
            for (let i = 0; i < 9; i++) {
                const f = (i - 4) / 4, lick = Math.sin(time / 55 + i * 1.9) * 7;
                g.fillEllipse(d.x + f * w * sx * 0.8, cy + (dy + Math.abs(f) * 14 + lick * 0.4) * tall, w * sx * 0.55, (62 - Math.abs(f) * 26 + lick) * sy * env * tall);
            }
        };
        blob(0xe83b3b, 0.85, 1, 1, 0);
        blob(0xf79617, 0.9, 0.8, 0.82, 5);
        blob(0xf9c22b, 0.95, 0.6, 0.62, 10);
        blob(0xfbff86, 1, 0.36, 0.4, 15);
        if (k < 0.1 && !this.lit) {
            sfx.at(d.x, d.y).flare();
            // (`guests`: what those at the grill do at every flame: the girl cheers, her dad leans back.)
            for (const [id, clip] of Object.entries(d.guests ?? {})) { const q = this.world.people.byId[id]; if (q?.on && q.state === 'idle') this.world.people.play(q, clip); }
        }
        this.lit = k < 0.9;
        if (env < 0.7 || s.mode !== 'play' || s.route !== 'inside' || time < this.hitAt) return;
        if (Math.abs(p.x - d.x) > d.half - 8 || Math.abs(p.y - d.y) > 90 || p.y < d.y - 100) return;
        this.hitAt = time + 1500;
        if (this.world.carry) this.world.carryBox.spill(d.x, false, 'flare');
        else s.scareContact(d.x, 'flare', { ride: this.ride() });
    }
}

// The funnel's wind and its gulls (population: `gust_funnel`, `gull_funnel`). On the stairway a
// gust is no time to climb: moving in one she loses her footing and slides back down the flight.
// Two gulls circle the lattice; every so often, in a lull, one marks her on the stairs and comes
// down at the spot: "Swooped", unless she has moved on.
export class FunnelWind {
    constructor(world, def, gusts) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;
        this.gusts = gusts;
        const f = world.data.funnel;
        this.centre = { x: (f.shoulder[0] + f.head[0]) / 2 - 70, y: (f.shoulder[1] + f.head[1]) / 2 - 90 };
        this.gulls = Array.from({ length: def.gulls }, (_, i) => {
            const sprite = s.add.image(this.centre.x, this.centre.y, 'things', 'gull-up').setDepth(D.player + 0.34);
            world.add([sprite]);
            return { sprite, i, x: this.centre.x, y: this.centre.y };
        });
        this.state = 'circle';
        this.turn = 0;
    }

    // Her cry: a gull diving at her breaks off and climbs away.
    heard() {
        if (this.state !== 'dive') return;
        const v = this.dive, diver = this.gulls[this.turn % this.gulls.length];
        if (!this.world.hears(v.tx, v.ty, this.scene.route)) return;
        this.flier = diver;
        diver.away = { until: this.scene.time.now + 900, dir: v.tx < v.fx ? 1 : -1 };
        this.state = 'circle';
        this.turn++;
    }

    onStairs() {
        const s = this.scene;
        return s.mode === 'stairs' && s.flight?.outside;
    }

    // A tangerine on the deck round the funnel: one goes after it, and none swoops for 10 s
    // (docs/plan-three-uses.md §2).
    offered(t) {
        const c = this.centre, s = this.scene;
        if (this.state !== 'circle' || this.taker || Math.abs(t.img.x - c.x) > 300 || t.img.y < c.y - 100 || t.img.y > c.y + 400) return false;
        // (Only on something: a gull came down to one in the air and stood on nothing, part 5.)
        const on = t.img.body && (t.img.body.blocked.down || t.img.body.touching.down);
        if (!t.resting && !on) return false;
        const b = this.gulls[(this.turn + 1) % this.gulls.length];
        // (On the stairway it waits until the fruit lies still, and stands on the fruit's tread, or on the
        // one under it looking up a step; never in the step above.)
        const foot = t.img.y + 3, tread = x => s.treadTop(x) ?? 1e9;
        if (Math.abs(tread(t.img.x) - foot) <= 4 && !t.resting) return false;
        const downhill = tread(t.img.x - 6) > tread(t.img.x + 6) ? 1 : -1;
        const side = Math.abs(tread(t.img.x - 6) - foot) <= 4 ? 1 : Math.abs(tread(t.img.x + 6) - foot) <= 4 ? -1 : downhill;
        this.taker = b;
        this.quietUntil = s.time.now + 10000;
        this.world.gullTakes(b.sprite, t, () => {
            this.taker = null;
            b.sprite.setVisible(true);
        }, { side, footAt: x => s.treadTop(x) });
        return true;
    }

    update(dt, time) {
        const s = this.scene, p = s.player, d = this.def, g = this.def.gust;
        if (!near(s, this.centre.x, this.centre.y, 1100, 700)) return;
        const flap = Math.floor(time / 130) % 2 ? 'gull-down' : 'gull-up';
        // While it blows she holds on to the rail and does not move (the user, 2026-11-18, for the slide
        // back down the flight it was: "Looks weird"); the ship scene's `updateStairs` plays it.
        const on = this.onStairs();
        const blowing = on && this.gusts.phase(time) === 'blow';
        if (blowing && !s.stairWind) this.world.say(t('say.whoa'), 800);
        s.stairWind = blowing;
        // A gust on the funnel's stairway: a faint tremor while it blows.
        if (blowing) rumbleNow('gust', 400);
        // The gulls: round the lattice, the diver out of its circle.
        const diver = this.gulls[this.turn % this.gulls.length];
        for (const b of this.gulls) {
            if ((b === diver && this.state !== 'circle') || b === this.taker || b === this.flier) continue;
            const a = time / 1700 + b.i * Math.PI;
            const tx = this.centre.x + Math.cos(a) * 170, ty = this.centre.y + Math.sin(a) * 70 + Math.sin(a * 2.3) * 12;
            // (Back from a dive or from flying off: an easy climb back into the circle, not a snap.)
            const k = Math.min(1, dt * (b.back ? 0.9 : 3));
            b.x += (tx - b.x) * k;
            b.y += (ty - b.y) * k;
            if (b.back && Math.hypot(tx - b.x, ty - b.y) < 24) b.back = false;
            b.sprite.setFrame(flap).setPosition(b.x, b.y).setFlipX(Math.sin(a) > 0);
        }
        // A dive (the user, 2026-11-18: "Make the gull just dive in my direction ... from a few random
        // positions when in flight. Without a pause, or without taking a prepared position"; the hover
        // and the mark it had made it rare in play): every so often, between gusts, while she is on
        // the stairway, the next gull breaks off from wherever it is in its circle and dives straight
        // at where she is, speeding up. She can still step out of its way: it swoops on past and climbs
        // away. `swoop` (s) sets how often: a gap of a quarter to a half and more of it, at random.
        const calm = this.gusts.phase(time) === 'calm';
        this.nextAt ??= time + Phaser.Math.Between(250, 550) * d.swoop;
        if (this.state === 'circle') {
            if (on && calm && !s.stairCling && !this.flier && time > this.nextAt && time > (this.quietUntil ?? 0)) {
                const tx = p.x, ty = p.y - PLAYER.height * 0.6;
                const dist = Math.hypot(tx - diver.x, ty - diver.y);
                this.state = 'dive';
                this.dive = { fx: diver.x, fy: diver.y, tx, ty, t0: time, ms: Math.max(350, dist / FUNNEL_DIVE * 1000) };
                sfx.at(diver.x, diver.y).gullDive();
            }
        } else if (this.state === 'dive') {
            const v = this.dive, k = Math.min(1, (time - v.t0) / v.ms), e = k * (0.4 + 0.6 * k);
            diver.x = v.fx + (v.tx - v.fx) * e;
            diver.y = v.fy + (v.ty - v.fy) * e;
            const dir = v.tx < v.fx ? -1 : 1;
            diver.sprite.setFrame('gull-down').setPosition(diver.x, diver.y).setFlipX(dir < 0);
            // (Its body through hers, all the way down: not only where it was aimed.)
            const hit = this.onStairs() && Math.abs(p.x - diver.x) < 12 && diver.y > p.y - PLAYER.height && diver.y < p.y - 6;
            if (hit) s.scareContact(diver.x, 'funnelgull', { snatch: diver.sprite });
            if (hit || k >= 1) {
                // Having hit her it flies on, out over the sea (with the tangerine, if it took one), and
                // only then comes back round (the user, 2026-11-18: it "just disappeared immediately");
                // having missed, it swoops on past the way it was going and climbs away.
                this.flier = diver;
                diver.away = { until: time + (hit ? 1700 : 900), dir: hit ? -1 : dir };
                this.state = 'circle';
                this.turn++;
                this.nextAt = time + Phaser.Math.Between(250, 550) * d.swoop;
            }
        }
        const fl = this.flier;
        if (fl) {
            fl.x += fl.away.dir * 150 * dt;
            fl.y -= 55 * dt;
            fl.sprite.setFrame(flap).setPosition(fl.x, fl.y).setFlipX(fl.away.dir < 0);
            if (time > fl.away.until) {
                fl.away = null;
                fl.back = true;
                this.flier = null;
            }
        }
    }
}

// A flock of gulls sitting about the bow (population: `gull_bow_a`, `gull_bow_b`) until the horn
// sends them off in a cloud.
export class Flock {
    constructor(world, def) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.def = def;             // { id, x0, x1, y, n, front, birds: [{ x, y, pose, flip, float }] }
        // (Each gull where the data puts it, in its own pose and facing: the hull's top review's 10, the user, 2026-11-27,
        // "they look copied". Its `y` is what it stands, sits or floats on.)
        this.birds = def.birds.map((g, i) => {
            // (On the windscreen's rail, `front`, they are nearer to us than she is: over her as she jumps by, and over
            // the windscreen drawn over her; the user, 2026-11-23.)
            const sprite = s.add.image(g.x, g.y, 'things', `gull-${g.pose}`).setOrigin(0.5, 1).setFlipX(g.flip)
                .setDepth(def.front ? D.player + 0.05 : D.props + 0.06);
            world.add([sprite]);
            return { sprite, x: g.x, y: g.y, i, pose: g.pose, flip: g.flip, float: g.float };
        });
        world.things.push({ id: def.id, x: (def.x0 + def.x1) / 2, y: def.y, route: 'inside', items: this.birds.map(b => b.sprite), until: 'flag:horn' });
    }

    update(dt, time) {
        const s = this.scene, d = this.def;
        if (this.gone || !near(s, (d.x0 + d.x1) / 2, d.y, 800, 300)) return;
        this.dodge(dt, time);
        for (const b of this.birds) {
            if (b.up) continue;
            if (b.float) {
                // (Afloat: a slow bob with the water.)
                b.sprite.y = b.y + (Math.sin(time / 650 + b.i * 2.1) > 0.35 ? 1 : 0);
                continue;
            }
            // Now and then one shuffles; and each standing gull, on a round of its own (7 to 13 s), spends 2.4 s in
            // another pose: looking back or preening (back to standing if that is its own), or turned round. The
            // dozing and the sitting stay as they are.
            const beat = Math.floor(time / 900 + b.i * 1.7) % 7 === 0;
            b.sprite.y = b.y - (beat && Math.floor(time / 110) % 2 ? 1 : 0);
            if (b.pose === 'doze' || b.pose === 'sit') continue;
            const round = 7000 + b.i * 1300, away = (time + b.i * 2311) % round < 2400;
            const turn = b.i % 3 === 0, alt = b.pose === 'perched' ? (b.i % 2 ? 'look' : 'preen') : 'perched';
            b.sprite.setFrame(`gull-${away && !turn ? alt : b.pose}`).setFlipX(away && turn ? !b.flip : b.flip);
        }
    }

    // A gull back at its place, as it sat (after a flight).
    settle(b) {
        b.sprite.setFrame(`gull-${b.pose}`).setFlipX(b.flip).setPosition(b.x, b.y);
    }

    // A jump at the gulls on the windscreen's rail (the user, 2026-11-23): the one her head comes up at takes off a little,
    // up and aside out of her way, flapping, and sits down again once she has landed. On the scene's clock (`k`, 0 sat,
    // 1 up), not a tween's. One afloat on the kids' pool (the user, 2026-12-14: "make them fly up a little, when I swim past
    // them"): straight up as she swims at it, or jumps in by it, and down on the water once she is past it, or at rest beside
    // it (at either end of the pool she is some 30 px from one). Those on the pool's rim and on the mushroom's cap likewise as
    // she runs or jumps by (the user, 2026-12-14), each its own way up (`lift`).
    dodge(dt, time) {
        const s = this.scene, p = s.player, d = this.def;
        const onFloor = p.body.blocked.down || p.body.touching.down;
        const head = p.y - PLAYER.height;
        const vx = dt > 0 ? (p.x - (this.herX ?? p.x)) / dt : 0;
        this.herX = p.x;
        const swimsBy = b => {
            const off = b.x - p.x, far = Math.abs(off), inWater = p.y > b.y + 8;
            if (s.route !== 'inside' || far > 44 || p.y > b.y + 48 || !(inWater || (!onFloor && p.y > b.y - 60))) return false;
            return far < 24 || !inWater || vx * Math.sign(off) > 10;
        };
        const runsBy = b => {
            const off = b.x - p.x, far = Math.abs(off);
            if (s.route !== 'inside' || far > 44 || p.x < d.open[0] || p.x > d.open[1] || p.y > d.y + 4 || p.y < d.y - 90) return false;
            // (Standing by it, she keeps the rim's up; the cap's two sit over her head, and come down.)
            return !onFloor || vx * Math.sign(off) > 10 || (far < 24 && (b.y > d.y - 10 || Math.abs(vx) > 10));
        };
        const by = b => b.float ? swimsBy(b) : runsBy(b);
        for (const b of this.birds) {
            if (b.up && !b.dodge) continue;
            if (!b.dodge) {
                if (!d.front ? by(b) : s.mode === 'play' && s.route === 'inside' && !onFloor && Math.abs(p.x - b.x) < 24
                    && head < b.y + 8 && p.y > b.y - 40) {
                    const [aside, rise] = d.lift?.[b.i] ?? [10 * (Math.sign(b.x - p.x) || 1), 34];
                    b.up = true;
                    b.dodge = { k: 0, aside, rise, landed: 0 };
                    sfx.at(b.x, d.y).flap();
                }
                continue;
            }
            const D = b.dodge;
            // (Up while she is in the air, or by it; down a moment (0.15 s) after she lands, or is past.)
            D.landed = (d.front ? onFloor : !by(b)) ? D.landed + dt : 0;
            const up = D.landed < 0.15;
            D.k = up ? Math.min(1, D.k + dt / 0.22) : Math.max(0, D.k - dt / 0.4);
            const e = Math.sin(D.k * Math.PI / 2);
            if (D.k === 0 && !up) {
                this.settle(b);
                b.dodge = null;
                b.up = false;
                continue;
            }
            b.sprite.setFrame(Math.floor(time / 110) % 2 ? 'gull-up' : 'gull-down')
                .setPosition(Math.round(b.x + D.aside * e), Math.round(b.y - D.rise * e));
        }
    }

    // A tangerine by the flock: the nearest goes after it, and flies back (docs/plan-three-uses.md §2).
    offered(t) {
        const s = this.scene, d = this.def;
        if (this.gone || t.route !== 'inside' || t.img.x < d.x0 - 60 || t.img.x > d.x1 + 60) return false;
        // (A gull on what the tangerine lies on, or near it: each sits at a height of its own.)
        const free = this.birds.filter(b => !b.up && Math.abs(t.img.y + 3 - b.y) <= 12 && Math.abs(t.img.x - b.x) < 60);
        if (!free.length) return false;
        const b = free.reduce((a, c) => Math.abs(c.x - t.img.x) < Math.abs(a.x - t.img.x) ? c : a);
        b.up = true;
        this.world.gullTakes(b.sprite, t, () => {
            const flap = s.time.addEvent({ delay: 110, loop: true, callback: () => b.sprite.setFrame(b.sprite.frame.name === 'gull-up' ? 'gull-down' : 'gull-up') });
            b.sprite.setVisible(true).setFrame('gull-up').setPosition(b.x + 70, b.y - 110);
            s.tweens.add({ targets: b.sprite, x: b.x, y: b.y, duration: 1100, delay: 2500, ease: 'Sine.easeOut',
                onComplete: () => { flap.remove(); this.settle(b); b.up = false; } });
        });
        return true;
    }

    // Her cry: the flock lifts a little, all at once, and settles again.
    heard() {
        const s = this.scene, d = this.def;
        if (this.gone || !this.birds.some(b => this.world.hears(b.x, b.y))) return;
        sfx.at((d.x0 + d.x1) / 2, d.y).flap();
        this.birds.forEach((b, i) => {
            if (b.up) return;
            b.up = true;
            const flap = s.time.addEvent({ delay: 110, loop: true, callback: () => b.sprite.setFrame(b.sprite.frame.name === 'gull-up' ? 'gull-down' : 'gull-up') });
            b.sprite.setFrame('gull-up');
            s.tweens.add({ targets: b.sprite, y: b.y - 30 - (i % 3) * 8, duration: 420, delay: i * 40, ease: 'Quad.easeOut', yoyo: true, hold: 500,
                onComplete: () => { flap.remove(); this.settle(b); b.up = false; } });
        });
    }

    // Up and away over the bow, all at once. Resolves when the sky is clear.
    // (`to`: where each flies, how long, after what wait and how eased, `(bird, i) => ({ x, y, ms, delay, ease })`: the
    // horn's scene sends the kids' pool's six up one by one as Bumbot comes at each.)
    liftOff(to = null) {
        const s = this.scene, d = this.def;
        this.gone = true;
        sfx.gull();
        sfx.flap();
        return Promise.all(this.birds.map((b, i) => new Promise(resolve => {
            const at = to?.(b, i) ?? { x: b.x - 260 - i * 36, y: b.y - 250 - ((i * 53) % 90), ms: 2100 + i * 90 };
            // (Each sits as it sat until its own turn, and takes off from where it sat: the user, 2026-11-27, of the horn's
            // scene, "They already are in their flight position when the scene shows ... They also start a bit lower than
            // the water level". All six went to their flying pictures at once, flapping on the spot through their waits,
            // and the flying picture, hung by its middle, stood half a gull lower than the sitting one, hung by its feet.)
            s.time.delayedCall(at.delay ?? i * 70, () => {
                b.up = true;
                const mid = b.sprite.y - b.sprite.height / 2;
                const flap = s.time.addEvent({ delay: 110, loop: true, callback: () => b.sprite.setFrame(b.sprite.frame.name === 'gull-up' ? 'gull-down' : 'gull-up') });
                b.sprite.setOrigin(0.5, 0.5).setFrame('gull-up').setFlipX(at.x <= b.x).setDepth(s.DEPTH.fx - 0.1).setY(mid);
                s.tweens.add({
                    targets: b.sprite, x: at.x, y: at.y, duration: at.ms, ease: at.ease ?? 'Sine.easeIn',
                    onComplete: () => { flap.remove(); b.sprite.setVisible(false); resolve(); },
                });
            });
        })));
    }
}

// Teppanyaki's shrimp (population: `SHRIMP`; the user, 2026-12-18): each time the right grill's chef comes to the toss in her round (`flip`) a shrimp leaves her spatula, by turns to the friend
// on her right, who catches it in her mouth, and over her shoulder to the one on her left, who snaps at it and gets it on the forehead; it drops to the floor by his chair and is gone. Nobody
// else's business: it never meets her. Places in px from the grill's middle and up from the floor, measured in their frames (assets/source/people/teppan-raw/clips.py).
const TOSS = { at: 7, from: [19, 40], mouth: [63, 43], brow: [-51, 46], floor: [-66, 3], flyMs: 500, apex: 20, overMs: 600, over: 27, dropMs: 420, lieMs: 1500 };
const SHRIMP_PX = [[1, 0, 1], [2, 0, 1], [0, 1, 1], [1, 1, 2], [2, 1, 1], [3, 1, 1], [0, 2, 1], [1, 2, 3], [3, 2, 2], [1, 3, 3], [4, 3, 3], [4, 2, 1]];
const SHRIMP_INK = { 1: 0xf69676, 2: 0xffceb4, 3: 0xce5c4e };
export class ShrimpToss {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;             // { x, y, chef, left, right }
        this.g = s.add.graphics().setDepth(s.DEPTH.decor + 0.14);
        world.add([this.g]);
        this.turn = 0;
        this.was = -1;
        this.fly = null;            // { to: 'right' | 'left', t }
        this.caught = this.missed = 0;
    }

    draw(x, y, flip, alpha = 1) {
        for (const [u, v, c] of SHRIMP_PX) this.g.fillStyle(SHRIMP_INK[c], alpha).fillRect(Math.round(x) + (flip ? 2 - u : u - 2), Math.round(y) + v - 2, 1, 1);
    }

    update(dt) {
        const s = this.scene, d = this.def, P = this.world.people, g = this.g.clear();
        if (!near(s, d.x, d.y, 700, 200) || !onDeck(s, d.y)) { this.fly = null; return; }
        const chef = P.byId[d.chef], a = chef?.on ? chef.sprite.anims : null;
        const i = a?.currentAnim?.key.endsWith('-flip') && a.isPlaying ? a.currentFrame.index - 1 : -1;
        if (i >= TOSS.at && this.was >= 0 && this.was < TOSS.at && !this.fly) {
            const to = this.turn++ % 2 ? 'left' : 'right', q = P.byId[d[to]];
            this.fly = { to, t: 0 };
            if (q?.on && q.state === 'idle') P.play(q, to === 'right' ? 'catch' : 'snap');
        }
        this.was = i;
        const f = this.fly;
        if (!f) return;
        f.t += dt * 1000;
        const arc = ([x0, y0], [x1, y1], k, up) => [d.x + x0 + (x1 - x0) * k, d.y - (y0 + (y1 - y0) * k + up * 4 * k * (1 - k))];
        const spin = Math.floor(f.t / 90) % 2 > 0;
        if (f.to === 'right') {
            if (f.t < TOSS.flyMs) this.draw(...arc(TOSS.from, TOSS.mouth, f.t / TOSS.flyMs, TOSS.apex), spin);
            else { this.caught += 1; this.fly = null; }
            return;
        }
        if (f.t < TOSS.overMs) return this.draw(...arc(TOSS.from, TOSS.brow, f.t / TOSS.overMs, TOSS.over), spin);
        if (!f.hit) { f.hit = true; this.missed += 1; }      // (silent: a tick is the flame's tell)
        const u = f.t - TOSS.overMs;
        if (u < TOSS.dropMs) { const k = u / TOSS.dropMs; return this.draw(d.x + TOSS.brow[0] + (TOSS.floor[0] - TOSS.brow[0]) * k, d.y - (TOSS.brow[1] + 26 * k - (TOSS.brow[1] - TOSS.floor[1] + 26) * k * k), spin); }
        if (u < TOSS.dropMs + TOSS.lieMs) return this.draw(d.x + TOSS.floor[0], d.y - TOSS.floor[1], false, Math.min(1, (TOSS.dropMs + TOSS.lieMs - u) / 300));
        this.fly = null;
    }
}

// --- The region's part of the story (mixed into the Story) --------------------------------------

export const topdeck = {
    setupTopdeck() {
        const s = this.scene, w = this.world, T = w.data.topdeck, D = s.DEPTH;
        if (!T) return;
        this.T = T;
        this.topdeckTextures();
        w.movers.push(this.oldLady = new OldLady(w, T.lady));
        for (const b of T.balls) w.movers.push(new Balls(w, b));
        w.movers.push(this.shuffle = new Shuffleboard(w, T.shuffle));
        this.flares = T.flares.map(f => new Flare(w, f));
        w.movers.push(...this.flares);
        if (T.shrimp) w.movers.push(this.shrimp = new ShrimpToss(w, T.shrimp));
        this.flocks = T.flocks.map(f => new Flock(w, f));
        w.movers.push(...this.flocks);

        // The court's ball, lying by the cage.
        const C = T.court;
        this.courtBall = s.add.image(C.ballX, C.y - 5, 'shipart', 'basketball').setDepth(D.props + 0.04);
        w.add([this.courtBall]);
        w.things.push({ id: 'sec_court', x: C.ballX, y: C.y, route: 'inside', items: [this.courtBall], reach: 16, interact: () => this.court() });

        // The aft terrace: gusts over it and over the sun cover below; towels on the deck chairs'
        // backs (they flap first); a gull on the end rail.
        const tr = T.terrace;
        this.terraceGusts = new Gusts(w, { ...tr, route: 'inside' });
        w.movers.push(this.terraceGusts);
        w.winds.push(this.terraceGusts);
        w.movers.push(new PerchGull(w, { ...tr.gull, route: 'inside' }));
        // The sun deck (plan-the-rest §7f, 7): gusts over it as over the terrace, towels over the loungers' backrests the tell.
        if (T.sundeck) {
            this.sundeckGusts = new Gusts(w, { ...T.sundeck, route: 'inside' });
            w.movers.push(this.sundeckGusts);
            w.winds.push(this.sundeckGusts);
        }

        // The funnel: the wind on the roof, the stairway and the top, its windsocks; the gulls.
        const F = T.funnel, f = w.data.funnel;
        this.funnelGusts = new Gusts(w, { gust: F.gust, towels: [], x0: F.x0, x1: F.x1, top: F.y - 60, bottom: F.roofY, route: 'inside' });
        w.movers.push(this.funnelGusts);
        w.winds.push(this.funnelGusts);
        const sock = (x, y, i) => this.funnelGusts.flappers.push(windsock(w, x, y, 40, D.exterior + 0.075, i));
        // The funnel's white base carried on under the stairway's lower flight, out to its foot (the user,
        // 2026-11-18: moved out 12 px from the lattice, the flight's foot stood past the base, the sky
        // showing under its steps): as far up as the white goes, 64 px; the casing takes over above.
        const [fx, fy] = f.foot, [sx, sy] = f.shoulder, up = 64;
        const lx = fx + (sx - fx) * up / (fy - sy);
        const hull = s.add.graphics().setDepth(D.exterior + 0.045);
        hull.fillStyle(0xe8eaec, 1).fillPoints([{ x: fx, y: fy }, { x: lx, y: fy - up }, { x: lx + 40, y: fy - up }, { x: fx + 40, y: fy }], true);
        w.add([hull]);
        // And the lattice's navy frame carried out to the upper flight, whose steps stand 12 px out from it
        // (the user, 2026-11-18: the sky showed between them at the bend).
        const frame = s.add.graphics().setDepth(D.exterior + 0.045);
        const [tx, ty] = f.head;
        frame.fillStyle(0x323353, 1).fillPoints([{ x: sx, y: sy }, { x: tx, y: ty }, { x: tx + 14, y: ty }, { x: sx + 14, y: sy }], true);
        w.add([frame]);
        sock(f.shoulder[0] - 44, f.shoulder[1], 1);
        sock(f.x1 - 10, f.y - 30, 2);
        // (Forward of the stairway's foot, wherever it stands, toward the roof's forward edge: clear of the rail, full too
        // (the user, 2026-11-27: the rail crossed it 8 px aft of the foot; then "ahead of her", forward of the ladder).)
        sock(f.foot[0] - 138, F.roofY, 3);
        w.movers.push(this.funnelWind = new FunnelWind(w, F, this.funnelGusts));

        // The technical ladder is the boat walkway's own (tools/build_promenade.py; the user, 2026-12-19: "Take a look at the boat walkway
        // ladders"): one straight steel ladder from deck 12's floor, behind the roof's edge, its yellow grips over the roof. The map's
        // tiles of it are what she climbs, unseen.
        const midX = F.ladderX, floorY = F.roofY + 144, S = ROOF_EDGE;
        for (let y = F.roofY + 8; y < floorY; y += 16) s.ladderLayer.getTileAtWorldXY(midX, y)?.setAlpha(0);
        s.solidLayer.getTileAtWorldXY(midX, F.roofY + 8)?.setAlpha(0);
        const steel = (key, top, depth, from, to) => {
            const im = s.add.image(midX - 16, top, key).setOrigin(0).setDepth(depth);
            return im.setCrop(0, from - top, im.width, to - from);
        };
        const grips = steel('prom-ladder', floorY - 190, D.exterior + 0.05, floorY - 190, F.roofY);
        const run = steel('prom-ladder', floorY - 190, D.ladders + 0.01, F.roofY + S.h, floorY - 74), low = steel('prom-ladder-low', floorY - 76, D.ladders, floorY - 76, floorY);
        // (The roof whole where the ladder's tile was.)
        w.add([s.add.rectangle(midX, F.roofY, 16, 16, S.roof).setOrigin(0.5, 0).setDepth(D.solid + 0.01)]);
        // (The roof's edge again over her while she is on it: its white, then deck 12's ceiling.)
        const edge = s.add.graphics().setDepth(D.player + 0.02).setVisible(false), under = s.add.graphics().setDepth(D.player + 0.021).setVisible(false);
        edge.fillStyle(S.roof, 1).fillRect(midX - 20, F.roofY, 40, 16);
        under.fillStyle(S.ceiling, 1).fillRect(midX - 20, F.roofY + 16, 40, S.h - 16);
        w.add([grips, run, low, edge, under]);
        w.movers.push({ update: () => {
            const on = s.mode === 'ladder' && !!s.ladder?.grab;
            edge.setVisible(on);
            // (The ceiling only while any of her is behind it: the ship's side has not begun to shut then.)
            under.setVisible(on && s.player.y > F.roofY + 16);
        } });

        // On the top: the horn on its post, its cord; the engineer's toolbox and lunch box; the
        // lookout telescope at the aft rail.
        // (Generated, the user's choice of tries, 2026-11-27: tools/build_funnel_top.py; they were drawn in code.)
        const top = f.y, hx = F.hornX, FT = s.cache.json.get('funnel-top'), H = FT.horn;
        const post = s.add.image(hx - H.pole, top, 'funnel-horn').setOrigin(0, 1).setDepth(D.exterior + 0.076);
        // The cord: from under the horn's top bar, its rope cropped to its length, the handle at its end.
        this.cordAt = { x: hx - H.pole + H.hang[0], y: top - H.h + H.hang[1] };
        this.cordRope = s.add.image(this.cordAt.x - 1, this.cordAt.y, 'funnel-cord-rope').setOrigin(0, 0).setDepth(D.exterior + 0.077);
        this.cordHandle = s.add.image(this.cordAt.x - 2, 0, 'funnel-cord-handle').setOrigin(0, 0).setDepth(D.exterior + 0.077);
        this.drawCord(0);
        const B = FT.toolbox;
        const box = s.add.image(F.toolboxX - B.spot, top, 'funnel-toolbox').setOrigin(0, 1).setDepth(D.exterior + 0.08);
        // (Its own, aimed aft and down at the Great Outdoors, 2026-12-05; behind the railing, the user.)
        const TS = FT.telescope;
        const scope = s.add.image(F.telescopeX - TS.post, top + TS.foot, 'funnel-telescope').setOrigin(0, 1).setDepth(D.exterior + 0.08);
        w.add([post, this.cordRope, this.cordHandle, box, scope]);
        // (Its rope and handle are its pictures: they pulse where E would pull, as everything she can use does.)
        w.things.push({ id: 'horn_cord', x: this.cordAt.x, y: top, route: 'inside', items: [this.cordRope, this.cordHandle], reach: 20, interact: () => this.horn() });
        // (Hers to use only standing by it, at her spot at its eyepiece, as at her cabin's mirror: the user, 2026-12-05.)
        w.things.push({ id: 'sec_telescope', x: F.telescopeX + SCOPE.stand, y: top, route: 'inside', items: [scope], reach: SCOPE.reach, interact: () => this.telescope() });

        // Bumbot on the horn's top bar, out of reach, against the sky (population:
        // `bb_glimpse_funnel`) until it sounds under him.
        this.hornCat = s.add.sprite(hx + 4, top - H.h + H.seat, 'bumbot').setOrigin(0.5, 1).setDepth(D.exterior + 0.09).setFlipX(true);
        this.hornCat.play('bumbot-sit').anims.chain('bumbot-sat');
        w.add([this.hornCat]);
        this.refreshTopdeck();
    },

    topdeckTextures() {
        const s = this.scene;
        const make = (key, w, h, draw) => {
            if (s.textures.exists(key)) return;
            const g = s.make.graphics({ x: 0, y: 0 }, false);
            draw(g);
            g.generateTexture(key, w, h);
            g.destroy();
        };
        // (The windsock drawn here until 2026-11-27 is generated now: `windsock()` in src/world/outside.js.)
        this.world.icon('cocktail');
    },

    // The cord pulled `pull` px: its rope that much longer (cropped from the strip, its pattern two rows), the handle
    // hanging at rest where her first frame of the pull takes it (`HORN_FISTS`); or with its top at `at`, in her fist.
    drawCord(pull, at = null) {
        const top = this.world.data.funnel.y, y = Math.round(at ?? top - HORN_REST + pull), c = this.cordAt;
        this.cordRope.setCrop(0, 0, 3, Math.max(1, y - c.y + 1));
        this.cordHandle.y = y;
    },

    // Her fist on the handle through her pull (the user, 2026-11-27: her hands held nothing, the handle hung behind her):
    // the handle's top 4 px over her fist's top in the frame shown (its knot over her fingers, its wood in her fist, the
    // fist drawn over it), its middle under her fist, so the rope stays straight.
    cordInFist() {
        const her = this.scene.player, i = her.anims.currentAnim?.key === 'her-pull' ? her.anims.currentFrame.index - 1 : -1;
        if (i < 0) return false;
        const tl = her.getTopLeft(), [, fy] = HORN_FISTS[i];
        this.drawCord(0, tl.y + fy - 4);
        return true;
    },

    refreshTopdeck() {
        if (!this.T) return;
        const horn = this.P.has('horn');
        this.hornCat?.setVisible(!horn && !this.hornCatGone);
    },

    updateTopdeck(dt, time) {
        const s = this.scene, w = this.world, her = s.player, T = this.T;
        if (!T) return;
        if (this.pulling) this.cordInFist();
    },

    // E at the old lady (population: `npc_oldlady`): her wish shown again, or her mojito from Topsiders' bar, for her book
    // (`OldLady.mojito`, src/world/oldlady.js).
    oldLadyDrink() {
        const L = this.near('npc_oldlady', this.T.lady.half + 34), w = this.world;
        if (!L || this.P.has('lady') || this.oldLady.busy) return false;
        if (w.carry?.kind === 'cocktail') return this.oldLady.mojito();
        if (w.carry) return false;
        w.nudge(L);
        return true;
    },

    // E at the engineer with his coffee, still hot (population: `scn_engineer`): she holds it out to him, he takes the cup off its saucer
    // by its handle, drinks and puts it back empty; his book out of his overalls, hers from his hand; he points up, unhooks the
    // ladder's chain and goes back to his door, where he stays. (Every hand on what it holds, the user, 2026-12-19: "The coffee handoff
    // animation should be done properly"; his clips assets/source/people/engineer-raw/cut.py.)
    engineerCoffee() {
        const e = this.near('npc_engineer', 46), w = this.world, s = this.scene, F = this.T.funnel;
        if (!e || this.P.has('engineer')) return false;
        // (A cup not full: he will not have it; it is gone (the user, 2026-12-06: "The cup disappears when he refuses").)
        if (w.carry?.kind === 'coffee-short') {
            w.carryBox.give();
            w.nudge(e);
            return true;
        }
        if (w.carry?.kind !== 'coffee') {
            if (w.carry) return false;
            w.nudge(e);
            return true;
        }
        e.state = 'acting';
        w.cut(async () => {
            const her = s.player;
            const sp = e.sprite, box = w.carryBox, cup = box.items.at(-1);
            // (At a clip's frame `i`, from 0.)
            const at = (i, then) => {
                const see = (anim, f) => { if (f.index - 1 >= i) { sp.off('animationupdate', see); then(); } };
                sp.on('animationupdate', see);
            };
            e.dir = her.x < e.x ? -1 : 1;
            this.people.place(e);
            // (His now: it goes no colder, and steams no more off a bare saucer.)
            box.until = null;
            await this.stepTo(e.x + e.dir * ENGINEER.stand, e.dir > 0);
            box.steamAt = Infinity;
            at(ENGINEER.lifts, () => { cup.setFrame('coffee-saucer-bare'); sfx.give(); });
            await this.people.play(e, 'take', { stay: true });
            await this.people.play(e, 'sip', { stay: true });
            at(ENGINEER.sets, () => { cup.setFrame('coffee-saucer-empty'); sfx.at(her.x, her.y).clink(); });
            await this.people.play(e, 'back', { stay: true });
            const steam = s.add.text(e.x + e.dir * 4, e.y - 66, '♨', { fontFamily: 'Verdana, sans-serif', fontSize: '10px', color: '#cd683d', resolution: 4 }).setOrigin(0.5).setDepth(s.DEPTH.fx);
            w.add([steam]);
            sfx.at(e.x, e.y).aah();
            s.tweens.add({ targets: steam, y: steam.y - 14, alpha: 0, duration: 900, onComplete: () => steam.destroy() });
            await w.tween({ targets: box.items, alpha: 0, delay: 250, duration: 200 });
            box.give();
            box.steamAt = 0;
            s.pose('stand');
            // His thanks: the book he has been reading, the ninth (the user, 2026-11-27: "let him give us his book when we
            // bring him the coffee"; he lent it on the funnel's top, after the horn).
            if (!this.P.has('book9')) {
                const book = s.add.image(0, 0, 'book-9').setOrigin(0).setVisible(false).setDepth(sp.depth - 0.001);
                w.add([book]);
                const out = ([dx, up]) => book.setPosition(Math.round(sp.x) + (e.dir > 0 ? dx : -dx - book.width), Math.round(sp.y) - up).setVisible(true);
                ENGINEER.book.forEach(([i, spot]) => at(i, () => out(spot)));
                await this.people.play(e, 'give', { stay: true });
                // (Hers from his hand as the old lady's: src/world/honeymoon.js.)
                await this.takesBook(book, [book.x, book.y], -e.dir, () => {
                    sfx.at(e.x, e.y).give();
                    this.people.play(e, 'give-back', { stay: true });
                });
                await w.received(book, '@book-9');
                await new Promise(done => w.giveBook(9, done));
                this.P.setFlag('book9');
                e.state = 'acting';
            }
            sfx.done();
            await this.people.play(e, 'point');
            e.state = 'acting';
            // The chain off its hook, and back to his door (he stays down here: the user, 2026-11-27).
            const gate = w.gates.find(g => g.needs === 'engineer'), home = e.x, dir0 = e.face ?? 1;
            e.dir = F.ladderX < e.x ? -1 : 1;
            this.people.place(e);
            this.people.anim(e, 'walk');
            await w.tween({ targets: e, x: F.ladderX - e.dir * 10, duration: Math.abs(F.ladderX - e.x) * 12 + 80, onUpdate: () => this.people.place(e) });
            sfx.at(F.ladderX, e.y).ratchet();
            if (gate?.extra) await w.tween({ targets: gate.extra, alpha: 0, duration: 260 });
            e.dir = home < e.x ? -1 : 1;
            this.people.place(e);
            await w.tween({ targets: e, x: home, duration: Math.abs(home - e.x) * 12 + 80, onUpdate: () => this.people.place(e) });
            e.dir = dir0;
            this.people.place(e);
            this.people.idle(e);
            // (The technical door beside it is hers to come back to from now on: population `cp_technical`.)
            s.reachCheckpoint('cp_technical');
            this.P.setFlag('engineer');
            gate?.extra?.forEach(i => i.setAlpha(1));
        });
        return true;
    },

    // E at the sushi chef (population: `amb_sushi_chef`; his cloud shows a tangerine): with a tangerine, she
    // offers it with a small bow (her apology's clip), he takes it over the glass case, puts it away, and hands
    // her Bumbot's tin of sardines (7) across. With none, his cloud hops. Her hands full: nothing.
    sushi() {
        const c = this.near(SUSHI.id, SUSHI.reach), w = this.world, s = this.scene;
        if (!c || this.P.has('sushi') || c.state === 'acting') return false;
        if (w.carry) return false;
        if (s.save.tangerines <= 0 && !s.infiniteTangerines()) {
            w.nudge(c);
            return true;
        }
        c.state = 'acting';
        w.cut(async () => {
            const her = s.player, spot = c.x - SUSHI.spot;
            // (To his front, the case's bare end: from his back she walks round.)
            if (Math.abs(her.x - spot) > 2) {
                her.setFlipX(spot < her.x);
                s.pose('run', 0.6);
                await w.tween({ targets: her, x: spot, duration: Math.abs(spot - her.x) / 70 * 1000 });
            }
            s.pose('stand');
            her.setFlipX(false);
            c.dir = -1;
            this.people.place(c);
            await w.wait(150);
            // Her bow, the tangerine held out in both hands (behind her, her hands over it).
            if (s.anims.exists('her-apology')) s.herClip('her-apology');
            const fruit = s.add.image(her.x + HAND_OVER.dx, her.y - HAND_OVER.dy, 'tangerine').setOrigin(0.5, 0.6)
                .setDepth(her.depth - 0.01).setVisible(false);
            w.add([fruit]);
            const show = () => fruit.setVisible((her.anims.currentFrame?.index ?? 1) - 1 >= HAND_OVER.frame);
            her.on('animationupdate', show);
            if (!s.infiniteTangerines()) s.save.tangerines -= 1;
            s.refreshHud();
            // His hand out over the case as hers come up.
            await w.wait(300);
            await this.people.play(c, 'take', { stay: true });
            await w.wait(Math.max(0, HAND_OVER.giveMs - 300 - 650));
            her.off('animationupdate', show);
            fruit.setVisible(true);
            sfx.give();
            const palm = this.sushiAt(c, SUSHI.palm);
            await w.tween({ targets: fruit, x: palm.x, y: palm.y - 6, duration: 320, ease: 'Sine.easeInOut' });
            fruit.setOrigin(0.5, 1).setPosition(palm.x, palm.y).setDepth(c.sprite.depth - 0.001);
            this.P.setFlag('sushi');
            s.pose('stand');
            await w.wait(250);
            // Down behind the case with it, and up again with the tin.
            await this.sushiCarry(c, 'take-back', fruit, SUSHI.palmBack, [0.5, 1], 0, SUSHI.under);
            fruit.destroy();
            await w.wait(350);
            await this.people.play(c, 'give', { stay: true });
            await w.wait(200);
            const tin = this.sushiTin(c);
            const backDown = this.people.play(c, 'give-back');
            sfx.at(c.x, c.y).give();
            tin.setDepth(s.DEPTH.player + 0.05);
            await w.tween({ targets: tin, x: her.x - tin.width / 2 + 4, y: her.y - 34, duration: 420, ease: 'Sine.easeInOut' });
            tin.destroy();
            w.giveKeep(SUSHI.keep, her.x, her.y - 40);
            await backDown;
        });
        return true;
    },

    // A thrown tangerine that reaches the sushi chef over his case (or nearly: the user, 2026-11-20, "only if it hits
    // him, or almost hits him"): he catches it, puts it away, and sets the tin of sardines on the case's top for her
    // to take (`keep_sardines`, shown by `flag:sushi_tin`).
    sushiOffered(t) {
        const c = this.who(SUSHI.id), s = this.scene, w = this.world;
        if (!t.thrown || !c?.on || c.state === 'acting' || this.P.has('sushi') || t.route !== c.route) return false;
        const x = t.img.x, y = t.img.y;
        if (Math.abs(x - c.x) > SUSHI.hitX || y < c.y - SUSHI.top || y > c.y - SUSHI.low) return false;
        const fruit = s.loose.claim(t);
        c.state = 'acting';
        this.P.setFlag('sushi');
        // (Caught facing where it came from.)
        c.dir = x < c.x ? -1 : 1;
        if (Math.abs(x - c.x) < 4) c.dir = s.player.x < c.x ? -1 : 1;
        this.people.place(c);
        sfx.at(c.x, c.y).take();
        (async () => {
            await this.sushiCarry(c, 'catch', fruit, SUSHI.fist, [0.5, 0.5], 3);
            await w.wait(400);
            await this.sushiCarry(c, 'catch-back', fruit, SUSHI.fistBack, [0.5, 0.5], 0, SUSHI.under);
            fruit.destroy();
            // To the case's front (his own way), and the tin set down on it.
            c.dir = -1;
            this.people.place(c);
            await w.wait(300);
            await this.people.play(c, 'give', { stay: true });
            await w.wait(200);
            const tin = this.sushiTin(c);
            const pick = w.things.find(k => k.id === SUSHI.item)?.pick;
            const backDown = this.people.play(c, 'give-back');
            // (Set down with its bottom on the case's top, over the middle of its picture there: the flamingo sitting with its
            // legs hanging down the case's end, `keep_sardines`' own picture.)
            const spot = w.things.find(k => k.id === SUSHI.item);
            if (pick) await w.tween({ targets: tin, x: pick.x - tin.width / 2, y: spot.level, duration: 140, ease: 'Quad.easeIn' });
            sfx.at(c.x, c.y).clink();
            tin.destroy();
            this.P.setFlag('sushi_tin');
            w.refresh();
            await backDown;
        })();
        return true;
    },

    // A world point of the sushi chef's frame: [px ahead of his middle, px up from his feet] (east-facing).
    sushiAt(c, [dx, up]) {
        const sp = c.sprite;
        // (A flipped frame is mirrored in place: its column c lands at 79 - c of the cell.)
        return { x: Math.round(sp.x) + (sp.flipX ? -dx - 1 : dx), y: Math.round(sp.y) - up };
    },

    // One of his clips with the tangerine in his hand: it follows `points` (one per frame); `from` the first
    // frame it is held in (before, it flies there, a tween as long as those frames).
    // `low`: once his hand is lower than so many px over his feet the tangerine is put away (gone from his
    // hand, not shown at his chin on its way down).
    sushiCarry(c, clip, fruit, points, origin, from = 0, low = 0) {
        const s = this.scene, fps = c.meta.fps?.[clip] ?? 10;
        fruit.setOrigin(...origin).setDepth(c.sprite.depth - 0.001);
        const at = i => this.sushiAt(c, points[Math.min(points.length - 1, i)]);
        if (from > 0) s.tweens.add({ targets: fruit, ...at(from), duration: from / fps * 1000, ease: 'Sine.easeOut' });
        const follow = (anim, f) => {
            const i = f.index - 1;
            if (i >= from) fruit.setPosition(at(i).x, at(i).y);
            if (low && points[Math.min(points.length - 1, i)][1] < low) fruit.setVisible(false);
        };
        c.sprite.on('animationupdate', follow);
        return this.people.play(c, clip, { stay: true }).then(() => c.sprite.off('animationupdate', follow));
    },

    // The world's tin of sardines where his `give` clip's last frame holds it (his frame shown without it next).
    sushiTin(c) {
        const s = this.scene, sp = c.sprite, T = SUSHI.tin;
        const left = sp.flipX ? Math.round(sp.x) - T.left - T.w : Math.round(sp.x) + T.left;
        const tin = s.add.image(left, Math.round(sp.y) - T.bottom, 'things', 'sardine-case').setOrigin(0, 1).setDepth(sp.depth + 0.002);
        this.world.add([tin]);
        return tin;
    },

    // E at the ball by the court (population: `sec_court`): she picks it up and shoots, and scores (the user,
    // 2026-12-05). Her clip has the ball from its first frame to her release; the game's ball flies from her hands, in
    // front of the board over the rim and behind the rim's front and the net through them (as the players' balls); sat
    // on the ring, it is cut at the ring's top row, as if the ring hid its lower part (the user: "layered between the
    // ring and the shooter's square"). It rolls back to its place. The hoop's own player keeps her ball meanwhile
    // (`hold`).
    court() {
        const s = this.scene, w = this.world, C = this.T.court, her = s.player, ball = this.courtBall, K = COURT_SHOT;
        if (w.carry || this.shooting || !s.anims.exists('her-court-shot')) return false;
        this.shooting = true;
        const keeper = w.movers.find(m => m instanceof Balls && Math.abs(m.def.x - C.hoopX) < 4);
        if (keeper) keeper.hold = true;
        const D = s.DEPTH, front = D.player + 0.03, rest = ball.depth;
        const dir = C.hoopX < C.ballX ? -1 : 1;
        const rim = { x: C.hoopX - dir * 24, y: C.y - 93 }, floor = C.y - 5;
        // (Moved on the scene's clock, frame by frame: `fn(k)` with k the s since it began, until it says it is done.)
        const run = fn => new Promise(resolve => {
            const t0 = s.time.now;
            const step = () => { if (fn((s.time.now - t0) / 1000)) { s.events.off('update', step); resolve(); } };
            s.events.on('update', step);
        });
        w.cut(async () => {
            // To the ball, at her toes, facing the hoop.
            const at = C.ballX - dir * K.toes;
            if (Math.abs(at - her.x) > 1) {
                her.setFlipX(at < her.x);
                s.pose('run', 0.6);
                await w.tween({ targets: her, x: at, duration: Math.abs(at - her.x) / 0.08 });
            }
            her.x = at;
            her.setFlipX(dir < 0);
            ball.setVisible(false);
            s.herClip('her-court-shot');
            await new Promise(resolve => {
                const on = (anim, frame) => {
                    if (anim.key !== 'her-court-shot') return;
                    const i = frame.index - 1;
                    if (i === 3) sfx.take();
                    if (i >= K.release) { her.off('animationupdate', on); resolve(); }
                };
                her.on('animationupdate', on);
            });
            sfx.toss();
            her.once('animationcomplete', () => s.pose('stand'));
            // Up from her hands, over the rim and down into it: one parabola, its top `peak` px over the rim.
            const from = { x: her.x + dir * K.hand.x, y: her.y - K.hand.y }, top = rim.y - K.peak, T = K.flight;
            const r = Math.sqrt((from.y - top) / (rim.y - top)), ta = T * r / (1 + r);
            const g = 2 * (from.y - top) / ta ** 2, vy0 = -g * ta, vx = (rim.x - from.x) / T;
            const spin = -dir * 600;
            ball.setPosition(from.x, from.y).setDepth(front).setVisible(true);
            const ringTop = rim.y + COURT_SHOT.ring, half = ball.height / 2;
            const place = (x, y) => {
                const over = Math.abs(x - rim.x) < 12, inNet = over && y > rim.y + 1 && y < C.y - 62;
                ball.setPosition(x, y).setDepth(inNet && keeper ? keeper.behind : front);
                // (On the ring: square to the picture for that frame, so the cut stays level, and cut at its top row.)
                // (Its texture's side that faces down at that quarter turn is the one cut: Phaser's angle is clockwise.)
                if (over && y <= rim.y + 1 && y + half > ringTop) {
                    const q = ((Math.round(ball.angle / 90) % 4) + 4) % 4, W = ball.width, H = ball.height;
                    const n = Math.max(0, Math.round(ringTop - (y - half)));
                    ball.setAngle(q * 90);
                    if (q === 0) ball.setCrop(0, 0, W, n);
                    else if (q === 1) ball.setCrop(0, 0, n, H);
                    else if (q === 2) ball.setCrop(0, H - n, W, n);
                    else ball.setCrop(W - n, 0, n, H);
                } else ball.setCrop();
            };
            await run(k => {
                const u = Math.min(k, T);
                ball.setAngle(spin * u);
                place(from.x + vx * u, from.y + vy0 * u + g * u * u / 2);
                return k >= T;
            });
            sfx.at(rim.x, rim.y).swish();
            w.secretFound('sec_court');
            // Through the net, falling on at its speed, a little toward her as the net lets it go, onto the walk.
            const v = g * (T - ta), dy = floor - rim.y, td = (-v + Math.sqrt(v * v + 2 * g * dy)) / g;
            const a0 = ball.angle;
            await run(k => {
                const u = Math.min(k, td);
                ball.setAngle(a0 + spin * 0.3 * u);
                place(rim.x - dir * 4 * (u / td), rim.y + v * u + g * u * u / 2);
                return k >= td;
            });
            sfx.at(ball.x, C.y).bounce();
            if (keeper) keeper.hold = false;
            // Back toward her in two hops, and rolling the rest of the way to its place (turning the way it rolls).
            ball.setDepth(front);
            const x0 = ball.x, a1 = ball.angle;
            const turn = x => a1 + (x - x0) * 6;
            let x = x0;
            for (const [i, [h, len]] of K.hops.entries()) {
                const xa = x, xb = x - dir * len, dur = Math.sqrt(h / 200) * 2;
                await run(k => {
                    const u = Math.min(1, k / dur);
                    x = xa + (xb - xa) * u;
                    ball.setPosition(x, floor - 4 * h * u * (1 - u)).setAngle(turn(x));
                    return u >= 1;
                });
                sfx.at(ball.x, C.y).bounce();
            }
            // (She is hers again; it rolls back to its place by itself, slowing.)
            const xa = ball.x, a2 = ball.angle;
            run(k => {
                const u = Math.min(1, k / K.roll), e = 1 - (1 - u) ** 2;
                const x = xa + (C.ballX - xa) * e;
                ball.setPosition(x, floor).setAngle(a2 + (x - xa) * 6);
                return u >= 1;
            }).then(() => { ball.setDepth(rest); this.shooting = false; });
        });
        return true;
    },

    // E at the telescope (population: `sec_telescope`): through it, a balcony far forward, and a
    // frame on its wall.
    // The telescope (its secret; plan-the-rest row T, the user, 2026-12-05): she bends to its eyepiece (`her-scope-look`,
    // her spot `SCOPE.stand` px from its post, where the clip was made over it), and the round view opens where it
    // points, aft and down, and swings to the Great Outdoors' soft-serve machine on deck 11 (opened by
    // `world.lookOpen`). There her husband holds a big bowl under its nozzle and overfills it, takes a spoonful, eats,
    // smiles and walks off aft with it (his clips `bowl-fill`, `bowl-eat`, `bowl-walk`, made on the game's own picture
    // of the machine: assets/source/people/husband-raw/scope-bowl/); the chime the first time, at his smile. From the
    // catch on he is not at the Great Outdoors: the machine alone. One clock, his frames set from it.
    telescope() {
        const s = this.scene, w = this.world, F = this.T.funnel, L = w.data.lido, her = s.player, cam = s.cameras.main;
        if (w.carry || !s.anims.exists('her-scope-look')) return false;
        const meta = s.cache.json.get('people-meta')?.people?.husband;
        const him = !this.P.has('catch') && meta?.anims?.['bowl-eat'] ? meta.anims : null;
        w.cut(async () => {
            const at = F.telescopeX + SCOPE.stand;
            if (Math.abs(at - her.x) > 1) {
                her.setFlipX(at < her.x);
                s.pose('run', 0.6);
                await w.tween({ targets: her, x: at, duration: Math.abs(at - her.x) / 0.08 });
            }
            her.x = at;
            her.setFlipX(false);
            s.herClip('her-scope-look');
            await new Promise(resolve => her.once('animationcomplete', resolve));
            sfx.scope();
            await w.tween({ targets: s.fade, alpha: 1, duration: 200 });
            if (!s.textures.exists('scope-mask')) {
                const W = s.scale.width, H = s.scale.height;
                const tex = s.textures.createCanvas('scope-mask', W, H), c = tex.getContext();
                c.fillStyle = '#0d0b14';
                c.fillRect(0, 0, W, H);
                c.globalCompositeOperation = 'destination-out';
                c.beginPath();
                c.arc(W / 2, H / 2, H * 0.4, 0, Math.PI * 2);
                c.fill();
                c.globalCompositeOperation = 'source-over';
                c.strokeStyle = '#2e222f';
                c.lineWidth = 6;
                c.beginPath();
                c.arc(W / 2, H / 2, H * 0.4, 0, Math.PI * 2);
                c.stroke();
                tex.refresh();
            }
            const mask = s.add.image(0, 0, 'scope-mask').setOrigin(0);
            s.uiLayer.add(mask);
            s.uiLayer.bringToTop(s.fade);
            // The view: from along the tube's line (aft and down) to the machine, him at its side.
            const view = { x: L.machineX + SCOPE.view[0], y: L.y + SCOPE.view[1] };
            cam.stopFollow();
            cam.centerOn(view.x + SCOPE.from[0], view.y + SCOPE.from[1]);
            const open = w.lookOpen ??= {};
            open[11] = 1;
            let man = null;
            if (him) {
                man = s.add.sprite(L.machineX + SCOPE.at, L.y, 'people', him['bowl-fill'][0]).setOrigin(0.5, 1).setDepth(s.DEPTH.player);
                w.add([man]);
            }
            await w.tween({ targets: s.fade, alpha: 0, duration: 250 });
            await new Promise(resolve => cam.pan(view.x, view.y, SCOPE.pan, 'Sine.easeInOut', true, (_, k) => { if (k === 1) resolve(); }));
            if (man) {
                // His clips on one clock: the filling (the machine's motor while it pours), the spoonful and the smile,
                // then off aft at his walk's own pace (its planted foot: 5 px a frame).
                const fill = him['bowl-fill'], eat = him['bowl-eat'], walk = him['bowl-walk'];
                const tFill = fill.length * SCOPE.fill, tEat = (eat.length - 2) * SCOPE.eat + 2 * SCOPE.smile;
                const motor = sfx.at(L.machineX, L.y).hold('whirr');
                let smiled = false, poured = true;
                await new Promise(resolve => {
                    const t0 = s.time.now;
                    const step = () => {
                        const t = (s.time.now - t0) / 1000;
                        if (t < tFill) man.setFrame(fill[Math.min(fill.length - 1, Math.floor(t / SCOPE.fill))]);
                        else {
                            if (poured) {
                                poured = false;
                                motor?.stop(0.08);
                                sfx.at(L.machineX, L.y).whirrDown();
                            }
                            const e = t - tFill;
                            if (e < tEat) {
                                const i = e < (eat.length - 2) * SCOPE.eat ? Math.floor(e / SCOPE.eat) : eat.length - 2 + Math.min(1, Math.floor((e - (eat.length - 2) * SCOPE.eat) / SCOPE.smile));
                                man.setFrame(eat[i]);
                                if (i >= eat.length - 2 && !smiled) {
                                    smiled = true;
                                    if (!w.secretFound('sec_telescope')) sfx.sparkle();
                                }
                            } else {
                                const k = e - tEat, n = Math.floor(k * SCOPE.walkFps);
                                man.setFrame(walk[n % walk.length]);
                                man.x = L.machineX + SCOPE.at + SCOPE.turn + Math.round(n * SCOPE.stride);
                                if (k >= SCOPE.walk) {
                                    s.events.off('update', step);
                                    resolve();
                                }
                            }
                        }
                    };
                    s.events.on('update', step);
                });
            } else {
                if (!w.secretFound('sec_telescope')) sfx.sparkle();
                await w.wait(1900);
            }
            await w.tween({ targets: s.fade, alpha: 1, duration: 200 });
            man?.destroy();
            mask.destroy();
            delete open[11];
            s.followHer();
            await w.tween({ targets: s.fade, alpha: 0, duration: 250 });
            s.herClip('her-scope-up');
            await new Promise(resolve => her.once('animationcomplete', resolve));
            s.pose('stand');
            // Looking away from it, her usual shrug (the user, 2026-12-05).
            s.mode = 'play';
            s.shrug();
        });
        return true;
    },

    // Where she stands to pull, facing left or right: her fist's middle (a px behind its front, `HORN_FISTS`) in the
    // pull's first frame over the rope.
    pullX(left) {
        const her = this.scene.player, C = 84, off = her.x - her.getTopLeft().x, gx = HORN_FISTS[0][0] - 1;
        return this.cordAt.x - (left ? C - 1 - gx : gx) + off;
    },
};
