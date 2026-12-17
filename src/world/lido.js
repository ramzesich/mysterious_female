// Region 6's part of the story (GAME_DESIGN.md §6.1.3 "Lido", docs/population.md deck 11 and scene
// 7), mixed into the Story: Bumbot fishing at the pool and what the kid's water pistol does about it,
// the pool draining; the kid on the aft pool deck (a hazard, then an ally); the soft serve machine
// and its swirl; the cone for the kid, the canister, the table with her husband; the chess set, the
// hot tub. Places come from maps/world.json (`lido`).

import { PLAYER, SWIM, POOL, CHESS, HOT_TUB, METER } from '../config.js';
import { sfx } from '../sfx.js';
import { t } from '../lang.js';
import { writeSave } from '../save.js';
import { soakRide, runFrame } from './movers.js';
import { drawMeter } from './meter.js';
import { CONE_ROWS, CROUCH_HOLDS, CROUCH_MS, coneTexture } from './carry.js';

const M = 48;
// The swirl: how long a full bar takes (ms), and where it is nothing, a stub, perfect (the green), or too much (the red).
// (`aside`: px from the spout she crouches at, to one side, the cone's wafer in her hands: the user, 2026-12-07, "She should
// hold it by the cone"; `rise`: where its tip is from her [px ahead, px up] in each frame of her standing up with it.)
const SWIRL = { ms: 2400, none: 0.14, perfect: METER.good, over: METER.bad, aside: 13, rise: [[13, 12], [13, 19], [14, 25]] };
// The mix's can into the machine (`loadMix`): the machine's own middle, px from its piece's; how far from it she stands; her pictures (`load-up`) with the can going up, [picture,
// px ahead, its foot's px up, ms], a moment over the top, and down inside, [picture, px up, ms]: 28 px, its lid then under the machine's top.
const LOADING = { mid: 2, ahead: 20, up: [[0, 18, 33, 130], [1, 20, 40, 130], [2, 20, 46, 130]], holdMs: 160, down: [[2, 40, 170], [1, 30, 220], [0, 18, 200]] };
// Too much of it (`toppled`): ms she still has hold of the cone as it leans; the cone stands in its splat before the gull comes; what is left lies, then fades.
const CONE_FALL = { held: 300, gull: 500, lie: 1500, fade: 700 };
// The kiss at his table: her place from his middle (px), how many hearts, ms between them.
const KISS = { dx: 6, hearts: 7, every: 450 };
const KID = { walk: 46, run: 150, sees: 4 * M, jet: 3 * M, every: 2500, tell: 480, hide: 10000, fruit: 15000 };
// (His gun's nozzle from his feet: level, and tilted up at the gulls; measured in the built sheet, the kid made again
// 2026-12-05, `assets/source/people/kid2-raw/`. The old pistol's was 13 ahead, 25 up.)
const NOZZLE = { level: [22, -21], up: [13, -45] };
// Near-catch 5's scene (docs/pool-remake-log.md). The hot tub: the rows of its picture from `rim` down are its near
// wall, drawn again in front of whoever is in it; the kid stands in it `in` px over the deck, `duck` px lower right
// down out of sight, `peek` px lower with his cap showing over the near rim; his pistol's muzzle from his feet.
const TUB = { rim: 15, in: 12, duck: 34, peek: 24, muzzle: [-21, -27] };
// Bumbot in it: how far into the pool from her he lands (px), how deep he swims (his feet under the surface, so that
// his head and back show over it), how deep he goes as he plunges in (his feet, all of him under), his paddle (px/s), where his paws are from the lever's grip, how he is thrown.
const CAT = { in: 44, swim: 12, under: 27, paddle: 52, paw: 2, over: 38, lands: 42, short: 5 };

export const lido = {
    setupLido() {
        const s = this.scene, w = this.world, L = w.data.lido, D = s.DEPTH, P = this.P;
        if (!L) return;
        this.L = L;
        // Near-catch 5 has its own scene: he fishes at the first pool's aft rim, facing the water (his `fish` clip since
        // he was made again, 2026-11-24: a paw down over the rim at the water; he batted at the air, the lever behind him,
        // and the user read it as scratching a pole).
        const cat = s.cats.find(c => c.flag === 'bb5');
        if (cat) {
            cat.custom = true;
            cat.sprite.setFlipX(true);
        }
        this.poolCat = cat;
        // The drain's lever on its stand, by the rim (tools/build_pool.py: armed, its swing, thrown).
        const lay = this.leverLay = s.cache.json.get('pool-layout').lever;
        const strip = s.textures.get('pool-lever-strip');
        for (let i = 0; i < lay.frames; i++) if (!strip.has(i)) strip.add(i, 0, i * lay.w, 0, lay.w, lay.h);
        this.lever = s.add.image(L.leverX + lay.dx, L.y + lay.dy, 'pool-lever-strip', P.has('drain') ? lay.frames - 1 : 0).setOrigin(0)
            .setDepth(D.props - 0.03);
        // The kid is in the hot tub, not behind it: in front of its far rim and its water, behind its near wall (the
        // tub's own picture drawn again from its near rim down).
        const tubPic = w.mapPiece('hot-tub', L.tubX, L.y), kidIn = this.who('npc_kid_tub');
        if (tubPic && kidIn) {
            this.tubFront = s.add.image(tubPic.x, tubPic.y, 'shipart', tubPic.frame.name).setOrigin(tubPic.originX, tubPic.originY)
                .setDepth(tubPic.depth + 0.004).setCrop(0, TUB.rim, tubPic.width, tubPic.height - TUB.rim);
            w.add([this.tubFront]);
            kidIn.sprite.setDepth(tubPic.depth + 0.002).setY(this.tubBase());
        }
        // Its water bubbling (the user, 2026-12-05): the whole tub in each frame over the map's own, the walls, the front
        // rim and the steps its own pixels (tools/build_hot_tub.py); her soak in it a clip of her own over it, and the
        // steam while she soaks (`hotTub`).
        if (tubPic) {
            this.tubWater = w.add(s.add.sprite(tubPic.x, tubPic.y, 'hot-tub-water', '0-w20').setOrigin(tubPic.originX, tubPic.originY)
                .setDepth(tubPic.depth + 0.001));
            this.tubMeta = s.cache.json.get('hot-tub-her-meta');
            const H = this.tubMeta;
            this.tubClip = w.add(s.add.sprite(L.tubX + H.dx, L.y + H.dy, 'hot-tub-her', 0).setOrigin(0).setDepth(tubPic.depth + 0.003)
                .setVisible(false));
            this.steamG = w.add(s.add.graphics().setDepth(tubPic.depth + 0.005));
        }
        // (The tub's aft side: the scene starts once it is in the picture.)
        this.tubAft = tubPic ? tubPic.x + tubPic.width * (1 - tubPic.originX) : L.tubX + 26;
        // The kid's jets of water; the chess pawn she moves. (No wet paw prints after Bumbot: the user dropped his
        // prints everywhere, 2026-11-24.)
        this.jetG = s.add.graphics().setDepth(D.player + 0.2);
        // The pawn she pushes and the king that falls, each on its square, standing on the board's mat (`CHESS`; the
        // board's middle is `chessX`); once she has, the pawn on its new square and the king lying, for good. The king
        // is behind the knight (the user, 2026-12-05).
        const sq = n => L.chessX + (n - 4.5) * CHESS.square, done = this.P.save.seen.includes('sec_chess');
        this.pawn = s.add.image(sq(done ? CHESS.pawnTo : CHESS.pawn), L.y - CHESS.mat, 'chess-pawn').setOrigin(0.5, 1).setDepth(D.decor + 0.3);
        const K = this.kingMeta = s.cache.json.get('chess-king-meta');
        this.king = s.add.sprite(sq(CHESS.king) - Math.floor(K.width / 2) - K.left, L.y - CHESS.mat - K.foot, 'chess-king', done ? K.n - 1 : 0)
            .setOrigin(0, 0).setDepth(D.decor + 0.29);
        // The machine: the cone under its spout, the swirl's meter.
        this.mCone = s.add.image(0, 0, coneTexture(s, 0)).setOrigin(0.5, 1).setDepth(D.props + 0.04).setVisible(false);
        this.mMeter = s.add.graphics().setDepth(D.fx + 0.4).setVisible(false);
        this.catG = s.add.graphics().setDepth(D.poolWater + 0.03);
        // (His jump's frames carry a rise of their own: how far his lowest paw is over each frame's foot, so that a leap
        // can be placed by his paws.)
        this.jumpGap = {};
        const jump = s.anims.get('bumbot-jump');
        if (jump) {
            const src = s.textures.get('bumbot').getSourceImage();
            const cv = document.createElement('canvas'), cx = cv.getContext('2d', { willReadFrequently: true });
            for (const { frame: f } of jump.frames) {
                cv.width = f.cutWidth;
                cv.height = f.cutHeight;
                cx.clearRect(0, 0, cv.width, cv.height);
                cx.drawImage(src, f.cutX, f.cutY, f.cutWidth, f.cutHeight, 0, 0, f.cutWidth, f.cutHeight);
                const d = cx.getImageData(0, 0, cv.width, cv.height).data;
                let last = cv.height - 1;
                scan: for (; last > 0; last--) for (let x = 0; x < cv.width; x++) if (d[(last * cv.width + x) * 4 + 3] > 0) break scan;
                this.jumpGap[f.name] = cv.height - 1 - last;
            }
        }
        // (What it wants while it is empty, over it when E is pressed at it: the mix's can.)
        this.mWish = s.popups.make('thought', () => ({ x: L.machineX, y: L.y - 42, top: L.y - 46 }), 2).setText('', { icon: 'canister', bob: true }).setVisible(false);
        w.add([this.lever, this.jetG, this.catG, this.pawn, this.king, this.mCone, this.mMeter]);
        w.things.push({ id: 'src_icecream', x: L.machineX, y: L.y, route: 'inside', items: [], reach: 22, interact: () => this.machine() });
        w.things.push({ id: 'sec_chess', x: L.chessX, y: L.y, route: 'inside', items: [], reach: 26, until: 'seen:sec_chess', interact: () => this.chess() });
        w.things.push({ id: 'sec_hottub', x: L.tubX, y: L.y, route: 'inside', needs: 'bb5', items: [], reach: 22, interact: () => this.hotTub() });
        // The kid: ducked down in the hot tub until the beat (his cap over its rim); on the deck after.
        const kid = this.who('npc_kid');
        if (kid) {
            kid.mode = 'patrol';
            kid.dir = -1;
            kid.nextSquirt = 0;
            kid.pauseUntil = 0;
        }
        this.refreshLido();
    },

    // What shows by what has happened: the lever.
    refreshLido() {
        const P = this.P, L = this.L;
        if (!L) return;
        if (this.lever && !this.tubBusy) this.lever.setFrame(P.has('drain') ? this.leverLay.frames - 1 : 0);

    },

    updateLido(dt, time, input) {
        this.mWish?.setVisible(time < (this.wishUntil ?? 0) && !this.P.has('refilled') && this.scene.mode === 'play' && this.scene.route === 'inside');
        const s = this.scene, L = this.L;
        if (!L) return;
        const her = s.player;
        const near = Math.abs(her.y - L.y) < 300;
        if (!near) return;
        // (The tub's near wall drawn again is only for the kid in it: it does not pulse with the tub.)
        this.tubFront?.setVisible(!!this.who('npc_kid_tub')?.on);
        // (Washed as the tub on the map is; in its full colours while it pulses, src/highlight.js setting that.)
        if (this.tubWater) {
            const full = !String(this.tubWater.frame.name).endsWith('-w20');
            this.tubWater.setFrame(`${Math.floor(time / HOT_TUB.waterMs) % 8}${full ? '' : '-w20'}`);
        }
        if (this.steamG) this.drawSteam(time);
        // (Right down in the tub his legs reach under the deck: his picture is cut at its floor, or they hang through
        // deck 10's ceiling; the user, 2026-11-24. Above the floor the tub's near wall hides him.)
        const kid = this.who('npc_kid_tub');
        if (kid?.on) {
            const sp = kid.sprite, fh = sp.frame.height, top = sp.y - fh * sp.originY;
            sp.setCrop(0, 0, sp.frame.width, Math.max(0, Math.min(fh, L.y - top)));
        }
        this.poolWatch(time);
        // (Upright in the water through the scene: her picture is the ship scene's, asked for each frame.)
        if (this.poolUp && s.mode === 'scripted' && s.pool) s.swimShow(dt, true, false);
        this.kidInTub(time);
        this.kidOnDeck(dt, time);
        this.swirling(dt, time, input);
        if (this.soaking && time > this.soaking.from && (input.jumpPressed || input.activatePressed || input.leftPressed || input.rightPressed
            || input.upPressed || input.downPressed)) this.soaking.out = true;
    },

    // --- Near-catch 5 (population §6.7) ---------------------------------------------------------

    // She comes to him swimming (the pool fills the deck from side to side), or along the rim. From the water the
    // scene starts where she first has both of them in the picture, him and the hot tub behind him (the user,
    // 2026-11-25: "When Bumbot and the bubble bath behind him are visible, I want the sequence to start"; it started
    // 112 px short of the rim, the tub cut by the picture's edge, and swam her on to the rim).
    poolWatch() {
        const s = this.scene, L = this.L, cat = this.poolCat, her = s.player;
        if (!cat || cat.gone || cat.hidden || this.P.has('bb5') || s.route !== 'inside') return;
        const pool = L.pools[0], view = s.cameras.main.worldView;
        const seen = cat.sprite.x - 24 >= view.x && this.tubAft + POOL.seen <= view.right;
        const swimming = s.mode === 'swim' && s.pool && s.pool.x1 === pool.x1 && her.x > pool.x1 - 260 && seen;
        const onFloor = her.body.enable && (her.body.blocked.down || her.body.touching.down);
        const onDeck = s.mode === 'play' && onFloor && Math.abs(her.y - L.y) < 4 && Math.abs(her.x - cat.sprite.x) < 76;
        if (swimming || onDeck) this.poolBeat(swimming);
    },

    // The scene (remade 2026-11-24, docs/pool-remake-log.md). From the deck beside him she dives at him, he hops over
    // her dive, and she is in the pool; from here on it is the same as when she comes to him swimming: under him at
    // the rim, nose to nose. The kid stands up in the hot tub behind him and squirts him in the back: out over her head
    // he goes, into the water behind her. He paddles back past her to the rim, his head and back over the surface, hops
    // out, shakes himself dry; then away aft, by the nearest high thing: up onto the drain lever's grip, which goes over
    // under him toward the hot tub and throws him across it; the kid ducks. The lever thrown, the pool drains.
    // **From the water it is watched** (the user, 2026-11-25: "She stops, peeks out of the water, cries; the kid and
    // Bumbot start their scene; she watches it until Bumbot escapes, then the controls are returned"): she stops where
    // she is, comes upright with her head out of the water and calls; he sits up from his fishing; the kid, the jet;
    // he comes down in the water in front of her and paddles back to the rim; the rest the same. She is not moved.
    async poolBeat(swimming) {
        const s = this.scene, w = this.world, L = this.L, cat = this.poolCat, her = s.player, D = s.DEPTH;
        const pool = s.pools.find(q => q.x1 === L.pools[0].x1), c = cat.sprite;
        const tub = this.who('npc_kid_tub'), lay = this.leverLay;
        const watching = swimming;
        const until = async (fn, ms = 4000) => { const t0 = s.time.now; while (!fn() && s.time.now - t0 < ms) await w.wait(16); };
        cat.gone = true;
        s.mode = 'scripted';
        s.script = null;
        her.body.setVelocity(0, 0);
        // (Her place in the water under him: a little short of the rim, so that her hand, stretched up, is a few px short
        // of him: at the rim itself it lay on his chest.)
        const surface = pool ? pool.y : L.y + 4, rim = L.pools[0].x1, home = c.x, spot = rim - SWIM.margin - CAT.short;
        // (Him in a leap along an arc: his paws from where they are to a place, `lift` px over the straight line at its
        // middle; his jump's clip from frame `from`, paced to last the leap, its own rise taken out frame by frame.)
        const gap = () => this.jumpGap[c.frame.name] ?? 0;
        const paws = { x: c.x, y: c.y };
        const hop = (x1, y1, ms, lift, from = 1) => {
            const n = s.anims.get('bumbot-jump').frames.length;
            c.play({ key: 'bumbot-jump', startFrame: from });
            c.anims.timeScale = (n - from) / 12 * 1000 / ms;
            const x0 = paws.x, y0 = paws.y, k = { v: 0 };
            return w.tween({ targets: k, v: 1, duration: ms, onUpdate: () => {
                paws.x = x0 + (x1 - x0) * k.v;
                paws.y = y0 + (y1 - y0) * k.v - lift * 4 * k.v * (1 - k.v);
                c.setPosition(paws.x, paws.y + gap());
            } }).then(() => { c.anims.timeScale = 1; });
        };
        // (Crouched as he lands, his paws at a place: the jump's last frame, held.)
        const crouch = (x, y) => {
            const fr = s.anims.get('bumbot-jump').frames;
            c.play('bumbot-jump');
            c.anims.pause(fr.at(-1));
            paws.x = x;
            paws.y = y;
            c.setPosition(x, y + gap());
        };
        const sit = () => { c.play('bumbot-sit'); c.anims.setCurrentFrame(c.anims.currentAnim.frames.at(-1)); c.anims.pause(); };
        // (Under him at the rim she looks up out of the water and stretches an arm up after him, and holds it there,
        // straining, still lying in the water as she swims: her own clip, generated from her swim's first frame; the
        // user, 2026-11-24.)
        const reach = () => {
            if (!s.anims.exists('her-swim-reach')) return s.pose('swim', 0);
            her.anims.timeScale = 1;
            her.anims.play('her-swim-reach');
            her.anims.chain('her-swim-strain');
        };
        s.tweens.killTweensOf(c);
        c.setScale(1);
        // (From his fishing, whose frames stand `BUMBOT.under` px low, back onto the deck, sitting.)
        const sitUp = () => { c.y = paws.y = cat.floor; c.setFlipX(true); sit(); };
        if (watching) {
            // She stops, comes up out of the water and calls; he goes on fishing until he hears her.
            her.setFlipX(false);
            this.poolUp = true;
            await until(() => s.swimUp >= 1);
            her.anims.play('her-swim-cry');
            her.anims.timeScale = 1;
            await w.wait(POOL.callAt);
            s.cryOut(POOL.callMs);
            await w.wait(180);
            sitUp();
            await w.wait(POOL.callMs);
        } else {
            sitUp();
            her.setFlipX(c.x < her.x);
            s.pose('stand');
            await w.wait(200);
            s.cryOut(1200);
            await w.wait(380);
            if (pool) {
                her.body.enable = false;
                // He hops straight up out of her hands and comes down where he sat.
                sfx.at(c.x, c.y).meow();
                const up = hop(home, L.y, 560, 46);
                if (her.x >= c.x) {
                    // From aft of him: a flat dive under his hop, off the rim and in.
                    if (s.anims.exists('her-tripfall')) her.anims.play('her-tripfall');
                    else s.pose('fall');
                    await w.tween({ targets: her, x: rim + 6, duration: Math.abs(her.x - rim - 6) * 3.4 + 80 });
                } else {
                    // On the rim's edge already: a grab at the air, a step back, and off it.
                    if (s.anims.exists('her-reach')) her.anims.play('her-reach');
                    await w.wait(260);
                    s.pose('fall');
                }
                await w.tween({ targets: her, x: rim - 34, y: surface + SWIM.float, duration: 280, ease: 'Quad.easeIn' });
                s.splash(her.x, surface);
                sfx.splash();
                her.setDepth(D.swimmer);
                s.pose('swim', 0);
                await up;
                c.setFlipX(true);
                sit();
                await w.wait(350);
                // She comes up under him.
                her.setFlipX(false);
                s.pose('swim', 0.8);
                await w.tween({ targets: her, x: spot, duration: Math.abs(spot - her.x) * 12 });
                reach();
                swimming = true;
                s.swimUp = 0;
                await w.wait(700);
            }
        }
        // The kid stands up in the hot tub behind him, and lets fly.
        this.tubBusy = true;
        const tubUp = this.tubBase() - TUB.duck;
        if (tub) {
            // (A peek of his under way would take him down again.)
            s.tweens.killTweensOf(tub.sprite);
            tub.dir = -1;
            this.people.place(tub);
            sfx.at(tub.x, tub.y).giggle();
            await w.tween({ targets: tub.sprite, y: tubUp, duration: 240, ease: 'Back.easeOut' });
            this.people.play(tub, 'squirt', { stay: true });
        }
        await w.wait(300);
        // (From his gun's nozzle as he stands up in the tub, the kid made again 2026-12-05; `TUB.muzzle` was the old pistol's.)
        const mx = tub ? tub.sprite.x + tub.dir * NOZZLE.level[0] : L.tubX + TUB.muzzle[0], my = tubUp + (tub ? NOZZLE.level[1] : TUB.muzzle[1]);
        sfx.at(mx, my).jet();
        this.jet(mx, my, c.x + 7, L.y - 13, 420);
        await w.wait(200);
        // Hit in the back: out over the water he goes, over her head, and in behind her; her arm comes down.
        if (swimming && !watching) s.pose('swim', 0);
        c.setFlipX(true);
        sfx.at(c.x, c.y).meow();
        // (Watched from the water he comes down in front of her; with her under him at the rim, behind her.)
        const inX = watching ? Math.min(rim - 36, her.x + POOL.plunge) : Math.max(L.pools[0].x0 + 30, spot - CAT.in);
        await hop(inX, surface + 8, 520, 30, 2);
        s.splash(inX, surface);
        s.splash(inX + 5, surface - 2);
        sfx.at(inX, surface).splash();
        if (swimming && !watching) her.setFlipX(true);
        // Under he goes, in sight through the water as she is (the user, 2026-11-24: he was gone from the picture
        // until he came up), turns, and comes up paddling for the rim, past her, his head and back over the water.
        c.setDepth(D.swimmer - 0.001).play('bumbot-run');
        c.anims.timeScale = 0.75;
        c.setPosition(inX, surface + 8);
        await w.tween({ targets: c, y: Math.min(surface + CAT.under, L.tankY + 4), duration: 240, ease: 'Quad.easeOut' });
        c.setFlipX(false);
        await w.tween({ targets: c, y: surface + CAT.swim, duration: 300, ease: 'Sine.easeInOut' });
        sfx.at(inX, surface).splashSmall();
        const wake = this.catG;
        await w.tween({ targets: c, x: rim - 9, duration: (rim - 9 - inX) / CAT.paddle * 1000, onUpdate: () => {
            if (swimming && !watching && c.x > her.x - 4) her.setFlipX(false);
            // (The water he pushes: a few light strokes at his chest and behind him.)
            const t = s.time.now;
            wake.clear();
            for (let i = 0; i < 4; i++) {
                const bx = c.x - 12 + i * 8 + Math.round(Math.sin(t / 90 + i * 1.7) * 2);
                wake.fillStyle(i % 2 ? 0xffffff : 0xc7e7ff, 0.9).fillRect(Math.round(bx), surface - (i % 2), 3, 1);
            }
        } });
        wake.clear();
        // Out over the rim, streaming, and he shakes himself dry.
        c.anims.timeScale = 1;
        c.setDepth(D.props);
        sfx.at(rim, surface).splashSmall();
        paws.x = c.x;
        paws.y = surface + 2;
        await hop(home, L.y, 300, 12, 2);
        if (s.anims.exists('bumbot-shake')) c.play('bumbot-shake');
        for (let i = 0; i < 16; i++) {
            const d = s.add.image(c.x, c.y - 12, 'dot').setTint(i % 3 ? 0x8fd3ff : 0xffffff).setDepth(D.fx);
            w.add([d]);
            const a = Math.PI * (1 + i / 15);
            s.tweens.add({ targets: d, x: d.x + Math.cos(a) * Phaser.Math.Between(16, 40), y: d.y + Math.sin(a) * Phaser.Math.Between(8, 26) + 14,
                alpha: 0, duration: 520, delay: 180 + i * 30, onComplete: () => d.destroy() });
        }
        sfx.at(c.x, c.y).splashSmall();
        await w.wait(820);
        // Away aft, by the nearest high thing: up onto the lever's grip.
        c.setFlipX(false);
        const grip = i => [L.leverX + lay.grips[i][0], L.y + lay.grips[i][1] + CAT.paw];
        paws.x = c.x;
        paws.y = L.y;
        await hop(...grip(0), 260, 10);
        crouch(...grip(0));
        await w.wait(90);
        // It goes over under him, toward the hot tub: he rides it down.
        sfx.at(L.leverX, L.y).creak();
        const thrown = lay.frames - 3;
        for (let i = 1; i <= thrown; i++) {
            this.lever.setFrame(i);
            crouch(...grip(i));
            await w.wait(60);
        }
        sfx.at(L.leverX, L.y).lever();
        sfx.at(L.leverX, L.y).clang();
        s.cameras.main.shake(180, 0.003);
        // And is thrown off it across the tub; the kid ducks.
        if (tub) s.tweens.add({ targets: tub.sprite, y: this.tubBase(), duration: 170, ease: 'Quad.easeIn' });
        sfx.at(c.x, c.y).mrrp();
        const landX = L.tubX + CAT.lands;
        const flung = hop(landX, L.y, 460, CAT.over, 2);
        // (The lever's bounce on its stop.)
        await w.wait(70);
        this.lever.setFrame(lay.frames - 2);
        await w.wait(70);
        this.lever.setFrame(lay.frames - 1);
        await flung;
        // Aft along the second pool's far side, and gone.
        c.play('bumbot-run').setDepth(D.decor + 0.05);
        sfx.at(c.x, c.y).scramble();
        const view = s.cameras.main.worldView;
        await w.tween({ targets: c, x: view.right + 60, duration: ((view.right + 60 - c.x) / 300) * 1000 });
        cat.away = true;
        c.setVisible(false).stop();
        this.tubBusy = false;
        // Play goes on, in the water if that is where she is; the flag pulls the plug (`drain`).
        if (swimming && pool) {
            // (Hers again as she is: upright in the water if she watched it, until she moves.)
            s.swimRest = watching ? SWIM.restMs : 0;
            this.poolUp = false;
            s.mode = 'swim';
            s.pool = pool;
            her.body.enable = false;
            her.setDepth(D.swimmer);
        } else {
            s.mode = 'play';
        }
        this.P.setFlag('bb5');
    },

    // Where the kid's feet are while he is right down in the tub, out of sight behind its near wall.
    tubBase() {
        return this.L.y - TUB.in + TUB.duck;
    },

    // Before the beat: now and then his eyes come up over the hot tub's rim, and go down again.
    kidInTub(time) {
        const tub = this.who('npc_kid_tub'), s = this.scene;
        if (!tub?.on || this.tubBusy || time < (this.tubAt ?? 0)) return;
        if (Math.abs(s.player.x - tub.x) > 700) return;
        this.tubAt = time + 3600;
        s.tweens.add({ targets: tub.sprite, y: this.tubBase() - (TUB.duck - TUB.peek), duration: 320, yoyo: true, hold: 700, ease: 'Sine.easeInOut' });
    },

    // A jet from a water pistol: drops along a line for a moment.
    jet(x0, y0, x1, y1, ms) {
        const s = this.scene, g = this.jetG, t0 = s.time.now;
        const ev = s.time.addEvent({ delay: 16, loop: true, callback: () => {
            const k = (s.time.now - t0) / ms;
            g.clear();
            if (k >= 1) {
                ev.remove();
                return;
            }
            // A stream 2 px thick, a point every 2 px of it: light blue over mid blue, white glints, so
            // that it reads against the pale sky and sea in the windows (the user chose it from six,
            // 2026-11-19; it was light blue and white dots).
            const reach = Math.min(1, k * 3), n = Math.max(4, Math.ceil(Math.abs(x1 - x0) * reach / 2));
            for (let i = 0; i <= n; i++) {
                const f = (i / n) * reach;
                const x = x0 + (x1 - x0) * f, y = y0 + (y1 - y0) * f + Math.sin(f * Math.PI) * -5;
                g.fillStyle(0x8fd3ff, 1).fillRect(x - 1, y, 2, 1);
                g.fillStyle(0x4d9be6, 1).fillRect(x - 1, y + 1, 2, 1);
                if (i % 6 < 2) g.fillStyle(0xffffff, 1).fillRect(x - 1, y, 2, 1);
            }
            if (k > 0.33) for (let i = 0; i < 5; i++) {
                g.fillStyle(i % 2 ? 0xffffff : 0x4d9be6, 1).fillRect(x1 + Math.cos(i * 1.7 + k * 20) * 6, y1 + Math.sin(i * 2.1 + k * 17) * 5, 2, 2);
            }
        } });
    },

    // --- The kid with the water pistol (population: `npc_kid`) ------------------------------------

    // Up and down the aft pool deck. Until he has had his soft serve he squirts her when she is in
    // front of him within four metres, every two and a half seconds: he brings the pistol up (the
    // tell), then a jet three metres long: "Splashed"; over the jet, or behind him, she is safe. The
    // dash sends him running to the far end, where he keeps his back turned ten seconds. With a cone
    // in her hands he stands and waits for it. Fed, he squirts the gulls instead.
    kidOnDeck(dt, time) {
        const k = this.who('npc_kid'), s = this.scene, w = this.world, L = this.L, P = this.P;
        if (!k?.on || k.state === 'acting') return;
        const her = s.player, dx = her.x - k.x;
        const playing = s.mode === 'play' && s.route === 'inside';
        const level = Math.abs(her.y - k.y) < 40;
        const fed = P.has('kid_fed');
        const cone = w.carry && (w.carry.kind === 'cone' || w.carry.kind === 'stub');
        const face = dir => { k.dir = dir; this.people.place(k); };
        const stand = () => { if (k.pose !== 'stand') { k.pose = 'stand'; this.people.idle(k); } };
        const step = (speed, clipSpeed = 1) => {
            k.x = Phaser.Math.Clamp(k.x + k.dir * speed * dt, L.kidA, L.kidB);
            k.pose = 'walk';
            if (!this.people.anim(k, 'walk', { speed: clipSpeed })) k.sprite.setFrame(k.meta.stand);
            this.people.place(k);
        };
        if (k.mode === 'hide') {
            if (time > k.waitUntil) {
                k.mode = 'patrol';
                k.pose = null;
                k.dir = -1;
            }
            return;
        }
        if (k.mode === 'flee') {
            k.dir = 1;
            step(KID.run, 2.2);
            if (k.x >= L.kidB) {
                k.mode = 'hide';
                k.waitUntil = time + KID.hide;
                k.sprite.anims.stop();
                k.sprite.setFrame(k.meta.back ?? k.meta.stand);
            }
            return;
        }
        if (k.mode === 'tell') {
            if (time < k.waitUntil) return;
            // The jet: along his line of fire, at the height of his hands.
            k.mode = 'patrol';
            k.pauseUntil = time + 420;
            k.nextSquirt = time + KID.every;
            const end = k.x + k.dir * KID.jet;
            this.jet(k.x + k.dir * NOZZLE.level[0], k.y + NOZZLE.level[1], end, k.y + NOZZLE.level[1] + 3, 380);
            sfx.at(k.x, k.y).jet();
            s.time.delayedCall(110, () => {
                const ahead = (her.x - k.x) * k.dir;
                const hit = s.mode === 'play' && s.route === 'inside' && ahead > 4 && ahead < KID.jet && her.y > k.y - 20 && Math.abs(her.y - k.y) < 40;
                if (!hit || P.has('kid_fed')) return;
                sfx.splashSmall();
                if (w.carry) return w.carryBox.spill(k.x, false, 'jet');
                // With none on her, the wet gag (16's, the user, 2026-11-19), and she squelches off
                // away from him. (From her run its clips start on an odd frame of her stride: the
                // hit waits for one, a frame at most.)
                const soak = (tries) => {
                    if (s.mode !== 'play') return;
                    if (runFrame(her) % 2 === 0 && tries > 0) return s.time.delayedCall(16, () => soak(tries - 1));
                    s.scareContact(k.x, 'jet', { ride: soakRide(s, L.y, her.x >= k.x ? 1 : -1) });
                };
                soak(10);
            });
            return;
        }
        // Her shout sends him running.
        if (!fed && playing && level && s.isLunging() && Math.abs(dx) < KID.sees) {
            k.mode = 'flee';
            sfx.at(k.x, k.y).oh();
            return;
        }
        // A cone for him: he waits for it, turned to her; not on the spot of the security officer on his knees at a
        // lounger, but a step clear of him first (the user, 2026-11-19: the two of them in one place, the eating hidden).
        if (!fed && cone && playing && level && Math.abs(dx) < 6 * M) {
            // (He kneels facing `front`, his net and head 30 px before his middle, his legs 42 behind; the kid 10 px clear.)
            const riv = this.who('riv_loungers'), front = riv?.sprite.flipX ? -1 : 1;
            const rel = riv?.on ? (k.x - riv.x) * front : Infinity;
            if (rel > -46 && rel < 40) {
                let away = rel >= -6 ? front : -front;
                const to = riv.x + away * (away === front ? 40 : 46);
                if (to < L.kidA || to > L.kidB) away = -away;
                face(away);
                step(KID.walk);
                return;
            }
            face(dx < 0 ? -1 : 1);
            stand();
            return;
        }
        if (time < k.pauseUntil) {
            stand();
            return;
        }
        if (!fed && playing && level && dx * k.dir > 6 && Math.abs(dx) < KID.sees && time > k.nextSquirt) {
            k.mode = 'tell';
            k.waitUntil = time + KID.tell;
            k.pose = 'aim';
            if (!this.people.anim(k, 'squirt')) k.sprite.setFrame(k.meta.stand);
            sfx.at(k.x, k.y).giggle();
            return;
        }
        // The security officer on his knees at a lounger gets it too, now and then; and, once the
        // kid is on her side, the gulls overhead.
        const riv = this.who('riv_loungers');
        if (riv?.on && riv.state !== 'acting' && time > (k.nextRival ?? 6000) && (riv.x - k.x) * k.dir > 20 && Math.abs(riv.x - k.x) < 110) {
            k.nextRival = time + 14000;
            k.pauseUntil = time + 700;
            stand();
            this.jet(k.x + k.dir * NOZZLE.level[0], k.y + NOZZLE.level[1], riv.x, riv.y - 20, 380);
            sfx.at(k.x, k.y).jet();
            s.time.delayedCall(200, () => sfx.at(riv.x, riv.y).grumble());
            this.people.play(riv, 'shake');
            return;
        }
        if (fed && time > (k.nextGull ?? 0)) {
            k.nextGull = time + 6400;
            this.kidGulls(k);
            return;
        }
        step(KID.walk);
        if (k.x <= L.kidA || k.x >= L.kidB) {
            face(k.x <= L.kidA ? 1 : -1);
            k.pauseUntil = time + 500;
        }
    },

    // At the gulls overhead, once he is on her side: the gun tilted up (`raise`), a squirt up into the sky with his smirk
    // (`squirtup`, the jet from its nozzle), the gun lowered (`raise` played back). (The user, 2026-12-05: the gun held
    // level; tilted up for the gulls.)
    async kidGulls(k) {
        const s = this.scene, w = this.world, R = k.meta.anims.raise;
        k.state = 'acting';
        k.pose = 'gulls';
        await this.people.play(k, 'raise', { stay: true });
        const shot = this.people.play(k, 'squirtup', { stay: true });
        await w.wait(180);
        this.jet(k.x + k.dir * NOZZLE.up[0], k.y + NOZZLE.up[1], k.x + k.dir * 46, k.y - 118, 420);
        sfx.at(k.x, k.y).jet();
        await shot;
        for (let i = R.length - 1; i >= 0; i--) {
            k.sprite.setFrame(R[i]);
            await w.wait(100);
        }
        k.state = 'idle';
        k.pose = null;
        k.pauseUntil = s.time.now + 300;
    },

    // Her cry draws his fire: he turns and squirts at her at once (in a lunge he runs and hides
    // instead: kidOnDeck). Once he is on her side, nothing.
    kidHeard(cry) {
        const k = this.who('npc_kid'), s = this.scene, her = s.player;
        if (!k?.on || k.state === 'acting' || this.P.has('kid_fed') || s.isLunging()) return;
        if (k.mode === 'flee' || k.mode === 'hide' || k.mode === 'tell' || !this.world.hears(k.x, k.y)) return;
        k.dir = her.x < k.x ? -1 : 1;
        this.people.place(k);
        k.mode = 'tell';
        k.waitUntil = s.time.now + 160;
        k.pose = 'aim';
        if (!this.people.anim(k, 'squirt')) k.sprite.setFrame(k.meta.stand);
    },

    // A tangerine thrown to him: he catches it, turns his back and eats it out of sight (his hands
    // hold his water pistol in every pose he has), and keeps his back turned 15 s
    // (docs/plan-three-uses.md §2). Spent.
    kidOffered(t) {
        const k = this.who('npc_kid'), s = this.scene;
        if (!t.thrown || !k?.on || k.state === 'acting' || k.mode === 'flee' || !s.loose.near(t, k.x, k.y, 14, 50)) return false;
        // (Caught at his front, facing where it came from; then his back to her.)
        k.dir = t.img.body.velocity.x > 0 ? -1 : 1;
        k.mode = 'patrol';
        this.people.place(k);
        const img = s.loose.claim(t).setPosition(k.x + k.dir * 8, k.y - 24).setDepth(k.sprite.depth + 0.01);
        sfx.at(k.x, k.y).take();
        k.state = 'acting';
        s.time.delayedCall(450, () => {
            img.destroy();
            k.state = 'idle';
            k.pose = null;
            k.mode = 'hide';
            k.waitUntil = s.time.now + KID.fruit;
            k.sprite.anims.stop();
            k.sprite.setFrame(k.meta.back ?? k.meta.stand);
            for (let i = 0; i < 3; i++) s.time.delayedCall(700 + i * 1300, () => sfx.at(k.x, k.y).munch());
        });
        return true;
    },

    // E at him with what she has made: a stub he hands back to the deck, with a face; a proper
    // swirl he eats, and from then on he is on her side. She hands it over from a step away (if she
    // is closer, she steps back first, so that she does not stand over him), and is free as soon as
    // it is in his hand: he eats, or turns the stub down, by himself (the user, 2026-11-19: she
    // hid him while he ate, and could not move).
    feedKid() {
        const k = this.near('npc_kid', 44), w = this.world, s = this.scene;
        if (!k || this.P.has('kid_fed') || k.mode === 'flee') return false;
        const kind = w.carry?.kind;
        if (kind !== 'cone' && kind !== 'stub') {
            if (w.carry) return false;
            w.nudge(k);
            return true;
        }
        const state = k.state;
        k.state = 'acting';
        w.cut(async () => {
            const her = s.player, GAP = 24;
            const side = Math.sign(her.x - k.x) || -(k.dir || 1);
            const spot = k.x + side * GAP;
            if (Math.abs(her.x - k.x) < GAP - 2) {
                // (A step back to arm's length: away from him, then round to face him.)
                her.setFlipX(side < 0);
                s.pose('run', 0.6);
                await w.tween({ targets: her, x: spot, duration: Math.abs(spot - her.x) / 60 * 1000 });
                s.pose('stand');
            }
            her.setFlipX(k.x < her.x);
            k.dir = her.x < k.x ? -1 : 1;
            this.people.place(k);
            this.people.idle(k);
            k.state = 'acting';
            await w.wait(200);
            w.carryBox.give();
            const img = s.add.image(her.x + (her.flipX ? -12 : 12), her.y - 31, kind === 'cone' ? 'load-cone' : 'load-stub').setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.05);
            w.add([img]);
            sfx.give();
            // (A proper cone into his fist as his eating clip's first frame holds it: 10 px before his middle, its tip
            // 21 px up (the kid made again, 2026-12-05); a stub to his hand.)
            const to = kind === 'cone' ? { x: k.x + k.dir * 10, y: k.y - 21 } : { x: k.x + k.dir * 9, y: k.y - 22 };
            await w.tween({ targets: img, ...to, duration: 340, ease: 'Sine.easeInOut' });
            img.setDepth(k.sprite.depth + 0.01);
            // (In his hand: she is free; what he does with it goes on by itself.)
            this.kidHas(k, img, kind, state);
        });
        return true;
    },

    // The kid with what she gave him: a stub turned down, or a proper swirl eaten.
    async kidHas(k, img, kind, state) {
        const w = this.world, s = this.scene;
        if (kind === 'stub') {
            // He looks at it, and at her.
            await w.wait(500);
            for (let i = 0; i < 2; i++) {
                k.dir = -k.dir;
                this.people.place(k);
                await w.wait(170);
                k.dir = -k.dir;
                this.people.place(k);
                await w.wait(170);
            }
            await w.tween({ targets: img, y: k.y - 1, x: img.x + k.dir * 8, angle: 100, duration: 300, ease: 'Quad.easeIn' });
            sfx.at(img.x, k.y).plop();
            // (A pool gull is down for it and off with it, as the Great Outdoors' with a cone; the user, 2026-11-27. It had sat
            // on it and pecked while it faded.)
            if (!w.foodGulls?.gull_pool?.grab(img, 'stub', k.y, 400)) {
                s.tweens.add({ targets: img, alpha: 0, delay: 900, duration: 500, onComplete: () => img.destroy() });
            }
            k.state = state === 'acting' ? 'idle' : state;
            k.pose = null;
            k.nextSquirt = s.time.now + 3000;
            return;
        }
        // (His eating clip has the cone in his fist, his gun tucked under his other arm: licks, the swirl smaller,
        // then a bite of the cone. `assets/source/people/kid2-raw/README.md`; the old one's `kid-eat-cone/`.)
        img.destroy();
        // (Fed from the moment he has it: his bubble asking for one goes, and the machine has given its last.)
        this.P.setFlag('kid_fed');
        const eating = this.people.play(k, 'eat', { times: 1 });
        for (const f of [3, 6, 12]) s.time.delayedCall(f / 7 * 1000, () => sfx.at(k.x, k.y).munch());
        await eating;
        k.state = 'acting';
        for (let i = 0; i < 3; i++) {
            const heart = s.add.text(k.x + (i - 1) * 8, k.y - 50, '♥', { fontFamily: 'Verdana, sans-serif', fontSize: '9px', color: '#e83b3b', resolution: 4 })
                .setOrigin(0.5).setDepth(s.DEPTH.fx);
            w.add([heart]);
            s.tweens.add({ targets: heart, y: heart.y - 18 - i * 4, alpha: 0, duration: 1000, delay: i * 130, onComplete: () => heart.destroy() });
        }
        sfx.at(k.x, k.y).heart();
        await w.wait(700);
        k.state = 'idle';
        k.pose = null;
        // The machine has given its last: that is the next thing.
        sfx.done();
    },

    // --- The soft serve machine (§6.1.2) ----------------------------------------------------------

    // E at it. With the canister: she pours the mix in. Empty: it sputters. Else hold E: the swirl.
    machine() {
        const s = this.scene, w = this.world, P = this.P, L = this.L, her = s.player;
        if (w.carry?.kind === 'canister') {
            this.loadMix();
            return true;
        }
        if (w.carry) return false;
        if (!P.has('refilled')) {
            // Empty until it is filled, before the first cone (the user, 2026-12-17): a cough, a shake, and the mix's can in its bubble.
            sfx.at(L.machineX, L.y).cough();
            this.machineShakes(3);
            this.wishUntil = s.time.now + 2600;
            sfx.at(L.machineX, L.y).bubble();
            return true;
        }
        // The swirl: hers to time. She steps to the machine's side (the side she came from), clear of its spout, crouches facing
        // it with a cone in her hands (its spout is low: as at the coffee station, `carry-crouch`), and it fills while E is
        // held (`swirling`); then she stands up with it, or as it falls.
        const spout = L.machineX + 3, side = her.x < spout ? -1 : 1, stand = side < 0 ? spout - SWIRL.aside : spout + 1 + SWIRL.aside;
        // (`away`: the way it leans, and falls: away from her. `up`: how much higher than under the spout she has it yet.)
        const sw = this.swirl = { k: 0, away: -side, ready: false, up: null };
        w.cut(async () => {
            if (Math.abs(her.x - stand) > 1) {
                s.pose('run', 0.6);
                her.setFlipX(stand < her.x);
                await w.tween({ targets: her, x: stand, duration: Math.abs(stand - her.x) * 9 + 40 });
            }
            her.x = stand;
            her.setFlipX(side > 0);
            const frames = s.cache.json.get('her-meta').anims['carry-crouch'], box = w.carryBox;
            const at = f => { her.anims.stop(); her.setTexture('her', frames[f]); };
            for (const f of [0, 1, 2]) {
                if (this.swirl !== sw) return;
                at(f);
                sw.up = CROUCH_HOLDS[f][1] - CROUCH_HOLDS[2][1];
                await w.wait(CROUCH_MS);
            }
            if (this.swirl !== sw) return;
            sw.ready = true;
            const kind = await new Promise(resolve => { sw.resolve = resolve; });
            if (kind === 'gone') return;
            if (kind === 'toppled') await w.wait(CONE_FALL.held);
            for (const [n, f] of [2, 1, 0].entries()) {
                at(f);
                if (box.kind) {
                    box.crouchHold = SWIRL.rise[n];
                    box.update();
                }
                await w.wait(CROUCH_MS);
            }
            box.crouchHold = null;
            box.inHand = false;
            // With every errand done and him away from his table (from the catch on, after the ending too), it is hers: she
            // eats it where she stands (not a secret). While he is at his table every cone can be his (the user,
            // 2026-11-23).
            if (box.kind && this.P.has('table') && this.P.has('catch')) {
                box.drop();
                this.forHerself(kind);
            }
        });
        return true;
    },

    // The mix goes into the machine (the user, 2026-12-17: "the can has to go inside the machine"): she lifts the can over its top in both hands and lets it down into it, behind
    // its front, her hands down after it; it lands with a knock, the machine shakes and gurgles.
    loadMix() {
        const s = this.scene, w = this.world, L = this.L, her = s.player;
        const mid = L.machineX + LOADING.mid, side = her.x < mid ? -1 : 1, stand = mid + side * LOADING.ahead;
        w.cut(async () => {
            if (Math.abs(her.x - stand) > 1) {
                s.pose('run', 0.6);
                her.setFlipX(stand < her.x);
                await w.tween({ targets: her, x: stand, duration: Math.abs(stand - her.x) * 9 + 40 });
            }
            her.x = stand;
            her.setFlipX(side > 0);
            s.pose('stand');
            await w.wait(120);
            w.carryBox.give();
            const frames = s.cache.json.get('her-meta').anims['load-up'], front = this.machinePic();
            const at = f => { her.anims.stop(); her.setTexture('her', frames[f]); };
            const can = s.add.image(her.x - side * 14, L.y - 31, 'things', 'canister').setOrigin(0.5, 1).setDepth(her.depth - 0.001);
            w.add([can]);
            for (const [f, ahead, up, ms] of LOADING.up) {
                at(f);
                await w.tween({ targets: can, x: her.x - side * ahead, y: L.y - up, duration: ms, ease: 'Sine.easeOut' });
            }
            await w.wait(LOADING.holdMs);
            can.setDepth((front?.depth ?? s.DEPTH.decor) - 0.001);
            for (const [f, up, ms] of LOADING.down) {
                at(f);
                await w.tween({ targets: can, y: L.y - up, duration: ms });
            }
            can.destroy();
            sfx.at(mid, L.y).clang();
            s.pose('stand');
            this.machineShakes(6);
            sfx.at(mid, L.y).pour();
            await w.wait(650);
            sfx.done();
            this.P.setFlag('refilled');
        });
    },

    machinePic() {
        return this.machineImg ??= this.scene.worldLayer.list.find(o => /^ice-cream-machine/.test(o.frame?.name) && Math.abs(o.x - this.L.machineX) < 6);
    },

    // It shakes, a px to and fro.
    machineShakes(times) {
        const pic = this.machinePic();
        if (!pic) return;
        this.machineAt ??= pic.x;
        for (let i = 0; i <= times; i++) this.scene.time.delayedCall(i * 60, () => pic.setX(this.machineAt + (i === times ? 0 : i % 2 ? -1 : 1)));
    },

    swirling(dt, time, input) {
        const sw = this.swirl, s = this.scene, L = this.L;
        if (!sw) return;
        // (Its motor runs for as long as it pours, one held sound, and runs down when it stops.)
        const motorOff = () => {
            if (!sw.motor) return;
            sw.motor.stop(0.08);
            sw.motor = null;
            sfx.at(L.machineX, L.y).whirrDown();
        };
        if (s.mode !== 'scripted') {
            motorOff();
            this.swirl = null;
            this.mCone.setVisible(false);
            this.mMeter.setVisible(false);
            sw.resolve?.('gone');
            return;
        }
        // (On her way down to it: the cone in her hands.)
        if (!sw.ready && sw.up === null) return;
        // (Let go in the red, the last of it comes out at once, so that it always topples from full.)
        if (sw.over) sw.k = Math.min(1, sw.k + (dt * 3000) / SWIRL.ms);
        else if (sw.ready && input.activate) sw.k += (dt * 1000) / SWIRL.ms;
        if (sw.ready && input.activate && !sw.over && sw.k < 1) sw.motor ??= sfx.at(L.machineX, L.y).hold('whirr');
        else motorOff();
        const k = sw.k;
        // The cone in her hands under the spout, its swirl rising (in the green as high as the one she carries off, in the red
        // higher and leaning); and the meter.
        const cx = L.machineX + 3, cy = L.y - 21, over = Math.max(0, (k - SWIRL.over) / (1 - SWIRL.over));
        const rows = over ? CONE_ROWS + Math.round(over * 5) : Math.min(CONE_ROWS, Math.floor((k / SWIRL.perfect) * CONE_ROWS));
        this.mCone.setTexture(coneTexture(s, rows, sw.away * Math.round(over * 2))).setPosition(cx + 0.5, cy + 9 - sw.up).setVisible(true);
        if (!sw.ready) return;
        if (sw.over) this.mMeter.setVisible(false);
        else drawMeter(this.mMeter, L.machineX - 31, L.y - 86, k);
        if ((input.activate || sw.over) && k < 1) return;
        if (k > SWIRL.over && k < 1) {
            sw.over = true;
            return;
        }
        // Let go (or full to the top: it has gone over by itself).
        this.swirl = null;
        this.mMeter.setVisible(false);
        this.mCone.setVisible(false);
        if (k < SWIRL.none) return sw.resolve('none');
        if (!this.P.save.seen.includes('swirl')) {
            this.P.save.seen.push('swirl');
            writeSave(this.P.save);
        }
        const kind = k < SWIRL.perfect ? 'stub' : k <= SWIRL.over ? 'cone' : 'toppled';
        this.lastSwirl = kind;
        if (kind === 'toppled') this.toppled(cx, sw.away);
        else {
            if (kind === 'cone') sfx.done();
            // (In her hands where it filled; she stands up with it.)
            this.world.carryBox.crouchHold = SWIRL.rise[0];
            this.world.carryBox.inHand = true;
            this.world.carryBox.take(kind);
            // (A stub as high as it was filled.)
            if (kind === 'stub') this.world.carryBox.items[0].setTexture(coneTexture(s, Math.max(1, rows)));
        }
        sw.resolve(kind);
    },

    // Too much: the swirl leans away from her (`away`, -1 forward) and pulls the cone over; it lands ice cream first, spreads
    // out and settles, the cone sticking up out of it (the user, 2026-12-07; tools/build_cone_fall.py, its frames set from one
    // clock). Then the gull pulls the cone out and is off with it (`grab`), and the splat fades; if it is away, both fade.
    toppled(x, away) {
        const s = this.scene, w = this.world, L = this.L, C = s.cache.json.get('cone-fall');
        // (Its box's columns round the cone's own, or mirrored about it.)
        const left = x + (away < 0 ? C.x0 - C.tip : C.tip - C.x0 - C.w + 1);
        const img = s.add.image(left, L.y - C.floor + C.y0, 'cone-fall', 0).setOrigin(0, 0).setFlipX(away > 0).setDepth(s.DEPTH.props + 0.05);
        w.add([img]);
        w.say(t('say.oops'), 700);
        const fade = () => s.tweens.add({ targets: img, alpha: 0, delay: CONE_FALL.lie, duration: CONE_FALL.fade, onComplete: () => img.destroy() });
        const cone = { x: x + 0.5 + away * (C.tip - C.wafer), y: L.y };
        let k = 0, next = s.time.now + C.play[0][1];
        const step = () => {
            while (k < C.play.length - 1 && s.time.now >= next) {
                next += C.play[++k][1];
                if (C.play[k][0] === C.land) sfx.at(cone.x, L.y).plop();
            }
            img.setFrame(C.play[k][0]);
            if (k < C.play.length - 1) return;
            s.events.off('postupdate', step);
            s.time.delayedCall(CONE_FALL.gull, () => {
                const took = () => {
                    img.setFrame(C.splat);
                    fade();
                };
                if (!w.foodGulls?.gull_go?.grab(cone, 'wafer', L.y, 40, { up: C.waferUp + 6, took })) fade();
            });
        };
        s.events.on('postupdate', step);
    },

    forHerself(kind) {
        const s = this.scene, w = this.world, her = s.player;
        w.cut(async () => {
            const img = s.add.image(her.x + (her.flipX ? -9 : 9), her.y - 33, kind === 'cone' ? 'load-cone' : 'load-stub').setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.05);
            w.add([img]);
            // (Her clip holds her hand to her mouth: the cone is drawn in it.)
            if (s.anims.exists('her-lick')) {
                her.anims.play('her-lick');
                img.setPosition(her.x + (her.flipX ? -8 : 8), her.y - 37);
            } else s.pose('front');
            for (let i = 0; i < 3; i++) {
                await w.wait(650);
                img.setScale(1, 1 - (i + 1) * 0.28);
            }
            img.destroy();
            await w.wait(200);
            s.pose('stand');
        });
    },

    // --- Her husband, at the first table (population: `npc_husband`, `scn_table`) -----------------

    husband() {
        const h = this.near('npc_husband', 50), w = this.world, s = this.scene, P = this.P;
        if (!h) return false;
        const kind = w.carry?.kind;
        // A perfect cone: she sits down with him, every time while he is at his table (the user, 2026-11-23: "Feeding the
        // husband should work every time"); his book only the first time.
        if (kind === 'cone') {
            this.tableScene(h);
            return true;
        }
        if (P.has('table')) {
            if (!w.carry) {
                this.kiss(h);
                return true;
            }
            if (kind !== 'stub') return false;
            this.people.play(h, 'laugh');
            sfx.at(h.x, h.y).laugh();
            return true;
        }
        if (w.carry && kind !== 'stub' && kind !== 'cone') return false;
        // Not fed yet, her hands empty: he waves (the user, 2026-11-23), his bubble an ice cream until his first one.
        if (!w.carry) this.people.play(h, 'wave');
        // Not that one.
        if (kind === 'stub') {
            this.people.play(h, 'laugh');
            sfx.at(h.x, h.y).laugh();
        }
        w.nudge(h);
        return true;
    },

    // Once he has been fed, E with her hands empty (the user, 2026-11-23): he stands up from his chair facing us (his front
    // view; the chair's near arm and his far leg away meanwhile), she steps up a few px to his right with her back to us,
    // in front of him, and they kiss: hearts rise, more than at the meal; he sits back down, and she is hers again,
    // facing the way she was going.
    kiss(h) {
        const s = this.scene, w = this.world, L = this.L, her = s.player, P = this.people;
        const facing = her.flipX;
        w.cut(async () => {
            h.state = 'acting';
            h.sprite.anims.stop();
            h.sprite.setFrame(h.meta.front ?? h.meta.stand).setFlipX(false);
            h.underPic?.setVisible(false);
            h.coverPics.forEach(c => c.setVisible(false));
            const spot = Math.round(h.x) + KISS.dx;
            s.pose('run', 0.6);
            her.setFlipX(spot < her.x);
            her.body.enable = false;
            await w.tween({ targets: her, x: spot, duration: Math.abs(spot - her.x) * 11 + 60 });
            s.pose('back');
            await this.embraceKiss(h, spot, L.y);
            h.underPic?.setVisible(true);
            h.coverPics.forEach(c => c.setVisible(true));
            P.idle(h);
            her.setFlipX(facing);
            s.pose('stand');
            her.body.enable = true;
            her.body.reset(her.x, L.y);
        });
    },

    // The embrace and the kiss, she in front of him with her back to us at `spot`, he facing us (his table's, and since
    // 2026-12-02 the end of their dance at Bliss: the user, "add hug with the kiss after that"): her arms up round his
    // neck, his round her, his near hand on her back (drawn over her); hearts rise; they let go.
    // (`hearts`, `linger`: shorter at Bliss, the user, 2026-12-02: "shorten the kiss a bit, it's too long".)
    async embraceKiss(h, spot, y, { hearts = KISS.hearts, linger = 700 } = {}) {
        const s = this.scene, w = this.world, her = s.player, P = this.people;
        const hug = h.meta.anims.embrace && s.anims.exists('her-embrace');
        let hand = null;
        if (hug) {
            her.anims.play('her-embrace');
            await P.play(h, 'embrace', { stay: true });
            hand = s.add.image(h.sprite.x, h.sprite.y, 'hug-hand-2').setOrigin(0.5, 1).setDepth(s.DEPTH.player + 0.02);
            w.add([hand]);
        }
        for (let i = 0; i < hearts; i++) {
            await w.wait(KISS.every);
            const heart = s.add.text(spot - 3 + (i % 3) * 3, y - 66, '♥', { fontFamily: 'Verdana, sans-serif', fontSize: '9px', color: '#e83b3b', resolution: 4 })
                .setOrigin(0.5).setDepth(s.DEPTH.fx);
            w.add([heart]);
            sfx.heart();
            s.tweens.add({ targets: heart, y: heart.y - 26, x: heart.x + (i % 2 ? 4 : -4), alpha: 0, duration: 1200, onComplete: () => heart.destroy() });
        }
        await w.wait(linger);
        if (hug) {
            hand.destroy();
            her.anims.playReverse('her-embrace');
            h.sprite.anims.playReverse(`people-${h.who}-embrace`);
            await w.wait(420);
        }
    },

    // A proper cone of her own, and she sits down with him: they eat, looking at the wake; the
    // picture of the two of them stands on the table after; and he gives her the book he borrowed.
    tableScene(h) {
        const s = this.scene, w = this.world, L = this.L, her = s.player;
        w.cut(async () => {
            // (She stands 12 px past the table's middle, facing him, and sits back into the patio chair across from
            // him: her clip lands her back on its backrest, 7 px further back than first placed, the user, 2026-11-23;
            // the chair's near arm is drawn again over her lap, as over his. Her cone is the one she carried, in her
            // fist in every frame: `assets/source/her/sit-cone/`.)
            const seat = L.tableX + 12;
            s.pose('run', 0.6);
            her.setFlipX(seat < her.x);
            her.body.enable = false;
            await w.tween({ targets: her, x: seat, duration: Math.abs(seat - her.x) * 11 + 60 });
            her.setFlipX(true);
            const sat = s.anims.exists('her-sit-cone');
            let arm = null;
            if (sat) {
                w.carryBox.give();
                arm = s.add.image(2 * L.tableX - (h.cover?.[0]?.x ?? L.tableX - 17), L.y, 'shipart', 'patio-chair-arm-w20').setOrigin(0.5, 1).setFlipX(true)
                    .setDepth(s.DEPTH.player + 0.01);
                w.add([arm]);
                her.anims.play('her-sit-cone');
                her.anims.chain('her-lick-cone');
            } else if (s.anims.exists('her-read')) {
                her.anims.play('her-read');
                her.anims.pause();
            }
            this.people.anim(h, 'eat');
            h.state = 'acting';
            for (let i = 0; i < 4; i++) {
                await w.wait(950);
                const heart = s.add.text(L.tableX + (i % 2 ? 5 : -5), L.y - 52, '♥', { fontFamily: 'Verdana, sans-serif', fontSize: '9px', color: '#e83b3b', resolution: 4 })
                    .setOrigin(0.5).setDepth(s.DEPTH.fx);
                w.add([heart]);
                sfx.heart();
                s.tweens.add({ targets: heart, y: heart.y - 22, alpha: 0, duration: 1100, onComplete: () => heart.destroy() });
            }
            await w.wait(500);
            if (w.carry) w.carryBox.give();
            // (Both cones eaten.)
            if (sat) her.anims.play('her-sat');
            // Done: here only his book follows (their photo hangs on La Cucina's wall from the start, `pic_cucina`, deck 5).
            this.P.setFlag('table');
            sfx.done();
            await w.wait(700);
            this.people.idle(h);
            // (His book the first time only.)
            if (!this.P.save.books?.['1']) await w.handOver(h, '@book-1', () => w.giveBook(1));
            if (sat) {
                her.anims.play('her-sit-up');
                await new Promise(r => her.once('animationcomplete', r));
                arm.destroy();
            }
            s.pose('stand');
            her.body.enable = true;
            her.body.reset(her.x, L.y);
        });
    },

    // --- Secrets ------------------------------------------------------------------------------

    // The giant chess set (the user, 2026-12-05): she pushes the black pawn forward one square, from its aft side; as it
    // stops, the white king falls flat behind the knight (his clip, `chess-king`, frame by frame from the scene's clock),
    // and then the chime. Once: the pawn and the king stay so (`setupLido`), and E has nothing more here.
    chess() {
        const s = this.scene, w = this.world, her = s.player, K = this.kingMeta;
        if (w.carry || this.chessBusy || this.P.save.seen.includes('sec_chess')) return false;
        this.chessBusy = true;
        w.cut(async () => {
            const p = this.pawn, from = p.x, to = from + (CHESS.pawnTo - CHESS.pawn) * CHESS.square;
            const stand = p.x + Math.sign(from - to) * 14;
            her.setFlipX(stand < her.x);
            s.pose('run', 0.6);
            await w.tween({ targets: her, x: stand, duration: Math.abs(stand - her.x) * 9 + 40 });
            her.setFlipX(to < her.x);
            if (s.anims.exists('her-push')) her.anims.play('her-push');
            sfx.scrape();
            await w.tween({ targets: [p, her], x: `+=${to - from}`, duration: 520, ease: 'Sine.easeInOut' });
            sfx.knock();
            s.pose('stand');
            her.body.reset(her.x, her.y);
            for (let i = 1; i < K.n; i++) {
                await w.wait(CHESS.fallMs);
                this.king.setFrame(i);
                if (i === CHESS.land) sfx.at(this.king.x + K.left, this.king.y + K.foot).tumble();
            }
            await w.wait(CHESS.chimeMs);
            w.secretFound('sec_chess');
            this.chessBusy = false;
        });
        return true;
    },

    // The hot tub: she gets in, up to her shoulders, steam rising; any key and she is out.
    // (The user, 2026-12-05: her own clips, made on the tub's picture; the water bubbling all the while.) She goes to the
    // foot of its steps, climbs them, sits on the rim and lowers herself in (`in`); soaks, her head back against the
    // rim, the steam rising (`soak`, over and over), until any key after a moment, or `soakMs`; and climbs out and down
    // the steps facing forward to where she began (`out`). The chime as she stands there.
    hotTub() {
        const s = this.scene, w = this.world, L = this.L, her = s.player, H = this.tubMeta, T = HOT_TUB;
        if (w.carry || this.who('npc_kid_tub')?.on || !this.tubClip || this.tubSoak) return false;
        this.tubSoak = true;
        w.cut(async () => {
            const stand = L.tubX + H.stand, clip = this.tubClip;
            her.setFlipX(stand < her.x);
            s.pose('run', 0.6);
            await w.tween({ targets: her, x: stand, duration: Math.abs(stand - her.x) * 9 + 40 });
            her.setFlipX(false);
            s.pose('stand');
            her.body.reset(stand, L.y);
            const play = async (name, fps, splash) => {
                const [a, b] = H.clips[name];
                for (let i = a; i <= b; i++) {
                    clip.setFrame(i);
                    if (i - a === splash) sfx.at(L.tubX, L.y).splashSmall();
                    await w.wait(1000 / fps);
                }
            };
            clip.setFrame(H.clips.in[0]).setVisible(true);
            her.setVisible(false);
            await play('in', T.inFps, T.splashIn);
            // (Any key, after a moment: `soaking` is read each frame, in updateLido.)
            const t0 = s.time.now, [a, b] = H.clips.soak;
            this.soaking = { from: t0 + 1800, out: false };
            this.steamFrom = t0;
            let bubbles = 0;
            while (!this.soaking.out && s.time.now - t0 < T.soakMs) {
                for (let i = a; i <= b && !this.soaking.out; i++) {
                    clip.setFrame(i);
                    if (s.time.now >= bubbles) { sfx.at(L.tubX, L.y).bubbles(1.3); bubbles = s.time.now + 1100; }
                    await w.wait(1000 / T.soakFps);
                }
                clip.setFrame(a);
                for (const end = s.time.now + T.soakHold; s.time.now < end && !this.soaking.out;) await w.wait(60);
            }
            this.soaking = null;
            this.steamFrom = null;
            await play('out', T.outFps, T.splashOut);
            // (Out she walks down the steps facing forward: she stands at their foot facing that way, the user, 2026-12-05.)
            her.setFlipX(H.outFacing === 'left');
            her.setVisible(true);
            clip.setVisible(false);
            her.body.reset(stand, L.y);
            s.pose('stand');
            this.tubSoak = false;
            w.secretFound('sec_hottub');
        });
        return true;
    },

    // The steam off the tub while she soaks, as the funnel's smoke is drawn (many small soft circles, each with its own
    // age and way up; `HOT_TUB.steam`): over the water, thinning as it rises; it dies away by itself once she is out.
    drawSteam(time) {
        const g = this.steamG.clear(), S = HOT_TUB.steam, L = this.L;
        if (this.steamFrom == null && !(this.steamTo > time)) return;
        if (this.steamFrom != null) this.steamTo = time + S.lifeMs;
        const rnd = n => ((Math.sin(n * 12.9898 + 78.233) * 43758.5453) % 1 + 1) % 1;
        const water = L.y - 34, fade = this.steamFrom != null ? 1 : Math.max(0, (this.steamTo - time) / S.lifeMs);
        for (let i = 0; i < S.puffs; i++) {
            const f = (i / S.puffs + rnd(i) * 0.5 + time / S.lifeMs) % 1;
            const side = rnd(i + 0.25) * 2 - 1;
            const x = L.tubX + side * 18 + Math.sin(time / 400 + i * 1.7) * (0.5 + f * S.drift);
            const y = water - S.rise * f;
            const r = S.r0 + f * S.grow;
            const al = S.alpha * fade * (1 - f) * Math.min(1, f / 0.1);
            if (al > 0.02) g.fillStyle(i % 3 ? 0xffffff : 0xdfe6ea, al).fillCircle(x, y, r);
        }
    },
};
