// Carrying (GAME_DESIGN.md §6.1.2): a tray in her hands. Tray rules: stairs and elevators only (no
// ladders, trunks, wall jumps, crawling, swimming or the dash: the scene and the verbs ask
// `world.carry`), a low hop instead of a jump, and a bump from a hazard or a person spills it with a
// clatter, never a scare: she fetches another where she got it, which always has more. Some loads
// melt or cool (a bar under her, src/loadbar.js). E hands the thing over to whoever wants it.
// A fragile load (the wedding cake, region 9) has no clock: she balances it (the user, 2026-12-17). Walking on, it leans back
// little by little; a step the way it leans rights it; stopped short it tips ahead; leant too far it goes over: its bar is
// how steady it stands (`BALANCE`).

import { sfx } from '../sfx.js';
import { rumble } from '../rumble.js';
import { t } from '../lang.js';
import { VIEW } from '../config.js';

// Tossing an ice cream down by E (`ditch`): how near whoever wants it, and a shut door, E is not that, px.
// (`lady`: past the end of the old lady's lounger.)
const DITCH = { who: 110, door: 60, lady: 70 };

// What a tray can hold: how it is drawn (a piece of the ship's atlas on the tray, or drawn here),
// whether it runs out (`ms`: a melting cone, a cooling cup), whether it is too heavy to hop with.
export const LOADS = {
    lunch: { draw: 'cloche' },
    cone: { draw: 'cone', ms: 45000, bare: true },
    // (Not filled: in her hands only while she looks into it at the machine, then down on the floor, `looksPuzzled`.)
    stub: { draw: 'stub', bare: true },
    // The coffee (the Great Outdoors' station, src/world/coffee.js): the user's cup on its saucer, no tray (their own Paint
    // edit, `coffee-saucer`); `coffee-pour` the cup under the tap while it fills, and not filled, as the stub. Its steam from the coffee's middle (`spout`).
    coffee: { thing: 'coffee-saucer', bare: true, ms: 50000, hot: true, spout: [0, 8] },
    'coffee-pour': { thing: 'coffee-saucer', bare: true },
    // (The old lady's mojito, the green one of her wish: the user, 2026-12-14; tools/build_oldlady.py.)
    // (Its round bar tray generated, the user's 11Z, 2026-12-14: assets/source/things/tray-mojito/.)
    cocktail: { draw: 'mojito', tray: 'mojito' },
    // (On a tray of its own, the user's 12T, 2026-12-17.)
    cake: { thing: 'wedding-cake', tray: 'cake', fragile: true },
    canister: { thing: 'canister', heavy: true, bare: true },
    // The stage manager's pills (region 3): the bottle alone in her hands (the user, 2026-11-26), up the aft stairs to him.
    pills: { thing: 'pills-bottle', bare: true },
    // The deliveries (plan-the-rest §5 3.2), each a tray with its own rule. 1, the vase of flowers (deck 8 midships): a
    // narrower tray (`tray`, px; the user, 2026-11-23), the bouquet before her face, and round the screen the flowers
    // she sees the hallway through (`view`, the user's frame: `assets/source/things/delivery/`).
    vase: { thing: 'delivery-vase', tray: 18, view: 'flower-frame' },
    // 2, the pot of tea (deck 10 midships): it cools as the coffee does, steam from its
    // spout; a tray 22 px long and 3 tall (the user, 2026-11-23: "a bit thinner"); the pot drawn by hand
    // (`assets/source/things/delivery/draw_teapot.py`), its spout the way she faces.
    tea: { thing: 'delivery-teapot', tray: 22, ms: 45000, hot: true, spout: [9, 7] },
    // 3, the stack of pillows (deck 9 aft): on her forearms, no tray (the user, 2026-11-23: her tray pose first); the low
    // hop as every load (the user: "why does she jump too high?", the plan's full jump dropped); three pillows, each a piece
    // (`stack`, on the one under it), so that a spill scatters them (`soft`: they tumble flat; the user: "they fall down as
    // a single block"); the top one slides off ahead of her when she stops short from a run (`slides`), and E at it puts it
    // back (her crouch, `carry-crouch`).
    pillows: { thing: 'delivery-pillow-bottom', stack: ['delivery-pillow-mid', 'delivery-pillow-top'], bare: true, soft: true, slides: true },
};

// Stopping short with the pillows: a run of at least `runS` s at more than `fast` px/s, then her speed under `still` px/s on
// the floor; the top pillow slides `ahead` px on before it lands.
export const SLIDE = { runS: 0.3, fast: 100, still: 5, ahead: 14 };

// Her crouch with a load (`carry-crouch`'s three frames): where the load stands in each, as `HOP_HOLDS` (her fists measured:
// 4, 8 and 13 px lower than standing), and each frame's time going down (back up the same, reversed).
export const CROUCH_HOLDS = [[14, 27], [14, 23], [14, 18]];
export const CROUCH_MS = 90;

// The soft serve in its cone with `h` rows of ice cream, its top leaning `lean` px, as a texture's name: a cone of
// `CONE_ROWS` is the one she carries (`load-cone`), so that what she fills at the machine is what she has in her hands
// (the user, 2026-12-07: it shrank as she let go). 13 px wide, the cone's middle in the texture's, its tip on the bottom row.
export const CONE_ROWS = 8;
const coneWide = j => [3, 3, 5, 5, 5, 7, 7, 7][j] ?? 9;         // (a row's width by how far it is from the top)
export function coneTexture(scene, h, lean = 0) {
    const key = `swirl-${h}-${lean}`;
    if (scene.textures.exists(key)) return key;
    const g = scene.make.graphics({ x: 0, y: 0, add: false }), y = h;
    g.fillStyle(0x2e222f, 1).fillTriangle(2, y, 11, y, 6.5, y + 9).fillRect(3, y, 7, 1);
    g.fillStyle(0xe6904e, 1).fillTriangle(3, y + 1, 10, y + 1, 6.5, y + 8);
    g.fillStyle(0xab6f3a, 1).fillRect(5, y + 2, 1, 1).fillRect(7, y + 3, 1, 1).fillRect(6, y + 5, 1, 1);
    for (let i = 0; i < h; i++) {
        const j = h - 1 - i, wide = coneWide(j), off = Math.round((lean * i) / 12);
        // (Where a coil is wider than the one over it, its first row is mostly outline.)
        const inner = (j === 0 ? 2 : Math.min(wide, coneWide(j - 1))) - 2;
        g.fillStyle(0x2e222f, 1).fillRect(6.5 - wide / 2 + off, y - 1 - i, wide, 1);
        if (inner > 0) g.fillStyle([0, 2, 8, 11].includes(i) ? 0xf9d9c8 : 0xffffff, 1).fillRect(6.5 - inner / 2 + off, y - 1 - i, inner, 1);
    }
    g.generateTexture(key, 13, h + 9);
    g.destroy();
    return key;
}

// Her hop with a load (`carry-rise`, `carry-apex`, `carry-fall` in her sheet): where the load stands in each, [px ahead of
// her middle, px up from her feet], by her fists (the user, 2026-11-23: it hung in the air before her as she jumped).
// (A tray whose top surface is a row under its handles' tips: what stands on it stands on that row. The vase's, the
// user's A of 2026-12-11.)
const TRAY_LIP = { 'tray-18': 1, 'tray-22': 2, 'tray-mojito': 3, 'tray-cake': 1 };   // (the tea's: rows 0 and 1 its handles, its pot on its rim, row 2)
const HOP_HOLDS = [['carry-rise', [7, 28]], ['carry-apex', [10, 19]], ['carry-fall', [11, 18]]];
// On the atrium's double staircase (src/world/horseshoe.js; her clips `carry-stairs-up`, `carry-stairs-down`): the same, by
// her fists there, her forearms level at her waist, 3 and 1 px nearer her than in her walk (measured in her sheet: 9 px
// ahead and 31 to 33 up going up, 11 and 29 to 32 coming down; her walk's are 13 and 29 to 31 for [14, 31]). Her back
// or her front to us (`carry-stairs-up-away`, `carry-stairs-down-to`), the load is at her middle as in a lift.
const STAIR_HOLDS = { up: [10, 33], down: [12, 32] };

// A fragile load's balance (the user, 2026-12-17, "A and B"): its lean, -1 (over on the left) to 1 (over on the right), in the world's
// directions, so that the way it leans is the way to step. A second of walking away from the lean adds `walk`, toward it takes
// `right` off; standing takes `settle` off. Each start throws it back by `jerk`, each stop ahead by as much; a landing adds `landing` to the way
// it leans. `gust`: a second of moving in a gust's blow (the sun deck's, plan-the-rest §7f, 7), aft, as it carries her. `warn`: from
// here on it trembles, with a warning. (No hint: the user, 2026-12-17, "it is not need here".)
export const BALANCE = { walk: 0.12, right: 0.9, settle: 0.2, jerk: 0.08, landing: 0.35, gust: 0.25, warn: 0.66 };
// The cake's tiers as it leans: the rows where its middle and its bottom one begin, and how far the middle and the top one slide at 1, px.
const TIERS = { rows: [12, 20], slide: [3, 7] };
// Its fall (the user, 2026-12-17: "make the cake spill look more real"; a generated clip, tools/build_cake_fall.py): each frame's ms; the frame a knock starts
// from; the one she lets the tray go at; how far back the tray has slid in the picture by each, px, taken out so that it stays in her hands; those the tiers and the tray come down at; where in the frame the tray's middle and the floor are; how far from what is
// left of it, px, she must be for it to be behind her, and it goes once it is out of the picture by `gone`.
const FALL = { ms: [70, 60, 60, 60, 60, 60, 55, 55, 50, 45, 50, 60, 60, 60, 60], knocked: 3, letGo: 8, slid: [0, 0, 1, 1, 2, 3, 4, 8, 12], splats: [9, 10], clang: 14, tray: 36, floor: 76, w: 96, h: 80, clear: 50, gone: 70 };
function leaningCake(scene, k) {
    const key = `cake-lean-${k}`, T = scene.textures;
    if (T.exists(key)) return key;
    const f = T.getFrame('things', 'wedding-cake'), n = TIERS.slide[1], w = f.cutWidth, h = f.cutHeight, [a, b] = TIERS.rows;
    const tex = T.createCanvas(key, w + 2 * n, h), g = tex.getContext();
    for (const [y0, y1, dx] of [[b, h, 0], [a, b, Math.round(TIERS.slide[0] * k / n)], [0, a, k]]) {
        g.drawImage(f.source.image, f.cutX, f.cutY + y0, w, y1 - y0, n + dx, y0, w, y1 - y0);
    }
    tex.refresh();
    return key;
}

export class Carry {
    constructor(world) {
        this.world = world;
        this.scene = world.scene;
        this.kind = null;
        this.items = [];
    }

    textures() {
        const s = this.scene;
        const make = (key, w, h, draw) => {
            if (s.textures.exists(key)) return;
            const g = s.make.graphics({ x: 0, y: 0 }, false);
            draw(g);
            g.generateTexture(key, w, h);
            g.destroy();
        };
        make('tray', 26, 4, g => {
            g.fillStyle(0x2e222f, 1).fillRect(1, 0, 24, 4);
            g.fillStyle(0xc7dcd0, 1).fillRect(2, 1, 22, 2);
            g.fillStyle(0xffffff, 1).fillRect(3, 1, 8, 1);
        });
        // (The vase's, `tray-18`, is a generated picture since 2026-12-11: assets/ship/tray-18.png, src/scenes/BootScene.js.)
        // (The teapot's: as long as the pot and its cup, a row thinner. A generated picture since 2026-12-12, loaded as `tray-22`:
        // assets/ship/tray-tea.png, src/scenes/BootScene.js; this stands in only if it did not load.)
        make('tray-22', 22, 3, g => {
            g.fillStyle(0x2e222f, 1).fillRect(1, 0, 20, 3);
            g.fillStyle(0xc7dcd0, 1).fillRect(2, 1, 18, 1);
            g.fillStyle(0xffffff, 1).fillRect(3, 1, 6, 1);
        });
        make('load-cloche', 18, 12, g => {
            g.fillStyle(0x2e222f, 1).fillEllipse(9, 12, 18, 22);
            g.fillStyle(0xc7dcd0, 1).fillEllipse(9, 12, 16, 20);
            g.fillStyle(0xffffff, 1).fillRect(5, 4, 3, 2);
            g.fillStyle(0x2e222f, 1).fillRect(7, 0, 4, 3);
            g.fillStyle(0xf9c22b, 1).fillRect(8, 1, 2, 1);
        });
        // A soft serve in its cone: a proper swirl, and a stub.
        make('load-cone', 9, 17, g => {
            g.fillStyle(0x2e222f, 1).fillTriangle(0, 8, 9, 8, 4.5, 17).fillRect(1, 5, 7, 4).fillRect(2, 2, 5, 3).fillRect(3, 0, 3, 2);
            g.fillStyle(0xe6904e, 1).fillTriangle(1, 9, 8, 9, 4.5, 16);
            g.fillStyle(0xab6f3a, 1).fillRect(3, 10, 1, 1).fillRect(5, 11, 1, 1).fillRect(4, 13, 1, 1);
            g.fillStyle(0xffffff, 1).fillRect(2, 6, 5, 2).fillRect(3, 3, 3, 3).fillRect(4, 1, 1, 2);
            g.fillStyle(0xf9d9c8, 1).fillRect(2, 7, 5, 1).fillRect(3, 5, 3, 1);
        });
        make('load-stub', 9, 12, g => {
            g.fillStyle(0x2e222f, 1).fillTriangle(0, 3, 9, 3, 4.5, 12).fillRect(2, 1, 5, 3);
            g.fillStyle(0xe6904e, 1).fillTriangle(1, 4, 8, 4, 4.5, 11);
            g.fillStyle(0xab6f3a, 1).fillRect(3, 5, 1, 1).fillRect(5, 6, 1, 1).fillRect(4, 8, 1, 1);
            g.fillStyle(0xffffff, 1).fillRect(3, 2, 3, 2);
        });
        // (The ice cream mix's canister is generated: `things`' `canister`, the user's choice of three, 2026-11-24.)
    }

    // (`?carry=<load>`: in her hands from the start, for testing.)
    start(kind) {
        if (kind && LOADS[kind]) this.take(kind);
    }

    // E at a source: the thing is in her hands.
    take(kind) {
        const s = this.scene, D = s.DEPTH, load = LOADS[kind];
        this.drop();
        this.textures();
        this.kind = kind;
        this.until = load.ms ? s.time.now + load.ms : null;
        const top = load.thing ? s.add.image(0, 0, 'things', load.thing)
            : load.frame ? s.add.image(0, 0, 'shipart', load.frame) : s.add.image(0, 0, `load-${load.draw}`);
        top.setOrigin(0.5, 1).setDepth(D.player + 0.012);
        this.lean = 0;
        this.st = null;
        this.run = 0;
        this.items = [top];
        // (A stack of pieces, each on the one under it.)
        for (const piece of load.stack ?? []) this.items.push(s.add.image(0, 0, 'things', piece).setOrigin(0.5, 1));
        if (!load.bare) this.items.unshift(s.add.image(0, 0, load.tray ? `tray-${load.tray}` : 'tray').setOrigin(0.5, 1).setDepth(D.player + 0.011));
        this.world.add(this.items);
        this.world.carry = { kind, ...load };
        sfx.take();
        this.world.refresh();
        this.update();
    }

    drop() {
        this.clearFallen();
        this.items.forEach(i => i.destroy());
        this.items = [];
        this.kind = null;
        this.world.carry = null;
    }

    // Handed over: gone from her hands (the story takes it from there).
    give() {
        const kind = this.kind;
        this.drop();
        this.world.refresh();
        return kind;
    }

    // A bump: the tray goes flying, with a clatter. Never a scare. Whatever she has on her: no
    // tangerine saves a tray (the user, 2026-11-19; docs/plan-the-rest.md §3 1.2a). `own`: her own
    // feet (a load swayed over, into a pool with it). (`what`, `opts`: what hit her, as
    // `scareContact`'s; only the blink after a gull's take keeps it.)
    spill(fromX, own = false, what = null, opts = {}) {
        if (!this.kind) return;
        const s = this.scene, p = s.player;
        if (!own && s.isSafe()) return;
        this.clearFallen();
        const away = p.x >= fromX ? 1 : -1;
        const flying = this.items, kind = this.kind;
        if (LOADS[kind].fragile) flying.at(-1).setTexture('things', LOADS[kind].thing);
        // (Into water with it there is no floor for it.)
        if (LOADS[kind].fragile && (s.grounded || !own)) return this.topple(own ? Math.sign(p.x - fromX) || 1 : away, own, opts.still);
        if (!opts.toss) rumble('spill');
        // (The steel canister rings; pillows land soft; anything else is crockery, or lands like it.)
        if (this.kind === 'canister') sfx.clang();
        else if (this.kind === 'pills') sfx.rattle();
        else if (LOADS[kind].soft) sfx.flump();
        else if (['cake', 'cone', 'stub'].includes(this.kind)) s.time.delayedCall(opts.toss ? 460 : 0, () => sfx.splat());
        else if (opts.toss) s.time.delayedCall(460, () => sfx.crash());
        else sfx.crash();
        this.items = [];
        this.kind = null;
        this.world.carry = null;
        // (Each turned about its middle and set down on the floor she stands on by how tall it stands once turned, never
        // into it (the user, 2026-11-23: the vase sank through the floor): the tray upside down, what was on it on its
        // side.)
        const floor = s.grounded ? p.y : (s.takeoffY ?? p.y);
        // (Soft things, the pillows, tumble apart and land flat, each its own way: the higher in the stack, the further.)
        const soft = LOADS[kind]?.soft;
        flying.forEach((img, k) => {
            const tray = img.texture.key.startsWith('tray') && flying.length > 1;
            const turn = tray || soft ? 180 : 270, half = (turn % 180 ? img.width : img.height) / 2;
            img.setOrigin(0.5, 0.5).setPosition(img.x, img.y - img.height / 2);
            const far = soft ? [10, 34, 58][k] ?? 30 : 26 + k * 10, rise = soft ? 12 + k * 9 : 18;
            s.tweens.add({ targets: img, x: img.x + away * far, angle: away * (soft ? turn * (k % 2 ? 1 : 2) : turn), duration: soft ? 560 + k * 90 : 520 });
            s.tweens.add({ targets: img, y: img.y - rise, duration: 180, ease: 'Quad.easeOut', yoyo: false,
                onComplete: () => s.tweens.add({ targets: img, y: floor - half, duration: 300, ease: 'Quad.easeIn',
                    onComplete: () => {
                        // (A cone out of her hands in the Great Outdoors' gull's stretch: it is down for it and off with it,
                        // the user, 2026-11-27; `grab` in src/world/hazards.js. Measured from the floor, as the cone lies.)
                        if ((kind === 'cone' || kind === 'stub') && this.world.foodGulls?.gull_go?.grab(img, kind, floor)) return;
                        s.tweens.add({ targets: img, alpha: 0, delay: 700, duration: 300, onComplete: () => img.destroy() });
                    } }) });
        });
        if (!opts.toss) s.smash(p.x + away * 20, p.y - 8, false);      // (its own sound is above)
        // A start, no more: she is knocked back a step. (`still`: a hit that plays its own gag as well, the trays.)
        if (!opts.still) {
            p.body.velocity.x = away * 120;
            p.body.velocity.y = -90;
            this.world.say(t('say.oops'), 700);
        }
        this.world.refresh();
    }

    // The wedding cake goes over to `dir`: its tiers come apart off the tipping tray and smash on the floor, one after another, the tray after them. Gone over by
    // itself (`own`), she stands with the tray till it is off it, lets go and starts back; knocked out of her hands, she goes on from the knock. What is left lies there
    // until she has left it behind.
    topple(dir, own, still = false) {
        const s = this.scene, p = s.player, w = this.world, [tray] = this.items, floor = s.grounded ? p.y : (s.takeoffY ?? p.y);
        const img = s.add.sprite(tray.x, floor, 'cake-fall', own ? 0 : FALL.knocked).setDepth(p.depth + 0.02);
        img.setOrigin((dir > 0 ? FALL.tray : FALL.w - FALL.tray) / FALL.w, FALL.floor / FALL.h).setFlipX(dir < 0);
        this.items.forEach(i => i.destroy());
        this.items = [];
        this.kind = null;
        w.carry = null;
        w.add([img]);
        rumble('spill');
        const from = s.time.now, at = [], x0 = img.x;
        FALL.ms.reduce((t, ms, k) => (at[k] = t, k < (own ? 0 : FALL.knocked) ? t : t + ms), 0);
        let k = -1, rests = false;
        const tick = () => {
            const t = s.time.now - from, n = at.findLastIndex((a, j) => a <= t && j >= (own ? 0 : FALL.knocked));
            for (; k < n; k++) {
                if (FALL.splats.includes(k + 1)) sfx.at(img.x + dir * 30, floor).splat();
                if (k + 1 === FALL.clang) sfx.at(img.x, floor).clang();
            }
            img.setFrame(Math.max(n, 0)).setX(x0 + dir * FALL.slid[Math.max(0, Math.min(n, FALL.letGo))]);
            rests ||= n === FALL.ms.length - 1;
            // (In front of her while it falls and while she is in it; behind her once she has stepped clear, as any heap on the floor.)
            if (rests && Math.abs(p.x - (img.x + dir * 12)) > FALL.clear) img.setDepth(s.DEPTH.player - 0.01);
            const v = s.cameras.main.worldView, off = Math.abs(p.y - floor) > 40 && s.grounded || img.x < v.x - FALL.gone || img.x > v.right + FALL.gone;
            img.setVisible(!s.overview);
            if (rests && off) { s.events.off('postupdate', tick); img.destroy(); }
        };
        s.events.on('postupdate', tick);
        if (own) {
            w.cut(async () => {
                w.say(t('say.ohno'), 900);
                await w.wait(at[FALL.letGo]);
                // (The tray lets go of: she starts back from it.)
                if (s.anims.exists('her-start-back')) p.anims.play('her-start-back');
                await w.wait(at.at(-1) - at[FALL.letGo] + 250);
                s.pose('stand');
            });
            // (Her hands still out under the tray.)
            p.anims.stop();
            p.setTexture('her', s.cache.json.get('her-meta').anims['carry-stand'][0]);
        } else if (!still) {
            p.body.velocity.x = dir * 120;
            p.body.velocity.y = -90;
            w.say(t('say.oops'), 700);
        }
        w.refresh();
    }

    // E with an ice cream or the old lady's mojito (the user, 2026-12-19; a fresh one is on Topsiders' bar at once) and nothing there to use it on: she tosses it down in front of her (the user, 2026-12-17: "We can also ditch the ice cream cone at any
    // time by pressing E"), so that she can fill another. Not a step short of whoever wants it, nor of a shut door across the deck: E
    // pressed a little early there would cost her the cone. True if E was such a load's.
    ditch() {
        if (this.kind !== 'cone' && this.kind !== 'cocktail') return false;
        const s = this.scene, p = s.player, P = this.world.progress, near = (x, y, d) => Math.abs(p.x - x) < d && Math.abs(p.y - y) < 12;
        const kid = this.world.people.byId.npc_kid, him = this.world.people.byId.npc_husband;
        const lady = this.world.people.byId.npc_oldlady, half = this.world.data.topdeck?.lady.half ?? 0;
        if (this.kind === 'cocktail' ? lady?.on && near(lady.x, lady.y, half + DITCH.lady)
            : kid?.on && !P.has('kid_fed') && near(kid.x, kid.y, DITCH.who) || him?.on && near(him.x, him.y, DITCH.who)) return true;
        if (s.route === 'inside' && s.bulkheads.some(b => !b.open && near(b.x, b.floor, DITCH.door))) return true;
        this.spill(p.x - (p.flipX ? -1 : 1), true, null, { still: true, toss: true });
        return true;
    }

    // A load she sees the world through (`view`: the vase's flowers): a picture the screen's size round its edges, on the
    // screen's own layer under the HUD (so a look-out's zoom leaves it as it is), faded in as she takes it and out as it
    // leaves her hands; not while something is seen close, nor in a view zoomed out from her.
    showView() {
        const s = this.scene, key = this.kind && LOADS[this.kind].view;
        // (Never in a view zoomed out from her, a look-out's or the outside view: the user, 2026-11-23.)
        const zoomedOut = !!s.overview || s.cameras.main.zoom < VIEW.zoom - 0.01;
        const on = !!key && !s.viewing && !s.intro && !zoomedOut;
        if (on && (!this.view || this.view.texture.key !== key)) {
            this.view?.destroy();
            this.view = s.add.image(0, 0, key).setOrigin(0).setScale(VIEW.width / s.textures.get(key).getSourceImage().width).setAlpha(0);
            s.uiLayer.addAt(this.view, 0);
        }
        if (!this.view) return;
        const dt = Math.min(0.05, s.game.loop.delta / 1000);
        this.view.alpha = zoomedOut ? 0 : on ? Math.min(1, this.view.alpha + dt / 0.35) : Math.max(0, this.view.alpha - dt / 0.35);
        this.view.setVisible(this.view.alpha > 0);
    }

    // Each frame: the tray rides in front of her, at her hands; a load that runs out is lost.
    update() {
        if (!this.kind) return;
        const s = this.scene, p = s.player;
        const front = p.flipX ? -1 : 1;
        // (In her hop's three poses the load is where her fists are in that frame, px ahead of her middle and up:
        // tucked, her hands come nearer her feet; `assets/source/her/carry-jump/`.)
        const hold = HOP_HOLDS.find(([pose]) => s.herFrames?.[pose] === p.frame.name);
        // (Turned to face us, in the lift and the like, the load is at her middle in front of her; her back to us, at her
        // middle behind her; in profile again, at her hands. The user, 2026-11-23.)
        const fr = p.texture.key === 'her' ? Number(p.frame.name) : NaN;
        const F = s.herFrames ?? {};
        const on = clip => s.herAnims?.[clip]?.includes(fr);
        const facing = fr === F['carry-front'] || fr === F.front || on('carry-stairs-down-to') ? 1
            : fr === F['carry-back'] || fr === F.back || on('carry-stairs-up-away') ? -1 : 0;
        const stair = on('carry-stairs-up') ? STAIR_HOLDS.up : on('carry-stairs-down') ? STAIR_HOLDS.down : null;
        const [dx, up] = facing ? [0, 31] : this.crouchHold ?? stair ?? (hold ? hold[1] : [14, 31]);
        const x = Math.round(p.x + front * dx), y = Math.round(p.y - up + (s.grounded ? 0 : -1));
        let top = y;
        // (Drawn as she is, one step nearer us, the tray under its load: her depth wherever she is, behind a flight's wall or a
        // deck's floor on the stairs, in a pool, and her blink after a scare. The user, 2026-11-23: the vase was drawn over
        // the decks while she went up the stairs behind them. Her back to us, one step behind her, the load still over its
        // tray.)
        const n = this.items.length;
        // (`inHand`: her hand in front of it too, the ice cream held by its cone as she stands up from the machine.)
        const near = (img, k) => img.setDepth(p.depth + 0.001 * (facing < 0 || this.inHand ? k - n : k + 1)).setAlpha(p.alpha);
        this.items.forEach(near);
        for (const img of this.items) {
            // (Turned the way she faces: the teapot's spout ahead of her.)
            img.setPosition(x, top).setFlipX(p.flipX).setVisible(p.visible);
            // (What is on a tray stands on its top row; a stack's top on the rest.)
            top -= img.texture.key.startsWith('tray') ? img.height - 1 - (TRAY_LIP[img.texture.key] ?? 0) : LOADS[this.kind].stack ? img.height : 0;
        }
        this.slides();
        if (LOADS[this.kind].fragile && this.balance()) return;
        // A hot cup or pot steams (less as it cools): a pot from its spout's tip (`spout`, px ahead of its middle and up).
        const load = LOADS[this.kind];
        if (load.hot && p.visible && s.time.now > (this.steamAt ?? 0)) {
            this.steamAt = s.time.now + 260 + (1 - (this.left() ?? 1)) * 700;
            const [sx, sy] = load.spout ?? [0, 6];
            const wisp = s.add.rectangle(x + front * sx + Phaser.Math.Between(-1, 1), top - sy - 2, 1, 3, 0xffffff, 0.8).setDepth(this.items.at(-1).depth + 0.0005);
            this.world.add([wisp]);
            s.tweens.add({ targets: wisp, y: wisp.y - 12, x: wisp.x + Phaser.Math.Between(-3, 3), alpha: 0, duration: 700, onComplete: () => wisp.destroy() });
        }
        if (this.until && s.time.now > this.until) {
            // Melted, or gone cold: it is no use now.
            const kind = this.kind;
            this.drop();
            this.world.say(kind === 'cone' ? '💧' : '❄', 900);
            this.world.refresh();
        }
    }

    // The pillows' rule: stopped short from a run, the top pillow slides on ahead of her and lands on the floor.
    slides() {
        const s = this.scene, p = s.player, load = LOADS[this.kind];
        if (!load.slides || this.fallen || s.mode !== 'play') { this.run = 0; return; }
        const dt = Math.min(0.05, s.game.loop.delta / 1000), vx = Math.abs(p.body.velocity.x);
        if (vx > SLIDE.fast) this.run += dt;
        else if (vx < SLIDE.still && s.grounded) {
            if (this.run >= SLIDE.runS) this.slideOff();
            this.run = 0;
        }
    }

    slideOff() {
        const s = this.scene, p = s.player, w = this.world;
        const img = this.items.pop(), dir = p.flipX ? -1 : 1, floor = p.y;
        const x = Math.round(img.x + dir * SLIDE.ahead);
        img.setDepth(s.DEPTH.player - 0.01);          // (on the floor, behind her as she crosses it)
        s.tweens.add({ targets: img, x, duration: 420, ease: 'Quad.easeOut' });
        s.tweens.add({ targets: img, y: img.y - 4, duration: 120, ease: 'Quad.easeOut',
            onComplete: () => s.tweens.add({ targets: img, y: floor, duration: 260, ease: 'Quad.easeIn', onComplete: () => sfx.at(x, floor).flump() }) });
        w.say(t('say.whoa'), 700);
        // (E at it: she crouches and it goes back on top.)
        this.fallen = { id: 'pillow_fallen', x, y: floor, route: s.route, items: [img], reach: 36, interact: () => this.pickUp() };
        w.things.push(this.fallen);
    }

    clearFallen() {
        if (!this.fallen) return;
        const w = this.world, i = w.things.indexOf(this.fallen);
        if (i >= 0) w.things.splice(i, 1);
        this.fallen.items.forEach(img => img.destroy());
        this.fallen = null;
    }

    // E at the fallen pillow: she crouches with the stack, the pillow goes back on top, she stands.
    pickUp() {
        const s = this.scene, p = s.player, w = this.world, f = this.fallen;
        if (!f || !this.kind || w.picking) return false;
        w.picking = true;
        const frames = s.cache.json.get('her-meta').anims['carry-crouch'];
        p.setFlipX(f.x < p.x);
        w.cut(async () => {
            const at = k => { p.anims.stop(); p.setTexture('her', frames[k]); this.crouchHold = CROUCH_HOLDS[k]; this.update(); };
            for (const k of [0, 1, 2]) { at(k); await w.wait(CROUCH_MS); }
            // (Down: the pillow comes up from the floor onto the stack, in a little arc.)
            const img = f.items[0], rest = this.items.at(-1);
            w.things.splice(w.things.indexOf(f), 1);
            this.fallen = null;
            img.setDepth(p.depth + 0.003).setFlipX(p.flipX);
            const tx = rest.x, ty = rest.y - rest.height;
            sfx.flump();
            await w.tween({ targets: img, x: { value: tx, ease: 'Sine.easeInOut' }, y: { value: ty, ease: 'Back.easeOut' }, duration: 220 });
            img.setPosition(tx, ty);
            this.items.push(img);
            this.update();
            await w.wait(110);
            for (const k of [2, 1, 0]) { at(k); await w.wait(CROUCH_MS); }
            this.crouchHold = null;
            w.picking = false;
        });
        return true;
    }

    // A fragile load's balance (the cake, `BALANCE`): its lean by what her feet do, and its tiers drawn so. True if it has gone over.
    balance() {
        const s = this.scene, p = s.player, dt = Math.min(0.05, s.game.loop.delta / 1000), B = BALANCE;
        const vx = p.body.velocity.x, moving = Math.abs(vx) > 20, dir = Math.sign(vx);
        this.st ??= { moving, dir, since: 0, air: 0 };
        const st = this.st;
        if (s.mode === 'play') {
            // (A start or a stop counts once it has lasted a moment, a landing after a real hop: her
            // speed and her footing both flicker for a frame now and then.)
            st.since = moving !== st.moving ? st.since + dt : 0;
            if (st.since > 0.07) {
                st.moving = moving;
                st.since = 0;
                if (dir) st.dir = dir;
                this.lean += (moving ? -1 : 1) * st.dir * B.jerk;
            } else if (moving && st.moving && dir !== st.dir) {
                // (Turned on the move: a stop and a start at once.)
                st.dir = dir;
                this.lean -= 2 * dir * B.jerk;
            }
            if (moving) this.lean -= dir * (this.lean * dir > 0 ? B.right : B.walk) * dt;
            else this.lean -= Math.sign(this.lean) * Math.min(Math.abs(this.lean), B.settle * dt);
            // (In a gust's blow, every moment she moves; standing still, nothing.)
            if (moving && this.world.winds.some(g => g.phase(s.time.now) === 'blow' && g.out())) this.lean += B.gust * dt;
            if (!s.grounded) st.air += dt;
            else {
                if (st.air > 0.12) this.lean += (Math.sign(this.lean) || -st.dir) * B.landing;
                st.air = 0;
            }
        }
        const k = Math.abs(this.lean);
        // (Its warning, once each time it passes two thirds of the way over.)
        if (k > B.warn && !this.warned) sfx.wobble();
        this.warned = k > B.warn;
        // (The tiers, whole px; about to go over, the top one trembles. Her picture turned, the cake's is too.)
        const n = TIERS.slide[1], shake = this.warned && Math.floor(s.time.now / 70) % 2 ? 1 : 0;
        const px = Math.max(-n, Math.min(n, Math.round(this.lean * n) - Math.sign(this.lean) * shake));
        this.items.at(-1).setTexture(leaningCake(s, p.flipX ? -px : px)).setOrigin(0.5, 1);
        if (k < 1 || !s.grounded) return false;
        this.spill(p.x - Math.sign(this.lean) * 10, true);
        return true;
    }

    // How much of a melting or cooling load is left, 1 to 0 (for a fragile one: how steady it
    // stands); null for one that keeps.
    left() {
        if (this.kind && LOADS[this.kind].fragile) return Math.max(0, 1 - Math.abs(this.lean));
        if (!this.kind || !this.until) return null;
        const ms = LOADS[this.kind].ms;
        return Math.max(0, (this.until - this.scene.time.now) / ms);
    }
}
