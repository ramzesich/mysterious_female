// Tuning constants. World units are internal pixels: the world camera is zoomed 2x, so the
// visible world is 480x270 inside a 960x540 canvas (GAME_DESIGN.md §2.1, §5.4).

export const VIEW = { width: 960, height: 540, zoom: 2 };
// What cabin 8206's desk shows seen close, each from its find (`keep:her:<name>`, `keep:him:<name>`; §4 2.4): drawn
// in this order, the back row first (tools/build_desk.py).
export const DESK_THINGS = ['flag', 'plant', 'bookmark', 'pad', 'tshirt', 'sleepmask', 'handheld', 'pick'];
// What Bumbot's bed shows seen close on the day after, each from its find (`keep:cat:<name>`; §4 2.4, the user's).
export const BED_THINGS = ['massage', 'car', 'owl', 'feather', 'snack', 'ball', 'wool', 'sardines'];

// She is 59px tall (her PixelLab sprite), so decks are 144px and a deck's ceiling sits at ~2.2x her
// height (§5.4). Everything human-sized on board is sized to her, not to the ship.
export const PLAYER = {
    height: 59,           // the figure, feet to top of hair
    cell: 84,             // her sprite sheet's frame size; the feet sit on its bottom row
    sink: 1,              // her picture drawn this many px lower than her body's foot, everywhere: her feet
                          // a px into the floor line (the user, 2026-11-20); where she stands is unchanged
    bodyWidth: 14,
    bodyHeight: 56,
    runSpeed: 140,        // px/s
    groundAccel: 2000,    // px/s², how quickly she gets up to speed
    groundDecel: 2400,
    airAccel: 1300,
    gravity: 900,
    jumpVelocity: 350,    // apex ≈ 68px; with a 128px ceiling that leaves her a little headroom
    jumpCutVelocity: 150, // releasing jump early clips the climb to this, for a short hop
    maxFall: 420,
    coyoteMs: 90,         // jump still allowed this long after walking off an edge
    jumpBufferMs: 110,    // a jump pressed this long before landing still happens
    climbSpeed: 80,
    trunkSettle: 18,      // letting go of ↑/↓ this close to a trunk door settles her level with it
    stairsSpeed: 105,     // along the slope
    stairsBoardReach: 10, // how close to a flight's end she must be to step onto it
};

// Her idles (§3): after standing still for firstMs one plays once, then the other every gapMs.
export const IDLE = {
    firstMs: 4000,
    gapMs: [6000, 10000],
    anims: ['idle-tap', 'idle-look'],
};

// The people's idle clips (`idle`, `idle2`: breathing on the spot), on a clock of their own: every
// one plays at this many frames a second, whatever its sheet says (4 or 8), so that standing people
// breathe instead of shaking (the user, 2026-11-15). Every other clip of theirs keeps its own speed.
export const PEOPLE_IDLE = {
    fps: 1,
};

// Where Bumbot is, in the story's order: his six near-catches, the glass lift's glimpse after the first (`bb_lift`) and
// the horn between the fifth and the sixth. **He is in
// one place at a time** (the user's play, 2026-11-29: "Why Bumbot is seen there on the funnel's horn, when he is
// supposed to be munching in the kitchen? Is he placed everywhere at once? This is not supposed to be so"): a place's
// Bumbot is drawn only once every place before it is done (the ship scene's `oneBumbot`).
export const BUMBOT_ORDER = ['bb1', 'bb_lift', 'bb2', 'bb3', 'bb4', 'bb5', 'horn', 'bb6'];

// Bumbot (§4): about 28px tall standing, stylised larger than a real cat beside her.
export const BUMBOT = {
    cell: 64,           // his sprite sheet's frame size; the feet sit on its bottom row
    noticeReach: 60,    // she goes to pick him up once she is this close on his deck
    reachGap: 34,       // where she stops: her hands, bent down, just short of him
    startleMs: 280,     // into her reach, when he hears her and leaps
    // (His clips made again, 2026-11-24: the leap is a real one now, straight up out of her hands, eight frames of it
    // at `startleFps` a second, and he runs as his front paws come down; `getUp`: what he plays first, out of what he
    // was doing, and at how many frames a second: quick. `under`: the rows under his floor that the frames of `fish`
    // and `rope` keep, so those are stood this much lower. `runFps`: his run's eight frames to a stride.)
    leapMs: 440, startleFps: 18,
    getUp: { asleep: ['wake', 5, 30], sat: ['stand-up', 2, 30] },
    under: 8, runFps: 24,
    holdMs: 450,        // she stays bent, reaching at nothing
    frontMs: 600,       // then turns to us and shrugs (her `shrug`, the user, 2026-11-24), this long after it, before play goes on
    runSpeed: 300,      // his escape, px/s: faster than she can ever run
};

// Near-catch 3 on the Stardust's stage (src/world/stage.js; remade 2026-11-24, docs/near-catch-3-remake-log.md). Times
// in ms of the scene's clock, places in px; where things stand: `STAGE` in tools/population.py, and the pieces' own
// layout, assets/ship/stage/stage.json.
export const STAGE = {
    managerFwd: 20,         // once the stage is cleared after near-catch 3, the stage manager this far forward of his place, clear of her bow's spot (the user, 2026-12-05)
    sight: 154,             // she is taken this far from him: in front of the forward curtain, the wing ahead of her
    ahead: 93, aheadMs: 700,        // the picture goes this far ahead of her, in this long: the whole stage in it
    airUp: 200,             // in the air across that line, up to this high over his floor: in a jump, or off the balcony's front over the stage (she comes straight down in front of the curtain)
    // The scene's beats, one after another (the user, 2026-11-24: at 2.65 s it "plays too fast in the game and it's
    // hard to grasp what just happened ... a bit slower and with some delays, but in proper places"). Each hold is
    // where someone would hold: she freezes as the stage manager shouts, Bumbot looks up before he leaps, the rival
    // dangles from the lamp before it gives, a breath after he is gone.
    tipFps: 18, tipPx: 1.6, tipMs: 350,     // her tiptoe (near-catch 2's clip and pace), until she freezes mid-step
    noticeAt: 150,          // the stage manager turns, starts back, thrusts his clipboard at the cat
    catUp: 400, upFrom: 2, upFps: 30,       // Bumbot up from his washing, at the shout: when, from which frame of `stand-up`, how fast; he stands and looks
    danceStop: 450,         // the dancers stop
    // The rival out of the wing: when; px/s, his clip's own pace in its first frames (11 px a frame at 16 a second);
    // his run's frames a second, by its planted foot (7 px back a frame); the proscenium's edge in the stage's picture.
    rivalAt: 750, rivalSpeed: 180, runFps: 25, wingEdge: 36,
    backAfter: 60, backFps: 14,     // she starts back this long after he is out; held
    leapAfter: 60, leapMs: 240, ropeFrom: 2, ropeFps: 14,       // Bumbot leaps for the loop this long after the rival is out; his clip on the rope
    // The rival's clip, step by step: [frame, ms]. Its run at its own pace (it must flow from his run before it);
    // the net up, the leap; then he dangles on the lamp, legs kicking (its frames 6 and 7, twice over): the hold;
    // then the lamp gives, slowly, and the loop goes up; the hatch, and down.
    clip: [[0, 62], [1, 62], [2, 62], [3, 62], [4, 90], [5, 130], [6, 150], [7, 150], [6, 150], [7, 150],
           [8, 100], [9, 100], [10, 100], [11, 100], [12, 110], [13, 110], [14, 80], [15, 80], [16, 80]],
    swishFrame: 4, hookFrame: 5,    // its frames that sound: the net through the air, the lamp taking his weight (and again as he dangles)
    loop: 40,               // the loop's top over the floor
    ropeGain: 1.7,          // the loop's rise for the lamp's drop: the lamp stops at her head's height, he must be behind the valance
    kickMs: 350,            // let go, the lamp is dragged out aft this long, and swings from there
    puffFps: 12,            // the flour out of the hatch
    lookAfter: 130, lookFps: 14,    // once he is gone down the hatch, this long, and she straightens and looks up after Bumbot
    sneezeAfter: 250, sneezeEvery: 5000,    // the stage manager's first sneeze, this long after; then one this often, until his pills
    shrugAfter: 620, afterMs: 100,  // this long looking up, then turned to us, her shrug; then this long
    settleMs: 300,          // she is not freed before the rival has been gone this long
    spot: { half: 24, cone: 0.16, pool: 0.18, bowLantern: 3 },     // Bumbot's spotlight: its half width on the boards, how strong; once the stage is cleared, from the bar's 4th lantern onto her bow's spot
};

// Near-catch 2 at the Library's aft end (src/world/quiet.js; remade 2026-11-24, docs/near-catch-2-remake-log.md). Places
// in px from Bumbot's spot on the return trolley (`BEATS` in tools/population.py), times in ms.
export const QUIET = {
    sight: 64,              // she is taken this far from him: he and the rope are in the picture, the door at its edge
    ahead: 40, aheadMs: 700,        // the picture goes this far ahead of her as she creeps, in this long: the door well inside
    airUp: 80,              // in a jump across that line: up to this high over his floor
    gap: 39,                // where her creep stops: her hands, reaching, 2 px short of him
    tipFps: 18, tipPx: 1.6, // her tiptoe: frames a second, and the px her planted toes slide back a frame (her pace: 29 px/s)
    reachFps: 14,           // her reach: both arms out by its fifth frame
    backFps: 16, backFrames: 5,     // straightening: the reach's first five frames back
    backAfter: 150,         // after he has landed
    shushAt: 60,            // the librarian's finger to her lips, if she has not just given it
    wakeAt: 40, wakeFrom: 5, wakeFps: 30,   // he wakes this long into her reach: his `wake` from its sixth frame, quick
    leapMs: 340, land: 50, arc: 16,         // off the trolley: to the floor this far aft, this much rise in the leap
    nose: 18,               // his nose ahead of his middle, running
    plough: 200,            // px/s through the stand, until the door is open before him
    fallMs: 50,             // the stand's fall, a frame
    card: [8, 0], cardMs: 300,      // its card: this far aft as it goes down and turns face up
    lookMs: 1200,           // the librarian looks at the door
    watchMs: 500,           // with her hands full: she looks after him this long
    afterMs: 100,           // after her shrug
};

// Near-catch 1 at the Seven Seas' pass (src/world/pass.js; remade 2026-11-24, docs/near-catch-1-remake-log.md). Places
// in px from Bumbot's spot on the counter (`BEATS` in tools/population.py), times in ms.
export const PASS = {
    counter: -77,           // the counter's forward end (its picture's left edge)
    plate: 22,              // the plate's middle: under his mouth as he eats
    sight: 110,             // she stops and cries this far from him: he is well in the picture by then, eating (the user: at 200
                            // "we can barely see Bumbot and what he is actually doing")
    airUp: 80,              // crossing that line in a jump, up to this high over his floor: she comes straight down there first
    pause: 400,             // then her dash, this long after the cry (the user: "a little pause in between")
    stop: -6,               // where her dash ends: where he was
    minMs: 420,             // from nearer than a dash this long, the dash that much later still
    lookAt: 60, lookMs: 200, lookFrames: 6,     // his look back over his shoulder: when, how long, how many of its frames
    turnMs: 220,            // his turn round
    boltBefore: 100,        // he is off this long before she is there
    hit: -27,               // where he is as his nose meets the bowl
    leap: -54, land: -154, leapMs: 340, arc: 18,    // off the counter's end: from, to (on the floor), how long, how high over a straight line
    slide: 12, slideMs: 66,                     // the bowl pushed along the top before its own clip takes over
    fallFps: 12, landFrame: 2,                  // the bowl's fall: its pace, the frame it hits the floor in
    mouth: [-11, -34],      // where its tangerines come out, from the counter's end on the floor's line
    air: 280, roll: [34, 8], rollMs: 520, bounce: 5, bounceMs: 180,     // a tangerine: in the air, how far short of its rest it lands (and more for each next one), its roll, its one bounce
    turnHer: 220,           // she turns after him this long after the bowl goes
    watchMs: 800,           // and to us this long after she is there
    afterMs: 250,           // after her shrug, before she is free
};

// A way she cannot go (the user, 2026-11-24): where a sign already says why (a rope's card, a ladder's chain) she says
// nothing, turns to us and shrugs (her `shrug` clip, `fps` frames a second: at 9 "very slowly", the user), and the sign lights up a moment (`flashMs`,
// its own colours added over it at most `glow`); a lock with nothing to read keeps its padlock over her and she shrugs.
// Not again before `againMs`, held against it or not.
// A ladder let down from above (part 11's P1, the promenade's aft end): its lower part folded up behind the upper by
// `fold` px (a whole number of its 8 px rungs, so they lie on each other), slid down in `slideMs` as she starts down it.
// (`reader`: a ladder's card reader's middle from its middle, on the column it is fixed to: the user's D6, 2026-12-02.)
export const LADDER = { fold: 72, slideMs: 280, reader: 12 };
export const SHRUG = { fps: 14, againMs: 2500, flashMs: 600, glow: 0.55, signReach: 90 };

// The two bars she fills by holding E, the soft serve machine's and the coffee station's (src/world/meter.js; the user,
// 2026-12-07: "Make both of them grey/green/red: 28/6/6. The red triggers the ice cream drop and the coffee spill/burn":
// let go in the red, or the bar full to the top): px of each section from the bottom up; the green starts at `good` of the bar, the red at `bad`.
export const METER = { grey: 28, green: 6, red: 6, good: 28 / 40, bad: 34 / 40 };

// The bars of what melts, cools or sways in her hands (src/loadbar.js): the middle of each one's height on the screen; what
// fills a hot or a cold thing's, from cold to hot; the cake's, from about to fall to steady.
export const BARS = { y: 452, heat: [0x4d9be6, 0x8fd3ff, 0xdff3ee, 0xfbe8a0, 0xf9c22b, 0xf79617, 0xe83b3b], cake: [0xe83b3b, 0xf79617, 0xf9c22b, 0x91db69, 0x1ebc73] };

// The Great Outdoors' coffee station (src/world/coffee.js; the user, 2026-12-06): a full meter in `ms` of E held; under
// `full` a cup not full (the grey), to `over` a full one (the green), past it (let go in the red, or the bar
// full) the overflow. `taps`: px of the station's two urns' taps from its middle (its picture's columns 18.5 and 32.5 of 49);
// `meterAside`: the meter's middle from the tap, on the far side from her; the pouring's sound every `pourEveryMs`.
// `puffMs`, `puffLife`: her burnt gag's smoke off her hand, a puff every so often, each this long.
export const COFFEE = { ms: 2400, full: METER.good, over: METER.bad, taps: [-6, 8], meterAside: 22, pourEveryMs: 520, puffMs: 120, puffLife: 900 };

// A cup or a cone let go of too early (the user, 2026-12-19: "let her just look quizzically into the empty (or half-full) cone/cup, and
// ditch it"; `looksPuzzled` in src/world/lido.js): her clip's frames [frame, ms], and where the thing is in each of the clip's own
// frames, [px ahead of her middle, px up] (assets/source/her/puzzled/clips.py prints them).
export const PUZZLED = {
    cup: { clip: 'puzzled-cup', play: [[0, 90], [1, 90], [2, 100], [3, 110], [4, 240], [5, 130], [6, 280], [8, 240], [10, 120], [11, 520], [13, 100]],
        at: [[14, 32], [14, 34], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [13, 35], [14, 33]] },
    cone: { clip: 'puzzled-cone', play: [[0, 90], [1, 110], [2, 120], [4, 260], [5, 200], [7, 280], [8, 130], [10, 140], [11, 560], [13, 100]],
        at: [[14, 32], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 33], [14, 31]] },
};

// Guest Services (src/world/guestservices.js; the user, 2026-12-14). The letter: she stands `at` px aft of the counter's middle; the
// receptionist's clip by its frames [frame, ms]; Bumbusik's reach by her bell's clip: her hand out (`out`) and back with the
// envelope (`back`), in her fist (`fist`: by the clip's frame, px ahead of her middle, px up to the envelope's foot). `letters`: what is in
// it, the next one each time, round and round (the user, 2026-12-18; her husband's first): `page` its picture (`guest-letter-<page>`, `{lang}`
// the game's language), `scale` the size it is seen at.
export const GUEST_SERVICES = {
    letter: {
        letters: [{ page: 'husband-{lang}', scale: 3 }, { page: '{lang}', scale: 3 }, { page: 'vase', scale: 2 }, { page: 'sunset', scale: 2 }],
        at: 30, give: [[0, 260], [1, 110], [2, 110], [3, 110], [5, 330], [8, 110], [9, 110], [10, 110], [11, 260]],
        out: [[0, 90], [5, 90], [3, 160]], back: [[3, 110], [5, 90], [6, 320]], fist: { 3: [25, 40], 5: [22, 41], 6: [18, 37] },
    },
    // The microphone, one clock: she stands `at` px aft of the counter's middle; her taps by her clip's frames [frame, ms], its
    // frames `toks` on the microphone's head; then the squeal, `squeal` s; everyone's hands go up `ms` a frame, each `lag` s after
    // the one before, and come down; `turn` s after it they look at her; the camera out to the whole floor `out` s, back from
    // `back` s after the squeal, in `home` s; then she shrugs, free.
    mic: {
        at: 69, tap: [[1, 90], [2, 90], [3, 90], [4, 90], [5, 140], [6, 100], [7, 100], [8, 160], [9, 90], [10, 90], [11, 90], [12, 160]],
        toks: [5, 8], squeal: 1.6, ms: 70, lag: 0.03, turn: 0.35, out: 0.5, back: 1.15, home: 0.7,
    },
};
// The lighting booth's bar of lamps across the catwalk (src/world/lampbar.js; the user, 2026-12-14). She stands `at` px into the room,
// presses the green key by her clip [its frame, ms] (`hit`: her hand down); the bar goes up in `rise` s, from `after` ms on, and lets her by
// with `clear` px under it; `lamps` ms after it is up the first lamp comes on, each `each` ms after the one before, blinking (ms from
// its start: on, off, on). Walked into it rattles, `sway` ms, not again for `again` ms.
export const LAMPBAR = {
    at: 151, press: [[1, 80], [2, 80], [3, 80], [4, 260], [3, 80], [2, 80], [1, 80]], hit: 4,
    after: 150, rise: 3, clear: 59, lamps: 300, each: 320, blink: [0, 50, 130], sway: 700, again: 500,
};
// The Medical Center's moments (src/world/medical.js; plan-the-rest §7j). The bell: she stands `stand` px beside it; her clip's
// frames [its frame, ms], her palm on it at `hit`; she waits `wait` ms, looks round.
export const MEDICAL = {
    bell: { stand: 16, frames: [[0, 90], [1, 90], [2, 140], [3, 180], [5, 100], [6, 100], [7, 100]], hit: 3, wait: 900 },
    // The eye chart: her back to us `look` ms, her hand at the back of her head by her clip's frames [its frame, ms], `after`.
    chart: { look: 450, frames: [[0, 100], [1, 100], [2, 150], [3, 150], [2, 150], [3, 150], [2, 900], [3, 150], [2, 150], [1, 100], [0, 100]], after: 350 },
    // The scale, px from its middle: she walks on from `from` to `at` at `px` a second (her walk's frames `fps`), `up` px higher
    // between the two of `edge`; stands `wait` ms, leans in by her clip's frames. Its needle, from `hub` (px aft of its middle,
    // px up), `long` px: degrees clockwise from straight up, at rest at the bottom left, round over the top to its stop at the
    // bottom right (the user, 2026-12-07); to `her` with her on it and `each` more for every tangerine she carries; `spring`
    // and `drag` how it swings.
    scale: { from: 27, at: 13, edge: [25, 19], up: 4, px: 42, fps: 11, wait: 1700, lean: [[0, 100], [1, 100], [2, 100], [3, 1200], [5, 100], [6, 100], [7, 100]],
             hub: [-9, 55], long: 6, rest: -135, stop: 135, her: -45, each: 6, spring: 67, drag: 3.6 },
};

// Every hint of a new mechanic (`world.hint`; the user, 2026-12-06, "Hint popup refactor": "I want it to be blocking.
// The screen is dimmed, the hint appears in the center of the screen on some plaque ... in order to continue, Esc, or B
// (controller) has to be pressed"). The hints' brass plate in the middle of the screen over the close-up's dim, she held
// as in a close-up; the hint's line at `scale` screen px to the plate's px (the user's B of two mock-ups), a smaller line
// under it at `subScale` saying how to go on ("a smaller line on the bottom of the plaque, centered"), `space` plate px
// below it (their 12 of 12 and 17). The plate is `grow` times what fits them with a gap of `sizeGap` ("Enlarge the
// plaque at least 1.5x each side"), as wide as the screen at most, `margin` px from its edges (the longest hints, their
// L1). A hint due waits until she is hers, on her feet, with no scene, close-up or flight to the HUD under way, then
// `beat` ms more ("make sure, it doesn't show too early"); Esc or B closes it, not before `closeAfter` ms.
// A hint of several lines (the move hint with E's under it: "add this as a line to the first hint"), `lineGap` apart.
export const HINT = { scale: 3, subScale: 2, grow: 1.5, sizeGap: 7, space: 12, lineGap: 4, margin: 12, dim: 0.62, beat: 600,
    closeAfter: 300, fadeIn: 200, fadeOut: 160, ink: '#fbb954', subInk: '#e4a672' };

// Deck 11's giant chess set (the user, 2026-12-05): its board one row of eight squares seen from the side, each `square`
// px wide, the mat `mat` px tall; six generated pieces on squares 1, 2, 3, 5, 7, 8 (from the board's forward end, the
// user's), three white, three black (`pieces`: picture, square; tools/build_chess.py). The black pawn on `pawn` is the one
// she pushes, once, forward onto `pawnTo`; then the white king on `king` falls flat behind the knight (`fallMs` a frame,
// its landing on frame `land`), and a moment (`chimeMs`) later the chime. So it stays.
// Deck 11's hot tub (the user, 2026-12-05): her clips' paces (frames a second), her soak's loop then held on its first
// frame `soakHold` ms, at most `soakMs` before she gets out by herself; the frames of `in` and `out` her splash is on; the
// water's bubbling, a frame each `waterMs`; the steam while she soaks (`steam`: puffs, their life, how far they rise and
// drift, their size, their strength).
export const HOT_TUB = {
    inFps: 10, soakFps: 5, soakHold: 800, soakMs: 12000, outFps: 10, splashIn: 10, splashOut: 2, waterMs: 120,
    steam: { puffs: 18, lifeMs: 2200, rise: 34, drift: 6, r0: 1.5, grow: 4, alpha: 0.35 },
};

// The casino's jackpot (deck 7, the secrets' refinement 16, the user, 2026-12-06: "the lever has to be on the side of the
// machine, she has to stand close to it, pull it. This way, when the three tangerines fall, they don't fall on top of
// her, they fall nearby"; src/world/jackpot.js, tools/build_jackpot.py). She walks to `stand` px aft of the pair's middle
// (`walk` ms a px) and faces it; her pull (`her` sheet's `lever-pull`) at `pullFps`, the lever's knob `grip[i]` px under
// its rest in her frame i (her fist, measured), let go on her frame `release`, back at rest in `springMs`; the reels spin
// from then, a step each `reelMs`, the first stopping after `spinMs` and the next each `stopMs`, every one on a tangerine;
// the jackpot's lights, a frame each `lightsMs` for `lightsFor`; the tangerines out of the tray one each `pourEvery`
// from `pourAfter` after the last reel: out over the lip to the floor (`out` ms, up `hop` px), a bounce (`bounce` ms,
// `up` px), and a roll to where it lies (`roll` ms). `tray`: where they come out on the pair's picture.
// The Arcade's claw machine (deck 7; the user's play-test, 7, 2026-12-09; src/world/claw.js): E within `reach` px of its middle
// plays it on its close-up (`scale` 4 in the screen's own px, 960 x 540: 2 of the game's px to one of its own, as approved
// in the previews; the world dimmed `dim` behind). The trolley `speed` px/s, `acc` px/s²; the cable `drop`,
// `lift` px/s, at `rest` px under the trolley; the claw a pendulum (`g`, `damp`, never past `swing` rad); a catch within `aim`
// px of the car's middle, a grip that slips within `near` (out after `carSlip` s up); the weak claw lets go of an aimed catch at
// `luck` (after a part of the way to the box, at least `letGoMin` px), at most `maxSlips` running; a plush lifted `plushLift` s and back; the prongs `carInto`/`plushInto` px into a top;
// toys fall at `fall` px/s²; the prize door swings open in `doorOpen` s to `doorShown` of its flap's height, the car's top
// in the dark under it; the screen closes `closeAfter` ms after the car has gone down the chute; then in the world she
// stands `leanFrom` px aft of the machine's prize door facing it, leans to it (her `reach`, its hands that far ahead of her),
// `leanHold` ms, and the car's close-up; Esc and a drop only
// `escapeAfter` ms after it opens (the plate's Esc). In the world it rests washed `wash.k` toward `wash.wall` (the Arcade's
// night blue, as tools/build_claw.py washed its old twin), and pulses as every thing does (src/highlight.js).
export const CLAW = {
    reach: 30, scale: 4, dim: 0.82, speed: 40, acc: 220, drop: 34, lift: 34, rest: 1, g: 900, damp: 1.6, swing: 0.3,
    aim: 3, near: 7, carSlip: 0.4, luck: 0.45, maxSlips: 2, grip: 0.3, plushLift: 0.45, carInto: 10, plushInto: 6, fall: 600,
    letGoMin: 6, closeAfter: 1600, leanFrom: 17, leanHold: 350, doorOpen: 0.3, doorShown: 0.55, doorDark: '#0d0e11', doorShadow: '#060608', escapeAfter: 350, wash: { k: 0.24, wall: 0x1d1f3a }, cable: ['#14141c', '#3c3f4c'],
};

export const JACKPOT = {
    stand: 39, walk: 9, pullFps: 10, grip: [0, 2, 2, 4, 8, 12, 14, 14, 14, 5, 0, 0], release: 9, springMs: 120,
    reelMs: 60, spinMs: 900, stopMs: 400, lightsMs: 150, lightsFor: 2600, pourAfter: 300, pourEvery: 350,
    drop: { out: 450, hop: 4, bounce: 250, up: 5, roll: 400 }, tray: [42, 42],
};
// The casino's chip machine (`haz_chips_3`, 166.8 m; after refinement 16, the user, 2026-12-06, "a similar logic" to the
// jackpot's, settled one question at a time): the casino lady on the pair's stool pulls the right machine's lever
// (src/world/chips.js; her frames `jackpot-slot-lady`, assets/source/people/slotlady-raw/README.md). Her pull is `pull`:
// [clip, frame, the knob's px under its rest, ms] (the approved animatic, her `preview.py`); she lets go on `letGo`
// (its index; `click`, the lever's sound as the knob first goes down), the reels spin from then as the jackpot's
// (`reelMs`, `spinMs`, `stopMs`). Half her pulls win (`win`), at random: three green sevens, the lights (`lightsMs`,
// `lightsFor`), and `chips` chips out of the right machine's tray (`tray` on the pair's picture), one each `pourEvery`
// from `pourAfter` after the last reel, each out in an arc (`out` ms, up `hop` px), a bounce (`bounce`, `up`) and a roll
// (`roll`) to where it lies; they lie `lie` ms from the last one's landing, flicker the last `flicker` ms and go. A loss
// stops on a mix. Her next pull comes `wait` ms after the reels' stop, after a loss, or after the chips go, after a win
// (the user: "count the delay from the moment the chips disappear"). Running on the chips, a slip (1), as before; a
// tangerine at her is nothing to her (the user: "Nothing, keeps playing").
export const SLOT = {
    pull: [['reach', 0, 0, 70], ['reach', 1, 0, 70], ['reach', 2, 0, 70], ['reach', 3, 0, 70], ['reach', 5, 0, 70],
        ['reach', 8, 0, 70], ['reach', 8, 0, 120], ['down', 1, 5, 80], ['down', 2, 10, 80], ['down', 3, 12, 80],
        ['down', 4, 12, 80], ['back', 0, 12, 90], ['back', 1, 6, 90], ['back', 2, 0, 90], ['back', 3, 0, 90],
        ['back', 4, 0, 90], ['back', 5, 0, 90], ['back', 6, 0, 90], ['back', 7, 0, 90], ['back', 8, 0, 90]],
    letGo: 12, click: 7, win: 0.5, wait: 1500,
    reelMs: 60, spinMs: 900, stopMs: 400, lightsMs: 150, lightsFor: 1500,
    pourAfter: 200, pourEvery: 12, chips: 60, drop: { out: 350, hop: 5, bounce: 180, up: 2, roll: 220 },
    lie: 4000, flicker: 700, tray: [42, 44],
    colours: [0xe83b3b, 0x4d9be6, 0x1ebc73, 0xf3ecdd, 0xf9c22b],
};

// The galley's crate broken (src/world/crate.js; the user, 2026-12-06): its picture's pieces (x0, y0, x1, y1: the two
// posts, six bits of plank), splinters of its wood, px/s² down, ms a quarter turn, ms lying and fading; its tangerines
// (px out toward where she came from, ms after the hit they leave it), their hop (px up, ms in the air) and the wait
// on the floor before she can take one.
export const CRATE = {
    cuts: [[0, 0, 4, 18], [16, 0, 20, 18], [4, 0, 10, 6], [4, 6, 10, 12], [4, 12, 10, 18], [10, 0, 16, 6], [10, 6, 16, 12], [10, 12, 16, 18]],
    specks: 9, wood: [0xddbe8a, 0xc59e71, 0x694c38, 0xa97e55],
    gravity: 900, spinMs: 90, lie: 650, speckLie: 150, fade: 250,
    tans: [[15, 60], [28, 300]], hop: 14, fly: 380, wait: 500,
    // Deck 5's two of wine on their dolly, empty (the user, 2026-12-17: "non-tangerine crates ... Let's make them breakable too. But they're empty"): the upper's and
    // the lower's pieces, from the top left of each one's rows of `thing:wine-crates`, and its wood.
    wine: { top: [[3, 0, 5, 12], [18, 0, 20, 12], [5, 0, 11, 4], [5, 4, 11, 8], [5, 8, 11, 12], [11, 0, 18, 4], [11, 4, 18, 8], [11, 8, 18, 12]],
            low: [[2, 0, 5, 11], [18, 0, 21, 11], [5, 0, 11, 4], [5, 4, 11, 8], [5, 8, 11, 11], [11, 0, 18, 4], [11, 4, 18, 8], [11, 8, 18, 11]],
            wood: [0xcbbc97, 0xc2aa90, 0x7a6a3e, 0x9b8a5e] },
    // Come down on (the user, 2026-12-17: "There's no feedback, she just goes through the crates"; "One crate at a time"; of a burst that threw her back up: "It looks
    // like the crates explode under her feet"): it gives way. Ms she stands on its lid, knees bent, the crate shaking; then the lid cracks and she sinks through it,
    // px/s, its boards pushed down under her (they lie up to `spread` px either side of its middle, on the floor and on a crate under it), its sides tipping over outward (ms, and px out where they lie), a little
    // dust; ms with her knees bent on what is under it.
    stomp: { holdMs: 100, sink: 105, spread: [11, 4], tipMs: 260, tipTo: 20, dust: 6, landMs: 130, rollAt: 170, roll: 4 },
};

// The Photo Gallery's cat photo (src/world/catphoto.js; the secrets' refinement 21, the user, 2026-12-06): ms she
// looks at it, her back to us, before he yawns; ms on the empty photo before the chime and her shrug. (His round's own
// frames and times are its build's: tools/build_cat_photo.py, `cat-photo.json`.)
export const CAT_PHOTO = { lookMs: 600, afterMs: 600 };

export const CHESS = {
    square: 20, mat: 3, pawn: 5, pawnTo: 4, king: 3, fallMs: 70, land: 5, chimeMs: 450,
    pieces: [['rook-w', 1], ['knight-w', 2], ['queen-b', 7], ['rook-b', 8]],
};
// The pools without the Gdańsk winter swimmers' badge (the user, 2026-12-03: "giving her the option to swim when having
// this badge. Without it, she probes the water with her leg and goes: Brrrr"; the badge is the flag `morsow`, from her
// first look through deck 6's binoculars). Walked up to a rim she stops `at` px short of the water, her toe to it and
// back (`her-probe`, `fps`; its frames keep `under` rows under the floor for the toe, so it is drawn that much lower; the
// toe in the water from its frame `touch`), then she shivers, hugging herself, `shiverMs` with "Brrrr!" (`her-shiver`
// drawn `low` px lower: on her toes in it, the user's word; trembling a px either way every `trembleMs`); probed again
// once she has left the rim by `rearm` px, or turned to the water with her back to it. Jumped in, she splashes, goes
// on down `dip` px into it in `dipMs` (the pools are 28 deep: her feet 2 px off the floor; "deeper still in that
// same pose", the user), and jumps straight out onto the nearer rim (the one she jumped from: her jump carries her
// 110 px, the narrowest pool is 182; "It has to be the splash and the jump out. Without the swim pose delay", the user),
// and shivers there with "Brrrr!" ("when she landed back, not in the flight").
// (`toe`: her toe's px ahead of her middle where it meets the water, a ring going out there over `rippleMs`; `lip`: the
// floor round a pool over its water's surface; her jump out: `hopMs` and `hopPerPx` of the way, its arc `hopRise` over
// the line from the surface to the rim.)
export const PROBE = { at: 8, fps: 10, under: 8, touch: 4, toe: 27, rippleMs: 600, low: 1, shiverMs: 1500,
    trembleMs: 25, rearm: 24, dip: 26, dipMs: 170, lip: 4, hopMs: 380, hopPerPx: 2.5, hopRise: 26 };

// Cabin 8206's bed (§5.3, the user, 2026-11-06): standing still on it this long, she bounces on it
// for joy, in place, hopping from one foot to the other, her arms waving up and down: one cycle
// (a hop on each foot) this long, each hop this high (px), in the air for this share of it.
export const BED_JOY = {
    idleMs: 1000,
    cycleMs: 640,
    hop: 7,
    air: 0.7,
};

// The spa's massage (the user, 2026-11-22; src/world/spa.js): E within `reach` px of the second table's middle, on its
// floor. The masseur walks `walk` px a second (his walk's planted foot), stands `end` px past the table's ends to
// stretch, kneads `knead` times a round. Her climb on and off the table at `climbMs` a frame; the guest
// gets up at her clip's speed and, standing, is `guestUp` px right of the table's middle (her clip's last frame). Gone
// away this far from the table (or off its deck), the guest is lying on it again (`resetAway`). His toss of Bumbot's
// massage gun (6) the first time: the gun in his hands in his clip's frames `held` ([px ahead of his middle, px up]),
// let go at frame `release` from `from`.
export const MASSAGE = {
    m: 45.45, reach: 40, walk: 28, end: 10, knead: 3, climbMs: 120, guestUp: 19, resetAway: 380,
    // (The guest's walk out, faster: "walking away too slowly", the user; her clip at 12 frames a second, tools/cast.py.)
    guestWalk: 42,
    // (Where she sits in the sauna meanwhile, facing us: the first bench's seat (49.6 m), px aft of the table's middle.)
    bench: 196,
    // (One round: behind the table facing us, a stretch at the feet, in front his back to us, a stretch at the head; the
    // guest's round and round, hers once, the user's. His picture `lower` px lower but facing us behind the table.)
    rounds: ['front', 'foot', 'back', 'head'],
    lower: 1,
    keep: 'keep:cat:massage',
    toss: { clip: 'toss', held: { 1: [6, 30], 2: [15, 34], 3: [19, 40] }, release: 4, from: [18, 41] },
};

// Cabin 8206's shower (§5.3, the user, 2026-11-08): E at its door and she showers, singing (small
// notes rise, no sound), and comes out with a towel round her head, worn until she leaves the cabin.
// Times in ms: her stepping in or out, the shower; how often a note and a puff of steam rise.
export const SHOWER = {
    walkSpeed: 70,       // px/s, to the opening
    hangMs: 700,         // on her way out: the towel from her head to the door's handle, held this long
    stepMs: 320,
    showerMs: 4500,
    noteEveryMs: 520,
    steamEveryMs: 140,
    reach: 14,           // how far past the door's sides she can be to use it
};

// The atrium's double staircase (src/world/horseshoe.js; the user's stairs overhaul, 2026-12-11). Its plan, the same
// numbers as its pictures' (tools/build_atrium.py): an arm is an arc round a point `c` px from the atrium's middle, its
// walking line `rMid` px out, `sweep` degrees in `steps` steps of `rise` px, from a landing `base` steps over deck 5.
export const HORSESHOE = {
    c: 30, rMid: 73, sweep: 120, steps: 16, rise: 8, base: 2,
    entry: 30,          // px either side of the middle that ↑ takes her onto the base steps from (between the newels)
    baseHalf: 22,       // how far off the middle she can stand on the base steps
    turn: 8,            // the step where an arm turns away from us: her back to us from there up
    stepsPerS: 5,       // her pace on the treads, steps a second
    walk: 60,           // and across the landing, px/s
};

// The camera's height over her (the user, 2026-12-17: "The game level when she is on the ground should be normalized"): its middle
// `level` px over the floor whenever she is on one, however she came there; in the air it lets her go `drift` px up and down in all
// before it follows (`keepLevel` in the ship scene). The level is where a jump always left it, so that jumps move it as before.
export const CAMERA = { level: PLAYER.height / 2 + 12, drift: 24 };

// Elevators (§5.1): the car's speed between decks and how long the doors take to slide.
export const LIFT = {
    speed: 200,         // px/s, about 1.4 decks a second
    doorMs: 260,
};

// From deck to deck on stairs and in the lifts (§5.3; the user, 2026-12-17, "without switching to the outside"): one deck
// is lit at a time, and the light goes from one to the next in `s` seconds, the decks dark but for it. On stairs it goes
// over as her feet are `under` px from the upper deck's floor (her head out of sight through it, either way), the camera
// with it; in a lift out of sight the deck she rides to lights up as the car is `near` px from it.
export const DECK_SHIFT = { s: 0.45, under: 54, near: 80 };

// Side walks (§5.3): the height of the glass railing in front of one.
export const SIDEWALK = {
    railHeight: 22,
};

// Swimming in the pools (§5.3): her breaststroke's speed, how far below the surface her feet must be
// before she is in, where the swim pose sits against the surface, and how close to a pool's side
// she can swim.
// The shadow along the edges of the cut-away deck (§5.3): its colour, darkest alpha, and how deep
// it reaches in (px) under the deck above, over the deck below, and at the ends.
export const CUT_SHADOW = {
    colour: 0x2e222f,
    alpha: 0.6,
    top: 20,
    bottom: 8,
    ends: 18,
};

// The locks (§6.1, src/progression.js): on since step 0 of docs/build-plan.md (2026-11-11). With
// `required: false` nothing is locked; `?cards=all` opens everything, for testing round the ship.
export const KEY_CARDS = {
    required: true,
};

// The parts of a deck behind a wall across it (the bridge, the spa): with `on`, a part stays closed
// and dimmed while she is on the other side of its wall. Off for now, each opens with its deck, until
// we settle how the ship is split and what is locked (the user, 2026-11-08).
export const LOCKED_PARTS = {
    on: false,
};

// Sound (§7.1, src/sfx.js): on since the sound step (2026-11-14); M mutes it in the game, and
// `?sound=off` silences a session. `volume` is the whole of it, `effects` and `ambience` (the sea, the
// engines, the wind) its two halves. An effect from a place in the world (`sfx.at(x, y)`) is at its
// full loudness within `near` px of her and gone at `far`; a pixel up or down counts as
// `deckWeight` along (a deck away is another room).
export const SOUND = {
    on: true,
    volume: 0.9,
    effects: 2,
    ambience: 0.4,
    near: 260,
    far: 980,
    deckWeight: 2.2,
    // A sound from behind one shut door across the deck, or through a room's wall (the user, 2026-12-09: "let's implement
    // the door/wall muffling"): `level` of its loudness, and dull, little of it above `cutoff` Hz. Behind two, not heard.
    // The user's to tune by ear. (What stands between a sound and her: src/world/soundscape.js `between`.)
    muffle: { level: 0.5, cutoff: 450 },
    stride: 30,        // px of floor to one footstep
    // Her run's frames with a foot coming down (her-run, 8 frames): its footsteps sound on them, in
    // step with her feet at any speed (the user, 2026-11-17: a step each 30 px ran a third faster
    // than her feet, one every 40 px).
    runSteps: [3, 7],
    // Her walk with a tray or a cone in her hands (`her-carry-run`): a step as each foot lands, its widest stances
    // (the user, 2026-11-19: by the floor walked they ran much quicker than her feet).
    carrySteps: [0, 4],
};

// Deck 6's promenade doors (§5.3): the quick fade to black and back as she steps through.
export const PROMENADE = {
    fadeMs: 140,
    endStop: 10,      // px past the end pier's inner edge where she stops at the promenade's ends
};

// The first pool's scene (deck 11, near-catch 5; docs/pool-remake-log.md). The drain: how long the water takes (ms), how
// long the wall stays wet and the floor's puddles last after it (ms). The hatch: her place beside it as she opens it (px
// from its middle), how long she takes down its ladder (ms), how far down she goes out of sight (px), how long she is out of
// sight between the tank's floor and the hallway's ceiling while deck 10's side opens (ms). `ceiling`: deck
// 10's hallway's ceiling line, px over its floor; `out`: how far under it she is as she drops out. `floor`: in the dry
// tank her picture is drawn this many px lower than her body, on the floor's strip of pale tiles (the user,
// 2026-11-24: at the wall's foot "she looks floating in the air"; 3 px at first, then "two more pixels down");
// `puddlesFrom`: how far through the drain the puddles begin to show ("only ... at the very last moment"); `under`: how much of the hatch and the drain's grate
// is left under the water ("much less visible when in the water"), the rest washed toward `floorTile`, the tank's
// floor's own pale tile colour (ShipScene's `poolTanks`).
// Near-catch 6 on the bridge (src/world/bridge.js; remade 2026-11-25, docs/near-catch-6-remake-log.md). Places in px
// from the alarm station's middle (`BOW["bridge"]` in tools/population.py), times in ms from the take-over: the
// storyboard's clock (assets/source/bridge/storyboard.py).
export const BRIDGE = {
    sight: 61,              // she is taken this far aft of the station: Bumbot, the officer and the hatch in the picture
    airUp: 80,              // in a jump across that line: up to this high over the floor
    ahead: 59, leadIn: 150, aheadMs: 700, aheadBack: 600,   // the picture goes this far ahead of her, over her last `leadIn` px up to the line (or in this long, from a jump); given back so
    officer0: -86,          // the officer frozen mid-creep: one round of his creep (42 px) from where he swings
    netX: 65,               // where he swings from: his x in his net's clip (px from its pictures' left)
    back: -69,              // Bumbot back on the console, forward: where his climb's clip starts
    onConsole: 38, onStation: 37,       // his paws, px over the floor
    crouchAt: 150, crouchMs: 100,       // she goes down on her heels: a frame
    callAt: 950, callMs: 1400, beckonMs: 125,   // her call's popup; her beckoning, a frame
    washMs: 110, lookAt: 1000, upAt: 1300, standMs: 50,     // he washes; looks at her; gets up
    hopAt: 1900, thereAt: 2300, hopUp: 14,      // onto the station's top, over its button
    creepAt: 1850, creepFps: 8.7,       // the officer after him: 8 frames, his planted foot sliding 5.3 px a frame
    swingAt: 2770, swingFps: 14,        // his swing: the hoop is down two frames on
    springAt: 2790, springUp: 52, landAt: 3380, // Bumbot off the station, over him, onto the console behind him
    startAfter: 30, upMs: 80,           // she starts up onto her feet, a frame
    whoopAfter: 150, loudMs: 7000,      // the alarm's first whoop after the clang; whoop after whoop for this long
    stuck: [4, 5, 6, 5], stuckMs: 170,  // his net stuck on the station: these pictures over and over
    lidAt: 3450, lidMs: 70,             // the hatch's lid drops, a frame
    ladderAt: 3700, downAt: 4300, ratchets: 6,  // its ladder lets down
    climbAt: 4350, climbFps: 14, rungFrom: 4,   // Bumbot's climb; his claws on the rungs from this picture
    tugAt: 4450, tugFrom: 7, tugFps: 10,        // the officer tugs, upright
    fallAt: 5550, fallFrom: 18, fallFps: 12,    // the net free: he goes over backward, it comes down over his head
    lookUpAt: 5000, lookMs: 90,         // she looks up after Bumbot
    freeAt: 6300,
    wobbleMs: 160,          // the officer frozen: a frame of his wobble
    sighEvery: 5000, sighMs: 200,       // sat under his net: a sigh this often, a frame
};

export const POOL = {
    drainMs: 5000, wetMs: 7000, puddleMs: 12000, puddlesFrom: 0.93, floor: 5, under: 0.3, floorTile: 0x8fd3ff,
    hatch: { beside: 30, downMs: 950, down: 76, through: 280 },
    ceiling: 129, out: 20,
    // (Near-catch 5 from the water, the user, 2026-11-25: it starts when Bumbot and the hot tub behind him are in the
    // picture, the tub's aft side `seen` px inside it; hit by the jet he comes down in the water `plunge` px in front
    // of her; her call starts `callAt` ms into her clip of it and he sits up from his fishing; `callMs` to the kid.)
    seen: 12, plunge: 42, callAt: 220, callMs: 900,
};

// (Enriched 2026-11-25, the user: a full stroke of sixteen frames, `fps` of them a second, its splash on frame
// `strokeAt`. At rest she lets the stroke run out to its glide (`settle` times as fast once she is to come up; from the
// frames where her knees are drawn up, `tucked`, she comes up from there, at `tuckedAt` of the rise) and, `restMs` on,
// comes upright in `riseMs`, kneeling on the pool's floor with her head out of the water; a way pressed, she is back
// in her stroke in `diveMs`. The rings she makes in the surface: one every `ringMs`.)
// Her ride on the kids' pool's slide (the secrets' refinement 11, the user, 2026-12-05; `slide()` in src/world/bow.js):
// the climb's frames a second, the steps a rung sounds on (frames of the climb), her beat seated at the top (ms); the
// path her middle has come down the chute by each frame of the ride (px, measured in its frames), the pull that brings
// her down it (px/s/s: 0.6 s, as the user saw it), and her fall off the chute's foot (px/s/s). (Her legs behind the
// slide as she climbs are in the clip's frames: tools/build_slide_ride.py.)
export const SLIDE_RIDE = { climbFps: 10, rungs: [2, 5, 8, 11], sitMs: 250,
    path: [1, 4.6, 10.3, 18.4, 27.8, 34.2, 38.2, 41.2], pull: 228, fall: 900 };

export const SWIM = {
    speed: 70,
    entry: 6,
    float: 21,          // the waterline at her shoulders, head above it
    margin: 18,
    fps: 14, strokeAt: 10, settle: 1.8, tucked: [5, 6, 7, 8, 9], tuckedAt: 3 / 8,
    restMs: 450, riseMs: 520, diveMs: 300, ringMs: 1300,
};

// The verbs of §6.1.2 (src/world/verbs.js). Crawling: her speed and her height on all fours. (The
// wall jump in grip socks is gone, 2026-12-03: the socks climb, src/world/balcony.js.) The parasol: how fast she
// sinks under it. Pushing a cart. With a tray in her hands a jump is a low hop.
// The shaft from the linen room to deck 8 forward (src/world/world.js `buildDuct`; docs/shaft-remake-log.md): the dark
// round it (black: the user, 2026-11-23, "make the cut away black"; coming out of the linen room it starts from a
// room's dim, `roomDim`, and closes to black as the shaft's pictures come), a grille's cone of light down to deck 8's
// floor (its width under the grille, wide enough for a sign high on the wall, and at its foot; its soft edge), shown
// only while she is over that grille (within `over` px of its middle), how faint it is while she is not over it (within `over` px of its middle), the fade of the shaft's own
// pictures as she goes in and drops out, how far the view looks down in it; how near the mouth she turns into it from
// the cart, the slope's lip, where its slide sets her down past its foot and how long it takes; how near the last
// grille's middle it gives way, and how far out of it her feet are as the drop begins.
export const SHAFT = {
    dim: 1, roomDim: 0.88, cone: { top: 56, foot: 170, soft: 14 }, over: 40, fadeMs: 260, look: 42,
    reach: 22, lip: 22, land: 18, slideMs: 520, trap: 6, out: 22,
    // Crawling back to the slope's foot she stops `back` px short of it, her reaching hand at its flange (the user, 2026-12-07:
    // she "pop[ped] through the shaft"); nearer it, where the slide sets her down, she does not turn round.
    back: 35,
    // The drop out of its far end (the user, 2026-11-24): she falls on hands and knees until her feet are `dropCrawlH`
    // px under the ceiling, then upright, her picture's middle kept (her feet `dropShift` px lower; her head then no
    // higher than the shaft's top, 36 px over its floor).
    dropCrawlH: 10, dropShift: 13,
    // Its fan, its gusts and its spiders (src/world/shaftwind.js; the user, 2026-12-07). The round, s: `calm`, `tell`, `blow`; the
    // fan's frames a second, `slow`, and `quick` in the tell. In the gust she is slid back at `slide` px/s, unless her hands (`hand`
    // px ahead of her middle) are within `grip` px of a joint. The spiders: up until `up` s after the gust, at `upRate` and
    // `downRate` a second, hanging `hang` px down, onto her too: it has her from `face` px ahead of her middle to `back` px
    // behind it (`under`: where `?stay` brings her back, the one there stays up until she is so far from it). Her gag: her start's frames (`start`), then `tangle` s of her hands in her hair at `tangleFps`.
    wind: { calm: 4, tell: 0.8, blow: 1.2, slow: 6, quick: 21, slide: 115, hand: 16, grip: 16, up: 1.5, upRate: 3.2, downRate: 1.4,
        hang: 13, under: 46, face: 33, back: 12, start: [0, 0, 0, 1, 1, 1, 2, 3, 4], tangle: 2.1, tangleFps: 14 },
};

// The laundry chute from the linen room down to the laundry (src/world/story.js `chute`; the user, 2026-11-24): the
// crossfades between a room and the hull, the drop from the hatch to the outlet's mouth (about 2 s, "Let's try 2s"), how
// long before she shows the laundry is fully in, and how deep she lands in the cart's towels (her feet over the floor).
// Near-catch 4, the linen room (remade 2026-11-24 on the user's structure: docs/near-catch-4-remake-log.md,
// src/world/linen.js). `gap`: the cart's front from his body's aft end as he goes, px (minus: past it, the cart bumps his
// shelf; it was 2 px short of him: the pillows then lay across the door's frame). His leap to the mouth's lip, `leapMs`,
// `up` px over the shaft's floor for her (the mouth as drawn opens 5 px higher than that floor: he "is shown from below
// the entrance", the user), the cover knocked `coverAt` ms into it, as his fore paws reach it (it fell only once he was
// in the mouth); in on his belly, `crawlMs`. `fps`: the pillows' clip, paced so that the cart, pushed at her 40 px a
// second, is where the clip's own cart stood as the last two leave it (28 px on, frame 10).
// `sounds`: on the clip's frames (frame, effect, which of the lying pairs it comes from).
// Splash Academy's pillow siege (src/world/splash.js; plan-the-rest §7f, the user, 2026-11-27): the knight forward of the
// castle and the king aft of it lob one pillow over it to each other. The holder stands over it lying at their toes `wait`
// s, picks it up and throws (`throw`, `fps`); it leaves their hands at `release` [frame, px ahead of their feet, px up]
// and flies `flight` s in a lob peaking `peak` px over the floor (clear of the flags, 95, and under the ceiling, 128), turning a quarter at a time,
// down onto the other's toes (`lie`: px ahead of their feet, `lieUp` its middle over the floor). A hit: her gag 26 and
// the thrower cheers `cheerS` s. Her cry or her dash near one: the nearer ducks `duckS` s (holding the pillow back).
// The theatre's popcorn (part 11's item 12, the user, 2026-11-27): the man with the tub (`amb_audience_3`) tips it now
// and then (his clip `tip`, tools/build_popcorn.py) and it lies on the aisle's floor ahead of him: the chips' slip. ms;
// `slow`: added to each of the clip's first `tell` frames (his tub tipping, with its rustle); `live`: the clip's frame
// from which the popcorn lies (the slip is on from then); `lie`: how long it lies after the clip, the last 700 ms
// blinking; the first spill and the next ones after so long (between the two numbers) while she is near.
// The Art Gallery's painting (part 11's item 10, `GalleryPainting` in src/world/movers.js, tools/build_painting.py):
// carried at `speed` m/s (their walk at `walkFps`); set down on the wall at each end, `restS` s from setting it down to
// lifting it (the way free); her cry sets it down where they are for `cryS` s. Their other clips at `fps` (a drop's
// painting on the floor at its frame `landAt`). On the floor (`ground` px) she meets the one on her side, her middle
// `reach` px from its; in the air only the painting, within `over` px of its middle, her feet more than `toe` px into its
// top (`top` px up; a hop near the top of her jump clears it: the user, "a very well-timed hop"). Either way they drop it
// and she sits dizzy (28). Put down, they and it are washed as the gallery's props, over `washMs` (the user, 2026-12-18).
// The Seven Seas' waiter at his tables (tools/population.py `haz_waiter`'s `serve`; his clip assets/ship/waiter/): `stand` px
// from the table's middle, away from the diner he faces; his clip's frames a second, then `afterMs` before he walks on;
// bumped into, he stops `steadyMs` and his tray wobbles `wobble` degrees.
export const WAITER = { stand: 12, fps: 8, afterMs: 300, steadyMs: 1400, wobble: 6 };
export const PAINTING = { speed: 0.8, restS: 3, cryS: 4, fps: 12, walkFps: 5, landAt: 3, ground: 4, reach: 52, over: 26, top: 54, toe: 6, washMs: 220 };
// The party's balloons drifted across deck 8's corridor (part 11's item 14, `Balloons` in src/world/movers.js): within
// `wade` px of one still lying she wades at half her speed (the ball pit's `wading`); one within `reach` px of her middle rolls away from her, up
// to `give` px, easing `ease` of the way a frame, and back once she has gone; a landing on them from a jump pops the one
// under her (`pop`: px of her middle to its); gone by the evening of the catch (`until`).
export const BALLOONS = { wade: 4, reach: 14, give: 7, ease: 0.2, pop: 9, until: 'catch' };
// The cleaner's wet floor (part 11's third round, 18; `Mop` in src/world/movers.js): she turns round and mops the strip
// behind her for `tellS` (the strip comes up wet under her mop), it shines for `wetS`, the last `fadeMs` of it
// flickering dry, and is dry for `dryS`. Run onto wet: "Slipped!" (scenario 1). The pace is the user's to tune.
export const MOP = { tellS: 0.9, wetS: 3.5, dryS: 3.0, fadeMs: 700 };

// The gangway officer's lunch (the user's play, 2026-11-29, F9: "he is munching, and she is standing there with the
// closed dish"; then: "1. She handles him the dish properly 2. He removes the cover with a similar motion, and the
// cover just disappears behind him 3. He finishes, and the plate/tray disappears, and he lowers his hands to his
// regular pose"). `gap`: px between their middles as she hands it over, her tray then exactly where his clip's first
// frame has it, on his palm. `seq`: his `lunch` clip's frames in the order played, an eighth of a second each (he has
// it, twice; his other hand to the lid, the lid lifted; the lid gone, twice; the sandwich to his mouth, bitten, the
// bite twice round; the last of it, his hand down; three rounds of his jaw over the empty tray; the tray gone).
// Built by `assets/source/people/officer-raw/lunch2/compose.py`, its parts in `marks.json` there.
export const OFFICER_LUNCH = {
    gap: 28,
    seq: [0, 0, 1, 2, 3, 4, 4, 5, 6, 7, 8, 9, 10, 11, 12, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 16, 17, 20],
};

// The couple's dance at Bliss (the user, 2026-12-02: once her husband has given her his book, he runs in from the right
// as her dance starts and they dance together, then hug and kiss and he runs off): his run in, `runIn` s from the
// screen's right edge (`edge` px past it) to `gap` px aft of her; the together-parts (`assets/ship/couple/dance.png`, the
// cells' floor row `floor`, her middle column `her`) over the rest of the music's 10 s; his run off at `off` px a second.
// (`hearts`, `linger`: the kiss shorter than at his table's, the user: "shorten the kiss a bit, it's too long".)
// The Photo Studio's Viking (deck 6, 81; src/world/viking.js), his clips set from one clock, each way he faces its own:
// his walk paced by its planted foot (`slide`, px a frame; facing forward his stride is longer, `slideW`), the stop and
// the start each moving him `stepPx` a frame, the turn to us, the battle cry held `cryHold` ms at each end, the shield up
// at a bump into his front or at her cry, the catch of a tangerine in the air (it is caught `catchMs` before it would
// reach the blade), the chop at one on the floor ahead (within his reach and a loop, `chopAhead` px more), the fruit on the blade for `look` ms, faded
// over `fade` ms. Frames a second of each.
// Deck 6's Internet Cafe's technician (83; src/world/tech.js), his round on one clock (the user's, 2026-12-03): typing at
// his desk `type` s (his fingers `typeFps` a second), the swivel (`turnFps`), the push (`pushFps`, the chair moved by the
// clip's own `dx` so his feet stay on the floor), the glide back first at `speed` px a second (3 m/s, "a little faster"),
// easing to a stop over `ease` s, his feet down (`feetFps`), the swivel to face the printer, his thump on it (84,
// `thumpFps`, his fist on its top at frame `hit`), back the same way to `past` px past his spot, his hands up (`liftFps`)
// and in over `slide` s. Rolling (the push and the glide) he is in her way; a hop clears him (`over` px, her feet).
// The printer (84, the user's sequence): `jam` s before his swivel away from his desk it jams, its light blinking red
// (`blinkMs`) and a thin wisp of smoke out of its top every `wispMs`, each rising `wispRise` px and fading over
// `wispLife` ms; at his thump it shakes (`shakeMs`), its light goes green and stays so until he is back at his desk. The smoke does
// nothing to her (the user: "Nothing").
export const TECH = {
    type: 3, typeFps: 8, turnFps: 25, pushFps: 25, feetFps: 16, liftFps: 14, thumpFps: 15, hit: 6, slide: 0.32,
    speed: 144, ease: 0.35, past: 18, dx: [0, 3, 9, 15, 18, 21], over: 44, reach: 10,
    jam: 1.5, blinkMs: 200, wispMs: 250, wispLife: 1400, wispRise: 16, shakeMs: 150,
};

// Deck 6's sleepwalker (rows 85 and 86; src/world/sleeper.js, the user's plan of 2026-12-03): his shuffle `speed` px a
// second (one step of his clip's planted foot, 2 px a frame, at `walkFps`), his turn at each end (`turnFps`); woken by her
// cry, the start and the yawn (`wakeFps`), aside `asideMs`, back asleep (`dozeFps`); a walker who meets her standing
// `stopShort` px off turns back. In her way: `half` px round his middle (`ahead` px more on the side he faces: his arms),
// her body's half more; a hop never clears him (the user: "She cannot hop him"). The alarm (E at the clock in his cabin):
// it rings `ringMs` and stops by itself; he hurries home awake at `homeSpeed` (his walk home's planted foot 3.5 px a frame);
// she is hers again as he comes in; he lies down (`lieFps`); `outMs` after she has left his cabin he sleepwalks out of his
// door. His doors swing open with him over `swingMs`. His clips' windows on their canvases: `win`
// (assets/source/people/sleepwalker-raw/clips/win.json); he stands `dy` px (2 px lower than his frames, the user).
export const SLEEP = {
    speed: 28.8, walkFps: 14.4, turnFps: 10, wakeFps: 10, dozeFps: 10, asideMs: 3000, stopShort: 40,
    half: 10, ahead: 12, ringMs: 2500, homeSpeed: 72, homeStep: 3.5, lieFps: 10, outMs: 5000, swingMs: 250,
    win: { walk: 2, turn: 5, wake: 1, aside: 10, doze: 1, home: 0 }, dy: -2,
};

export const VIKING = {
    slide: 4.25, slideW: 6.5, stepPx: 2, fps: { stop: 10, start: 10, turn: 8, cry: 10, cryDown: 12, guard: 12, guardDown: 8,
        catch: 12, chop: 10, lift: 10, lower: 10 },
    cryHold: 1600, guardHold: 800, catchMs: 330, chopAhead: 12, look: 2200, fade: 700,
    land: { chop: 5, 'chop-w': 6 },       // the chop's frame the blade meets the floor
};

// Bliss's lights (src/world/bliss.js; the user, 2026-12-15): the lamps' colours in turn, `beat` of them a second in the show (the
// DJ's groove), their beams' sweep (rad/s), its width (px at the floor) and strength; the disco ball's rays, their turn (rad/s),
// how far each reaches (px, in turn), their colours and strength, the spot at a ray's end; the show's fade; the curtain's lights
// (the small, the big) and their twinkle. The lady on the sofa: her foot's frames, her sip's, the two it is held at.
export const BLISS = {
    colours: [[96, 120, 255], [230, 90, 200], [90, 230, 120], [255, 150, 60], [130, 220, 255], [200, 110, 255]], beat: 2,
    sweep: 2.2, swing: 34, beam: 0.16, rays: 14, turn: 0.45, reach: [96, 132, 74, 118], white: [0xffffff, 0xd6e8ff, 0xffecc8], ray: 0.41, spot: 0.45,
    fadeMs: 400, star: [[214, 236, 96], [250, 250, 190]], twinkle: 1.3, starMs: 80,
    nodMs: 90, sipMs: 120, sipHold: [8, 9], sipHoldMs: 320,
};

// The Spinnaker's bandstand lights while she plays its piano (src/world/spinnaker.js; the user, 2026-12-15): the lamps' colours in
// turn (the coloured glass's over them), moving on one lamp a note; their beams' sweep (rad/s), its width (px at the floor), their
// strength, and how much more a beam has at a note, dying away in `noteMs`; the show's fade.
export const SPINNAKER = {
    colours: [[255, 112, 84], [255, 200, 84], [120, 222, 120], [104, 172, 255], [196, 128, 244]],
    sweep: 1.5, swing: 22, beam: 0.24, note: 0.2, noteMs: 420, fadeMs: 350,
    // The two guests (the user, "little loops of their own"): how long each is still between (ms, from, to), the lady's page and her look
    // up (after so many pages), the frames she holds with her eyes up (ms), the old man's sip and how long the cup is at his mouth.
    read: [1400, 4200], pageMs: 100, pages: [2, 3], lookMs: 110, lookHold: { 2: 650, 5: 420 },
    rest: [3600, 8000], sipMs: 110, sipHold: { 6: 650 },
};

// The old couple twisting at Bliss (src/world/twist.js; the user, 2026-12-15): `up` rounds of their twist standing at `fps`, down
// and up at `downMs` a frame, `low` rounds low at `lowFps`; how high they are drawn in each frame of the way down and low (px;
// standing, too tall: 99); `reach` either side of their middle on the floor, `heads` in the air (their heads, less 4 px: 29 px of take-offs, as over the others), `forgive` px of their hair; a
// tangerine meets them within `off` px and goes back at `offV` of its speed.
export const TWIST = {
    up: 5, fps: 10, downMs: 75, low: 1, lowFps: 8, high: [60, 59, 57, 55, 52, 50, 48], lowHigh: 47, reach: 24, heads: 19, forgive: 5,
    off: 26, offV: 0.3,
};

export const COUPLE = { runIn: 1, dance: 9, frames: 97, gap: 28, her: 52, floor: 93, edge: 40, off: 220, hearts: 4, linger: 400 };

// The court's secret (deck 12, `sec_court`; the user, 2026-12-05): her own clip `court-shot`
// (assets/source/her/court-shot/) at 10 frames a second, the ball lying `toes` px in front of her middle; hers until
// frame `release` (from 0), then the game's from where her hands held it (`hand`: px in front of her middle, px over
// her feet), up to `peak` px over the rim and down through it in `flight` s, through the net and onto the walk; it
// hops back toward her (`hops`: px high, px along) and rolls back to its place in `roll` s. `ring`: the ring's top
// row, px under the rim's point (the ball sat on it is cut there).
// The telescope on the funnel's top (src/world/topdeck.js `telescope`): her spot from its post (her bend was made there,
// `assets/source/her/scope-look/`), and how near it E finds it (only standing by it, as her mirror's 14); the view's middle from the soft-serve machine and where it starts from that (along
// the tube's line, aft and down); the pan (ms); her husband's place from the machine (his clips' canvas: the spout at
// its column 61, so the sprite stands 3 px aft of the spout), the s a frame of his filling and eating, his smile's two
// frames, his walk's frames a second, px a frame (its planted foot) and how long it is watched; his walk's sprite from his
// machine sprite (its canvas against theirs; it faces aft as drawn).
export const SCOPE = { stand: -24, reach: 12, view: [35, -40], from: [-180, -130], pan: 1400, at: 6, fill: 0.2, eat: 0.13, smile: 0.4,
    walkFps: 8, stride: 5, walk: 1.6, turn: 16 };
export const COURT_SHOT = { ring: 2, toes: 14, release: 11, hand: { x: 13, y: 46 }, peak: 34, flight: 0.76, hops: [[22, 26], [9, 14]], roll: 1.3 };

export const POPCORN = { slow: 60, tell: 6, live: 8, lie: 4000, first: [1000, 1000], again: [6000, 9000] };   // (first, again: the user, 2026-12-05)

export const SIEGE = {
    wait: 0.9, fps: 10, flight: 1.5, peak: 112, lie: 14, lieUp: 5, cheerS: 1.8, duckS: 1.0, onHead: 2,      // (`onHead`: her gag's frame with it already on her head, after a hit in a jump)
    release: { splash_king: [12, 24, 39], splash_knight: [13, 17, 37] },
};

// Splash Academy's tag (src/world/splash.js): two kids run laps over their stretch, the one ahead at `lead` m/s, the one
// chasing at `chase`; at an end the one ahead turns, they meet, `tagS` s of giggles, and the tagged one counts `countS` s
// and chases the other the other way. Into her: on her bottom (27), and both freeze, giggling. Her cry or her dash near
// them: both freeze like statues `freezeS` s.
// A kid touches her within `reach` px of their middle with her feet under `clear` px over the floor (their shoulders: they
// are 37 and 44 px tall; at 34 px and 13 px a hop over one still counted, the user, 2026-11-27).
// (Slower, the user, 2026-11-27: at 2.1 and 2.4 it was "nearly impossible to clear". Their run's clip is played at
// `pace` m/s to its 12 frames a second, slower in step with them.)
export const TAG = { lead: 1.6, chase: 1.8, pace: 2.1, tagS: 0.6, countS: 0.8, freezeS: 3, fps: 12, reach: 9, clear: 26 };

// The steward's round (deck 9, src/world/steward.js; the user, 2026-12-13): times ms, places px, composed and approved in
// docs/part-11-round-3/deck9/r18_scene.py. `lots`: the three pairs of pillows on his trolley (left edge from the trolley's, foot up from its
// top rail, `rail` up from the floor). He: his picture's middle behind the trolley's (`grip`), his head in it, how far the trolley gives
// as he tugs alone, by his clip's frame. A delivery, from the trolley's stop `stop` aft of a door: he is back `aside` px forward of the door
// in `backMs`; the door opens, the arm is out, has them, pulls, the door shuts; the pile falls from `dropAt` of the pull; he is in
// again by `inMs`, on from `goMs`. After his card: `offMs`, then the trolley aft at `wheelSpeed` px a second, by his planted foot.
export const STEWARD = {
    rail: 53, lots: [{ x: 5, up: 0 }, { x: 5, up: 22 }, { x: 5, up: 46 }],
    grip: 16, head: -23, gives: [0, 0, 0, 1, 3, 4, 2, 0], tugFps: 6,
    walkFps: 11,        // (his planted foot goes back 3.7 px a frame: at the push's 40 px a second it stays where it is on the carpet)
    stop: 20, aside: 36, frame: 12, leaf: 10,
    backMs: 220, openMs: 200, reachMs: 260, gripMs: 150, pullMs: 420, shutMs: 200, dropAt: 0.45, g: 0.0011, sag: 8, inMs: 1150, goMs: 1400,
    offMs: 500, wheelFps: 14, wheelSpeed: 46, fortNear: 34,
};
export const PILLOWS = {
    gap: -6, leapMs: 320, up: 5, coverAt: 140, crawlMs: 420, fps: 14.3,
    sounds: [[10, 'towelFlump', 'far'], [13, 'towelFlump', 'near']],
};

export const CHUTE = { fadeMs: 150, dropMs: 2000, leadMs: 60, sink: 30, goneFrame: 12,
    // (Out of it: she dives head first until her head is `binFloor` px over the floor (under it: so that her feet are
    // under the heap's top, all of her in it, the cart drawn over her through the floor's slab); lies there
    // `lieMs`, her feet `under` px under the floor, and stands up in it in `riseMs`.)
    binFloor: -12, lieMs: 260, under: 10, riseMs: 380 };   // (`goneFrame`: her going-in clip's frame, from 1, by which she is all in the hatch)

// Her moves on the balconies (src/world/balcony.js; tools/build_balconies.py): within `reach` px of a partition's
// middle Space starts one; the clips' paces (ms a frame); `stand`: her middle from the partition's where a move sets her
// down, `drop` px over the floor after the crossing; `front`: over her depth, the part of her that is in front of the
// balcony's glass, rail and partition; `peek`: the crossing's frame at which she sees who is on the next balcony, held
// `peekMs` before she goes back; `hintGap`: each move's hint, the second no sooner than this after the first. At a column of the boat walkway (the same climb): `lift`, her picture's px up on the walkway; over it on deck 8
// she hops onto and off the rail, her feet `hop` px up for `hopMs`.
// An occupied balcony whose picture plays (deck 9's card players, `loop:` in `OCCUPIED`, tools/build_balc_cards.py): its
// first frame held, then each in turn, round again (the user's loop 2, shown at these, 2026-12-12).
export const OCCUPIED_LOOP = { holdMs: 1200, frameMs: 150 };
export const BALCONY = { reach: 22, stand: 11, drop: 5, front: 0.36, mountMs: 45, swingMs: 35, climbMs: 50, alongMs: 50, peek: 6, peekMs: 600,
    hop: 16, hopMs: 80, lift: 2, hintGap: 3800,
    // Up a lone post (2026-12-03): her grip on it `mountMs` a frame, the climb's frames from the floor (the fin's are
    // made from the rail, `postLow` px higher) until her raised hand is at the post's top, then a hop onto what it holds
    // up in `postHop` frames of `postHopMs`, its top `postApex` px over the landing.
    postLow: 33, postHop: 8, postHopMs: 40, postApex: 12 };

export const VERBS = {
    crawlSpeed: 88,
    crawlFps: 20,
    crawlHeight: 26,
    crawlWidth: 30, crawlGrow: 125,    // her body's width on hands and knees, and the px a second it widens to it as she sets off
    crawlDrop: 1,         // px her picture is drawn under her body on hands and knees (the user, 2026-11-26), `setCrawl`
    glideFall: 55,
    pushSpeed: 40,        // px/s: her push clip's steps at 11 frames a second (it was 60, her feet slid)
    hop: 0.62,
};

// With Bumbot in her arms, on the way home (§6.1.9): a calm walk, a lower jump; and nothing she
// needs her hands for (ladders, trunks, the crawl, the dash, the parasol, E at things).
// What is above a deck she is on, hidden instead of shown through the decks' dim (the user, 2026-12-03: on deck 10 the deck
// above showed its outside through the dim; "not show what's above deck 10 at all. Just for the deck 10"; of a mock-up of
// three, "let's try solid the way you showed me on the screenshot"): solid dark over everything above the deck's ceiling,
// to the deck above's floor line; `up`, `down`: px of a fade into the dim over the deck above and the slab under its
// floor, none.
// `climb`: px of her climb up a ladder over which it lifts, by her height on it, gone as her head reaches its edge (the
// bridge's hatch; the user: "when she climbs from the bridge, let's transition from the black more gradually").
export const DECK_VEIL = { decks: [10], up: 0, down: 0, climb: 64 };

export const HOLDING = {
    speed: 0.8,
    jump: 0.86,
};

// The game's name in the sun livery's colours, from the top of a letter down: the welcome screen's
// (src/intro.js) and the win screen's.
export const TITLE_BANDS = ['#fbff86', '#f9c22b', '#f9c22b', '#f79617', '#fb6b1d'];

// The win screen (the user's mock-up, 2026-12-05): the whole screen dimmed (`dim`), the name in the
// menu's lettering at the top (`titleY`), and a table of what she found in the popups' lettering
// (`tableY`, a row every `step`, from `half` left of the middle to `half` right of it; screen px).
export const WIN = { dim: 0.86, titleY: 86, tableY: 176, step: 42, half: 190 };
// The pause screen (docs/plan-pause.md; the user's, 2026-12-10, five rounds of mock-ups): the title's middle, the two
// separators' tops (the second only over a table with a row in it), the options' middles and step, the table's top and
// step and half its width (as wide as the widest option of both languages, the Ukrainian first: 398 px), a
// confirmation's two lines, the separators' colour.
export const PAUSE = { titleY: 62, rules: [100, 226], rule: 0x7f708a, optionY: 132, optionStep: 32, tableY: 244, step: 34,
                       half: 200, askY: 254, askStep: 38 };

// The secrets (the user's list, 2026-12-05: docs/plan-secrets.md): each one, completed, chimes the first time and is
// recorded (`world.secretFound(id)`, `save.seen`); the win screen counts them. Nothing else in the game is a secret.
// (The linen room's chute is the nineteenth, the user, 2026-12-09: the chime as she pops up in the towels; the Art Gallery's
// cat portrait the twentieth, the same day: the chime as she turns to us and shrugs at it; deck 10 aft's towel animals the
// twenty-first, the user, 2026-12-13: the chime with the first one's heart; the same day the Medical Center's bell, eye chart
// and scale, twenty-four: the chime as she shrugs, as she shrugs, as she steps down from her reading; Guest Services' microphone
// the twenty-fifth, 2026-12-14: as she shrugs. 2026-12-17: the Chapel's ceremony, watched, is none any more; its bouquet, caught, is, in its place:
// thrown again until she has it, so that it can always be had.)
export const SECRETS = ['sec_dance', 'sec_spotlight', 'sec_peek_sea', 'sec_court', 'sec_telescope', 'sec_piano',
    'sec_slide', 'sec_captain', 'sec_chess', 'sec_hottub', 'sec_jackpot', 'sec_pinata', 'sec_oddbook', 'sec_crate_galley',
    'sec_cat_photo', 'sec_engraving', 'sec_shower', 'sec_chute', 'sec_cat_look',
    'sec_towelart', 'sec_bell', 'sec_eye_chart', 'sec_scale', 'sec_mic', 'sec_bouquet'];

// The pictures (the user's photos and paintings in frames, §6.4): E opens one full screen, the same every time, no chime;
// recorded as seen and counted on the win screen ("Pictures found") by this list, as the secrets are by theirs (the
// user, 2026-12-06: `slot_` "is a very misleading prefix"). Placed by `PICTURES` in tools/population.py.
export const PICTURES = ['pic_lifeboat', 'pic_nook', 'pic_sushi', 'pic_cucina', 'pic_balcony', 'pic_plaque', 'pic_crewcabin'];

// D (B on the controller): every press costs one tangerine, whatever it does (docs/plan-three-uses.md
// §1.1). The cry, "Кісюнічка!!!", startles the people and animals within `reach` px on her deck
// for `startleMs`; each is deaf to the next for `deafMs`. `gapMs`: no second D sooner.
export const CRY = {
    reach: 4.5 * 48,
    startleMs: 3000,
    deafMs: 8000,
    bubbleMs: 1600,
    gapMs: 600,
    shout: 'Кісюнічка!!!',
};

// With the cry, once she has learned it at the Seven Seas (near-catch 1), the lunge: `ms` at
// `speed` times her run the way she faces; nothing frightens her by contact during it and for
// `safeTailMs` after. (Under Bumbot's 300 px a second.)
export const LUNGE = {
    ms: 1000,
    speed: 2,
    safeTailMs: 300,
};

// How she takes a hit (docs/plan-three-uses.md §1.6). Every obstacle that can hit her by its own
// name: each `scareContact`, `scareAir`, `Carry.spill` and `world.lunged` names one (`mark`: what a
// lunge through it leaves on her hair, 'wet', 'soot', 'steam'; `person`: someone she bounces off, in a jump at once
// where she meets them: `back` in `GAGS`). Which of its scenarios a hit is,
// by the side of her it is on and who was moving: src/world/mishaps.js.
export const MISHAPS = {
    chips: {},              // the casino's spilled chips
    popcorn: {},            // the theatre's spilled popcorn (deck 6)
    disc: {},               // the shuffleboard's disc, run onto while it slides (deck 12, 54)
    lead: {},               // the dog's lead (deck 4)
    trays: {},              // trays on the floor by a "Do Not Disturb" door
    papers: {},             // the paper rounds' papers (deck 5)
    vacuum: {},             // the robot vacuums (decks 4 and 9)
    suitcase: {},           // the runaway suitcase (deck 4)
    deckchair: {},          // the deck chair on the wet patch (deck 11)
    cart: {},               // the porter and his cart (deck 4)
    jogger: {},             // the jogger (the promenade)
    breakfast: {},          // the breakfast stewardess's tray (deck 5)
    trolley: {},            // her room-service trolley, wheeled or parked at a door
    stewardess: { person: true },   // the breakfast stewardess herself, her hands empty
    waiter: { person: true },   // the Seven Seas' waiter on his round (deck 5)
    jet: {},                // the kid's water pistol (deck 11)
    light: {},              // the stage's swinging light
    door: {},               // a door that flies open
    ball: {},               // the court's basketballs (deck 12)
    boat: {},               // the boat drill's boat (the walkway)
    sprinkler: { mark: 'wet' },
    steam: { mark: 'steam' },   // the sauna's steam
    towels: {},             // the towel stack
    bedsheet: {},           // deck 10's bedmaker's sheet, falling on her (src/world/bedsheet.js)
    flare: { mark: 'soot' },    // Teppanyaki's flares
    sparks: {},             // deck 4's electrician's power board, its discharge (46)
    lampsparks: {},         // the Stardust balcony's stage tech's lamp, its discharge (row 93)
    blast: {},              // deck 6's blues guitarist's solo, its blast (the user's, 2026-12-01)
    cable: {},              // his cable's floor run
    runner: {},             // deck 4's housekeeper in a hurry (47)
    techroll: {},           // deck 6's cafe technician rolling in his chair (83)
    railgull: {},           // the gulls on the balcony rails
    funnelgull: {},         // the funnel's gulls, on the stairway
    golfball: {},
    cap: {},                // deck 10's officer's cap, rolling at her (10AT)
    cucumber: {},           // deck 11's man under the hood dryer, his slices as he sneezes (row 70)
    towelwar: {},           // deck 11's two ladies and their towel (item 1, VS): either of them bounces her
    waltz: {},              // deck 9's waltzing couple (item 8, RZ): she runs into them, they twirl her (SL)
    planeHead: {},          // a cadet's paper plane at her head's height: stuck in her hair (item 8, SZ)
    plane: {},              // the same plane lower: she just sits down (the user, 2026-12-12)
    tape: {},               // deck 9's officer's tape measure, its hooked end reeling back           // deck 9's golfer's ball, or a tangerine he putts, rolling
    crossgull: {},          // the gulls across her glide to the bow
    dnd: {},                // a "Do Not Disturb" door
    balcony: {},            // the occupied balcony
    gymball: {},            // the gym's balls rolling with the ship (deck 11)
    carrier: { person: true },  // a paper round's steward run into (deck 5; the user's play, 2026-11-29)
    robot: {},              // a delivery robot run into (decks 6 and 9; the user, 2026-12-02: it bounces her)
    flamingo: {},           // deck 8's flamingo dad's ring run or jumped into: thrown back about 1 m (10g, row 62)
    passenger: { person: true },    // a passenger run into: the two strolling and the three at the desk (deck 5), the gallery's (part 11's third round)
    mop: {},                // the cleaner's wet floor (deck 5)
    car: {},                // the boy's remote-control car (deck 5)
    wheel: {},              // La Cucina's wheel of parmesan rolling with the ship (deck 5)
    pillow: {},             // Splash Academy's pillow siege (deck 7)
    kid: {},                // Splash Academy's two playing tag (deck 7)
    painting: {},           // the Art Gallery's painting carried by two handlers (deck 7)
    stool: {},              // the Library's step stool rolling with the ship (deck 6's fill, 22)
    cup: {},                // a cup with a straw rolling in the theatre's aisle (deck 6's fill, 61)
    dust: {},               // the Library's cleaner's dust (deck 6's fill, 60)
    hose: {},               // the deckhand's water on the promenade's planks (deck 6's fill, 75)
    cork: {},               // Magnum's champagne cork in the air (deck 7's fill, 88)
    blender: {},            // Los Lobos' blender with no lid, its drink coming down in front of the bar (deck 12; the user, 2026-12-18)
    coffee: {},             // the Great Outdoors' coffee overflowing her cup (deck 11; the user, 2026-12-06)
    cocktails: {},          // Magnum's cocktail waiter run into (deck 7, row 32)
    card: {},               // the casino's poker player's thrown card (deck 7, row 50)
    cards: {},              // a card of his outburst's
    drone: {},              // Entourage's racing drone (deck 7; the play-test's 3)
    can: {},                // its vending machine's cans, on the move
    florist: {},            // the forward lobby's florist's bouquet run into (deck 7; the play-test's 3)
    floristBack: {},        // her back
    bulge: {},              // the atrium walk's bulge under the carpet, popping up under her (deck 7; the play-test's 4)
    bulgeRun: {},           // the same as she runs, or run into
    vrgirl: {},             // the Arcade's girl boxing in a VR headset (deck 7; the play-test's 7), at her front
    vrgirlBack: {},         // the same at her back
    spider: {},             // a spider on its thread in the linen room's shaft (src/world/shaftwind.js)
    band: {},               // the elastic band across deck 11's aerobics studio (src/world/band.js)
    barbell: {},            // the barbell of deck 11's gym (src/world/barbell.js)
};

// The scenarios of a hit, numbered as in the plan's tables (§1.6). `word`: what she cries
// (`fright.<word>` in src/lang.js). **A hit is its gag and her checkpoint, whatever she carries**
// (the user, 2026-11-19: "I want to play the respawn gags in most of the cases, tangerines or no";
// docs/plan-the-rest.md §3 1.2a): none is lost. `pocket: true`, only a gull that comes down on her
// (20, 21, 22): with a tangerine on her it flies off with one, she ducks (`react`, her clip
// `her-<react>`) and keeps her place, blinking (`POCKET`); with none, its gag. (`react` is also her
// start before running off, where no gag stands in.)
// Her gag, then her checkpoint; until each gag is made, the built one on that side
// stands in: `down` 'sit' (on her bottom, dazed) or 'belly' (on her front, dazed), or with no
// `down` she runs off (`off`). `nothing`: a slow thing she is looking at does not knock her over.
// `gag`: her own gag is made, one picture of her with the thing (`GAGS`, below), played when the
// thing that hit her says how it carries her (`ride` in `scareContact`); `down` is kept for a hit
// that cannot (a tray in her hands spilled, a hit in the air).
export const MISHAP_SCENES = {
    // (`slide`: s she slides on in her slip, from her speed to a stop, before she sits down: the user, 2026-11-27.)
    '1': { word: 'slipped', react: 'slipback', down: 'sit', slide: 0.3 },     // she runs onto the chips, the popcorn, the shuffleboard's disc
    '2': { word: 'tripped', down: 'belly' },     // into the dog's lead: down whatever she carries
    '3': { word: 'tripped', react: 'stumble', down: 'belly', gag: 'tray' },  // onto the trays: she rides one off (`Trays.ride`)
    '4a': { word: 'slipped', react: 'stumble', down: 'belly', gag: 'paperFront' },   // a paper at her front: her leg up behind, on her belly
    '4b': { word: 'slipped', react: 'slipback', down: 'sit', gag: 'paperBehind' }, // at her heel: her leg up in front, on her bottom
    '5a': { word: 'vacuum', react: 'stumble', down: 'belly', gag: 'vacuum' }, // the vacuum, head-on
    '5b': { word: 'ride', react: 'stumble', down: 'sit', gag: 'vacuum' },   // it catches her from behind
    '6a': { word: 'bumped', react: 'stumble', down: 'sit', gag: 'suitcase' }, // she runs into the suitcase
    '6b': { word: 'bumped', react: 'stumble', down: 'sit', gag: 'suitcase' }, // it rolls into her back
    '6c': { word: 'bumped', react: 'reel', down: 'sit', gag: 'suitcase' },  // it rolls into her front
    '7a': { word: 'bumped', react: 'stumble', down: 'belly', gag: 'sledge' },  // the deck chair, head-on: face first onto it, she sleds on it (`WetPatch.ride`)
    '7b': { word: 'bumped', react: 'stumble', down: 'sit', gag: 'chair' },  // from behind: it takes her and collapses (`WetPatch.ride`). **Unreachable** since the chair stands still (2026-11-19); kept (the user, §3 1.3)
    // (The porter's four, on her feet, are the usual falls: "Let's do the floor gags our usual floor gags, as with
    // others. And only the jumps will end on top", the user, 2026-11-29. 8a: she bounces off his bags and sits, 8d's
    // clip; 8c: she trips forward away from the cart and lies dazed, as at the breakfast trolley's (10e). In a jump
    // that meets his bags, whichever of the four it is, she ends on them: `GAGS` cartDrape, cartSit, the ship scene's
    // `mishap`.)
    '8a': { word: 'bumped', react: 'reel', down: 'sit', gag: 'cartFront' },     // into the porter's cart
    '8b': { word: 'bumped', react: 'reel', down: 'sit', gag: 'cartPush' },      // it pushes into her
    '8c': { word: 'bumped', react: 'stumble', down: 'belly', downMs: 1200 },    // it reaches her back
    '8d': { word: 'bumped', react: 'reel', down: 'sit', gag: 'cartBounce' },    // into his back
    '9a': { word: 'bumped', react: 'reel', down: 'sit', gag: 'jogSpin' },     // the jogger, head-on: spun round like a top, she sits dizzy; he runs on
    '9b': { word: 'bumped', react: 'reel', down: 'sit', gag: 'jogBowled' },  // he runs into her: bowled back onto her bottom, he scratches the back of his head, sorry (`jogGag`)
    '9c': { word: 'bumped', react: 'stumble', down: 'belly', gag: 'jogShoved' },  // into her back: shoved, she stumbles and belly-flops; he scratches his head
    '9d': { word: 'bumped', react: 'reel', down: 'sit', gag: 'jogBounce' },   // she into his back: 8d's bounce, he never notices
    '10a': { word: 'bumped', react: 'reel', down: 'sit', gag: 'trayFront' },        // into the breakfast tray
    '10b': { word: 'splashed', react: 'arch', gag: 'trayBack' },                     // it meets her back
    // Her trolley (the user, 2026-11-17: most of the round she wheels it, so it is what she meets).
    // At her front with no one just past it (parked), she trips over it head first (10c); with the
    // stewardess just past it (wheeled), she is bumped back and sits (10d, 8b's clip): over it she
    // would land on her; at her back, she trips forward away from it (10e, her own trip, dazed 1.2 s);
    // into the stewardess's back, she bounces off and sits (10f, 8d's clip).
    '10c': { word: 'tripped', react: 'stumble', down: 'belly', gag: 'trolleyTrip' },    // over it
    '10d': { word: 'bumped', react: 'reel', down: 'sit', gag: 'trolleyPush' },        // bumped back off it
    '10e': { word: 'tripped', react: 'stumble', down: 'belly', downMs: 1200 },          // at her back
    '10f': { word: 'bumped', react: 'reel', down: 'sit', gag: 'trolleyBounce' },      // into the stewardess's back
    '10g': { word: 'bumped', react: 'reel', down: 'sit', gag: 'flamingo' },           // off the flamingo dad's ring, about 1 m back (row 62)
    '11a': { word: 'splashed', react: 'splutter', down: 'sit', gag: 'sprinkler' },  // the jet in her face: the wet gag, 16's (the user, 2026-11-19: `soakRide`)
    '11b': { word: 'splashed', react: 'arch', gag: 'sprinkler' },   // in her back; the same
    '12a': { word: 'bonked', react: 'reel', down: 'sit', gag: 'lightSpin' },  // the stage's light: 9a's spin, she sits dizzy (the user, 2026-11-19: reuse)
    '12b': { word: 'bonked', react: 'stumble', down: 'belly', gag: 'lightShoved' },  // at her back: 9c's stumble and belly-flop
    '13a': { word: 'bonked', react: 'rubnose', down: 'sit', gag: 'door' },  // a door in her face: flat on the wall (`SwingDoor.ride`)
    '13b': { word: 'bonked', react: 'stumble', down: 'belly' },     // it catches her past it. **Unreachable**: the door hits her only facing it (`SwingDoor`); kept (the user, 2026-11-19, §3 1.3)
    '14a': { word: 'bonked', react: 'reel', down: 'sit', gag: 'ballBack' },     // a basketball in her face: stiff as a skittle onto her back
    '14b': { word: 'bonked', react: 'stumble', down: 'belly', gag: 'ballFront' },  // on the back of her head: stiff as a plank onto her face
    '15': { word: 'bonked', react: 'duck', down: 'sit', gag: 'boat' },  // the drill's boat on her head ("Ouch!", the user, 2026-11-21): on all fours, she crawls out
    '16': { word: 'drenched', react: 'shiver', gag: 'sprinkler' },  // a sprinkler: soaked, a sneeze, she squelches back (`Sprinkler.ride`); whatever she carries (the user, 2026-11-18: "the wet gag regardless of the tangerines")
    '17': { word: 'fogged', react: 'splutter', gag: 'steam' },    // the sauna's steam: out of the cloud with her hair a huge puff, she fans herself and swoons (`Steam.ride`)
    '18': { word: 'buried', react: 'reel', down: 'sit', gag: 'towels' },  // the towel stack: its own clip with her (`thingGag`)
    '19': { word: 'singed', react: 'yelp', gag: 'flare' },        // a flare: out of a puff of smoke her face black, her hair on end and smoking; she blinks and coughs out a puff (`Flare.ride`)
    '20': { word: 'swooped', react: 'duck', pocket: true, gag: 'gull' },       // a gull on a balcony rail: on her head (`PerchGull.ride`)
    '21': { word: 'swooped', react: 'duck', pocket: true, down: 'sit', gag: 'stairs' },  // a funnel gull: on her bottom down the stairway (the ship scene's `stairsGag`)
    '22': { word: 'swooped', react: 'duck', pocket: true, gag: 'parasol' },                     // a gull across her glide
    '23': { word: 'startled', react: 'apology', gag: 'sorry' },   // a "Do Not Disturb" door: her hands over her eyes, she tiptoes off (the ship scene's `sorryGag`)
    '24': { word: 'startled', react: 'apology', gag: 'sorry' },   // the occupied balcony: as 23, she tiptoes off to the partition
    // A gym ball (plan-the-rest §7f, 8; the user, 2026-11-26): at her front she trips over it and falls forward, flat on her
    // belly (the built trip, as the dog's lead); at her back it bumps her onto her bottom. No gag of its own.
    '25a': { word: 'tripped', react: 'stumble', down: 'belly' },
    '25b': { word: 'bumped', react: 'reel', down: 'sit' },
    // Splash Academy's kids (plan-the-rest §7f; the user, 2026-11-27): a kid playing tag runs into her: on her bottom, the
    // built sit, dazed without the butterflies (`dazed`); a pillow lobbed over the castle comes down on her head: her gag
    // (`GAGS.pillow`), ending in that same dazed sit with the pillow on her head.
    '26': { word: 'bonked', react: 'duck', down: 'sit', gag: 'pillow', dazed: 'her-dazed-sit-plain' },
    '27': { word: 'bumped', react: 'reel', down: 'sit', dazed: 'her-dazed-sit-plain' },
    // Deck 4's electrician's board (46; the user, 2026-11-30: "we're struck with electricity (new gag)"): her shock, stiff
    // and trembling, flickering electric blue, down to sit with her hair frizzed and smoking (`Sparker.ride`).
    '29': { word: 'zapped', react: 'yelp', down: 'sit', gag: 'shock' },
    // Deck 6's blues guitarist (the user, 2026-12-01: "She's blown back by his solo, and also she can trip over his
    // cable"): his cable run onto, her built trip and fall (as 10e); his solo's blast, her own clip `blast`.
    '30': { word: 'tripped', react: 'stumble', down: 'belly', downMs: 1200, gag: 'cableTrip' },
    '31': { word: 'blasted', react: 'reel', down: 'sit', gag: 'blast' },
    // Deck 6's Library, the cleaner's dust (60; the user, 2026-12-02: "Maybe she shouldn't sit after coughing. More sense
    // would make her just violently coughing and then respawning"): a fit of coughing standing in it, her own clip `cough`,
    // then her checkpoint (`Duster.ride`).
    '32': { word: 'dusted', react: 'splutter', gag: 'cough' },
    // Deck 4's housekeeper run into from behind (47; "gag should be appropriate (running NPC's)"): the jogger's shove onto
    // her belly (9c), and she runs on (no apology: she is in a hurry); head on she spins (9a), into her back she bounces (9d).
    '9e': { word: 'bumped', react: 'stumble', down: 'belly', gag: 'lightShoved' },
    // The Art Gallery's painting, the two bumped into or landed on while they carry it (part 11's item 10): they drop it,
    // she sits dizzy (the user, 2026-11-28: "we play our usual dizzy sitting on the floor gag").
    '28': { word: 'bumped', react: 'reel', down: 'sit' },
    // Magnum's champagne cork on her (deck 7's fill, 88): "Bonk!", the built dizzy sit.
    '33': { word: 'bonk', react: 'reel', down: 'sit' },
    // The coffee overflowing (the user, 2026-12-06): "she drops the cup, it shatters, she is burnt gag, respawn": her burnt
    // gag, `GAGS.coffeeBurn`, played by src/world/coffee.js.
    '34': { word: 'bonked', react: 'hit', gag: 'coffeeBurn' },
    // Magnum's cocktail waiter (row 32): the bounce, his tray and glasses off his hand (src/world/cocktails.js).
    '35': { word: 'bumped', react: 'reel', down: 'sit', gag: 'cocktails' },
    // The casino's angry poker player (row 50; src/world/cards.js): a thrown card on her face, she gropes about and sits; a
    // card of his outburst, facing him, thrown to the floor at once; either from behind her, flat on her belly.
    '36': { word: 'bonked', react: 'reel', down: 'sit', gag: 'cardFace' },
    '37a': { word: 'bonked', react: 'reel', down: 'sit', gag: 'cardsThrown' },
    '37b': { word: 'bonked', react: 'stumble', down: 'belly', gag: 'cardsFlat' },
    // The forward lobby's florist (deck 7's play-test, 3; src/world/florist.js): the bounce, her bouquet down on her head; off her
    // back the bounce alone.
    '39': { word: 'bumped', react: 'reel', down: 'sit', gag: 'florist' },
    '39b': { word: 'bumped', react: 'reel', down: 'sit', gag: 'floristBack' },
    // The atrium walk's bulge under the carpet (deck 7's play-test, 4; src/world/fitter.js): it pops up under her standing, she is
    // bumped up and falls on her bottom; running, or run into, she flies forward and lies flat.
    '40': { word: 'bumped', react: 'reel', down: 'sit', gag: 'bulge' },
    '40b': { word: 'tripped', react: 'stumble', down: 'belly', gag: 'bulgeRun' },
    // The Arcade's girl boxing in a VR headset (deck 7's play-test, 7; src/world/vrgirl.js): thrown back onto her bottom, dizzy; at
    // her back the jogger's shove onto her belly.
    '41': { word: 'bumped', react: 'reel', down: 'sit', gag: 'vrpunch' },
    '41b': { word: 'bumped', react: 'stumble', down: 'belly', gag: 'lightShoved' },
    // A spider in the shaft (src/world/shaftwind.js; the user, 2026-12-07): in her hair, she tears at it.
    '42': { word: 'vacuum', react: 'hit', gag: 'spider' },
    // Deck 10's bedmaker's sheet (10F, the Refinement session, 2026-12-12): under it as it starts to fall, it drapes over her
    // and she staggers about as a ghost, dragging it out of the bedmaker's hands, then her checkpoint (`Bedsheet`'s ride).
    '43': { word: 'buried', react: 'reel', gag: 'bedsheet' },
    // Deck 9's cadets' paper plane at her head (item 8, SZ; the user, 2026-12-12: "the plane can only get tangled in
    // Bumbusik's hair when it strikes her at her head level. Anything lower just sit her down"): stuck in her hair, she
    // looks up, pulls it out, looks at it, lets it fall (her own clip `plane-hair`, `PaperPlanes.ride`). Lower: 10f.
    '44': { word: 'bonked', react: 'duck', gag: 'planeHair' },
    // Deck 9's waltzing couple (item 8; the user, 2026-12-13, in place of 9a's spin, which "doesn't work visually": "they
    // are just pulled in, like spun with them a few rounds, dazzled, and then left on the ground sitting, dazzled"): run or
    // jumped into, she goes round them with their turn, let go on their trailing side, sits dizzy (`Waltz.ride`, `WALTZ.round`).
    '45': { word: 'bumped', react: 'reel', down: 'sit', gag: 'waltzRound' },
    // Deck 11's towel war (item 1, VS; the user, 2026-12-13: "Either one of them bounces her"): the bounce, in a jump knocked
    // back the way she came.
    '46': { word: 'bumped', react: 'reel', down: 'sit', gag: 'towelWar' },
    // The salon's man under the hood dryer (row 70; the user, 2026-12-15): his slice on her eyes as she sits down (`Sneezer.wear`), no butterflies.
    '47': { word: 'bumped', react: 'reel', down: 'sit', dazed: 'her-dazed-sit-plain' },
    // Deck 11's elastic band across the aerobics studio (the user, 2026-12-17: 11EF; src/world/band.js): held at the waist, slung back onto her bottom.
    '48': { word: 'slipped', react: 'reel', down: 'sit', gag: 'band' },
    // Deck 11's barbell across the gym (the user, 2026-12-17: 11EK; src/world/barbell.js): up with it, kicking, down, and she sits dizzy.
    '49': { word: 'slipped', react: 'reel', down: 'sit', gag: 'barbell' },
    // Los Lobos' blender with no lid (deck 12; the user, 2026-12-18; src/world/blender.js): green from her head to her waist, she looks at her hands.
    '50': { word: 'drenched', react: 'shiver', gag: 'blender' },
    // The gym's balls (deck 11; the user, 2026-12-19: "Make her balance on the ball funnily, then lose her balance and fall on her back, legs up, while the ball is rolling forward from
    // underneath her"; `Roller.ride`): up on it, tipping and swinging, on her back with her legs in the air.
    '51': { word: 'slipped', react: 'reel', down: 'sit', gag: 'gymball' },
    // Entourage's racing drone (deck 7's play-test, 3; src/world/entourage.js): in her hair, spun like a top, sat with it on her
    // head. (Its vending machine's cans are the slip, 1.)
    '38': { word: 'bonked', react: 'reel', down: 'sit', gag: 'drone' },
};

// Her gags with a thing (§1.6): whichever side it hit her on, she rides it off (the user,
// 2026-11-16: "I prefer the ride in all cases"); `word` over her head for every one of them
// (the vacuum's "Weeeee!"), else the scenario's. One picture of her with it (`assets/sprites/her-mishaps.png`, cells of
// `GAG_CELL`, the thing's middle on the cell's middle), played where she was hit while the world's
// own is hidden. `her`: px from the thing's middle to hers as she starts sitting down, so that she
// starts where she stood. The vacuum (5b) carries her off out of the screen, gathering speed to
// `speed` px/s by `accel`; the suitcase (6b) rolls on to the end of its roll (from an end, to the
// other) at up to `top` px/s with her on it, slowing (`slow`: its speed per px left, at least
// `least`), tips her off, and she sits there `holdMs`, dazed, butterflies over her head (`dazed`).
// The ride takes `rideS` wherever she was hit (that speed profile run faster for a longer roll),
// and never less than `pace` times its speeds (the user, 2026-11-17: "the suitcase sequence takes
// too long"; their pick, a ride of 3.3 s and the clips 10% quicker). A gag with `fall` plays where she stands,
// facing her way, then she stays so `holdMs`, then her checkpoint: the papers (4a, 4b), whose clip
// starts with her standing on the world's paper; `paper`: px from her middle to the paper's, along
// her facing, in that first picture, so that the clip is set down where the world's paper is (and
// the world's own taken away), and `fast`: its first frames' ms each, the push carried into the fall.
export const GAG_CELL = 112;
// A gag's own sounds on its clips' frames (§3 1.3, 2026-11-19): `sounds: { clip key: { frame (from 1): effect } }`,
// played from the sprite that shows it (the ship scene's `addedtoscene` hook). `onClips` gives several clips the same.
const onClips = (keys, at) => Object.fromEntries(keys.map(k => [k, at]));
const SPIN = onClips(['gags-jog-spin-stand', 'gags-jog-spin1', 'gags-jog-spin3', 'gags-jog-spin5', 'gags-jog-spin7'], { 1: 'spin' });
const STIFF = (first, prefix) => ({ [`${prefix}-stand`]: { 1: first, 7: 'bellyFlop' }, [`${prefix}1`]: { 1: first, 8: 'bellyFlop' }, [`${prefix}3`]: { 1: first, 8: 'bellyFlop' },
    [`${prefix}5`]: { 1: first, 8: 'bellyFlop' }, [`${prefix}7`]: { 1: first, 8: 'bellyFlop' } });
export const GAGS = {
    // Splash Academy's pillow (26; the user, 2026-11-27): it drops on her head and she plops down (PixMiniMax from her stand
    // with the world's pillow over her head to her dazed sit's first frame with it on her head, that frame exactly its last:
    // `assets/source/her-mishaps/pillow-sit/`), drawn `sink` px under her foot as the built sit is; then her own dazed sit
    // without the butterflies (`sit`), the pillow on her head (`hat`), as a kid's hit leaves her.
    pillow: { fall: 'gag-pillow-sit', holdMs: 1800, sink: 3, sit: 'her-dazed-sit-plain', hat: 'splash-pillow' },
    vacuum: { word: 'ride', her: 18, sit: 'gag-vacuum-sit', ride: 'gag-vacuum-ride', speed: 230, accel: 240 },
    // (2 px lower: on her belly she lay over the carpet; 1 px, then "1 more px down"; not on the promenade, where her
    // lowest row is left off; the user, 2026-12-11.)
    paperFront: { fall: 'gag-paper-front', paper: 8, holdMs: 2000, sink: 2, promenadeSink: 0 },
    paperBehind: { fall: 'gag-paper-behind', paper: -6, holdMs: 2000, sits: { 'gag-paper-behind': [5, 2] } },
    suitcase: { her: 20, sits: { 'gag-suitcase-tip': [5, 1], 'gag-suitcase-dazed': [0, 1] }, sit: 'gag-suitcase-sit', ride: 'gag-suitcase-ride', tip: 'gag-suitcase-tip', dazed: 'gag-suitcase-dazed', top: 80, slow: 1.4, least: 16, pace: 1.1, rideS: 3.3, holdMs: 1180 },
    // (The red one, deck 5's: the same clips recoloured, tools/recolour_suitcase.py; the user, 2026-11-26.)
    'suitcase-red': { sits: { 'gag-redcase-tip': [5, 1], 'gag-redcase-dazed': [0, 1] }, sit: 'gag-redcase-sit', ride: 'gag-redcase-ride', tip: 'gag-redcase-tip', dazed: 'gag-redcase-dazed' },
    // The porter's cart (8a to 8d; the ship scene's `cartGag`). `cart`: the clip has the cart in it
    // and is set down where she stands, the cart's middle `cartAt` px ahead of hers (behind, less
    // than 0), the porter brought up to it and his own cart hidden; else it is her alone, set down
    // `her` px behind her middle, and the world's porter and cart stay. 8a: she runs into its front,
    // bounces off and sits (`cartFront`, 8d's clip; he stands). 8b: it pushes her back (the cart's front
    // kept at hers, `fronts`: px ahead of her middle in each frame of the clip) till she sits. 8d:
    // she bounces off his back and sits; he walks on `walkOnMs`, then turns round to
    // her. Then `holdMs`, her checkpoint. **Only a jump ends on his bags** (the user, 2026-11-29; `cart`: the clip has
    // the cart in it, set where the world's cart stands, which is hidden): facing him she is draped over them, her legs
    // kicking (`cartDrape`: `loop`, slowly: at 8 a second it read as twitching, the user; going up into their front,
    // `clip` before it, from its second frame when her feet are `low` px up or more); her back to him she comes down
    // sat on them and he wheels her on `rideM` metres without a stop, sees her, tips his cap (`cartSit`: `tip`, his clip). `sits`: for a clip of hers that ends sat on the floor, [its frame (from 0) where
    // she is down on her bottom, px drawn lower from it], so that her seat is 1 px under the floor line as the built sit's
    // is (`seated` in the ship scene; the user, 2026-11-28: "she is hovering", "it's ground level is inconsistent").
    cartFront: { clip: 'gag-cart-bounce', knock: 70, her: 18, sits: { 'gag-cart-bounce': [3, 2] }, holdMs: 1600, sounds: { 'gag-cart-bounce': { 1: 'cartBump', 5: 'thump' } } },
    cartDrape: { cart: true, clip: 'gag-cart-land-drape', loop: 'gag-cart-kick', low: 18, holdMs: 1600 },
    cartPush: { clip: 'gag-cart-push', knock: 70, her: 18, sits: { 'gag-cart-push': [6, 2] }, fronts: [11, 11, 8, 5, 0, -6, -7, -7], holdMs: 1600, sounds: { 'gag-cart-push': { 1: 'cartBump', 7: 'thump' } } },
    cartSit: { cart: true, clip: 'gag-cart-land-sit', rideM: 2, tip: 'tip', holdMs: 900 },
    cartBounce: { clip: 'gag-cart-bounce', knock: 70, her: 18, sits: { 'gag-cart-bounce': [3, 2] }, walkOnMs: 450, holdMs: 1600, sounds: { 'gag-cart-bounce': { 1: 'cartBump', 5: 'thump' } } },
    // The jogger (9b; the ship scene's `jogGag`): her clip where she stands (`gags` sheet), he stops where
    // he met her and plays `sorry` (his far arm up to the back of his head), then `scratch` until her
    // checkpoint, `holdMs` after her clip ends.
    jogBowled: { clip: 'gags-jog-bowled', jog: true, his: 'sorry', loop: 'scratch', holdMs: 1700, sounds: { 'gags-jog-bowled': { 4: 'thump' } } },
    // 9a: one clip from each odd frame of her run (`clips`), he runs on; she ends sat dizzy (her own dazed
    // sit, butterflies). 9c: he stops behind her and scratches his head; she ends dazed on her belly.
    // 9d: 8d's bounce off his back (her-mishaps sheet, `her` px behind her middle); he never notices.
    jogSpin: { clips: 'gags-jog-spin', jog: true, at: 'spin', dazed: 'sit', holdMs: 1700, sounds: SPIN },
    jogShoved: { clip: 'gags-jog-shoved', jog: true, at: 'shove', dazed: 'lie', his: 'sorry', loop: 'scratch', holdMs: 1700, sounds: { 'gags-jog-shoved': { 15: 'bellyFlop' } } },
    jogBounce: { clip: 'gag-cart-bounce', jog: true, bounce: true, her: 18, sits: { 'gag-cart-bounce': [3, 2] }, holdMs: 1600, sounds: { 'gag-cart-bounce': { 5: 'thump' } } },
    // The stage's light (12a, 12b; the user, 2026-11-19: reuse the jogger's): 9a's spin, 9c's belly-flop.
    lightSpin: { clips: 'gags-jog-spin', jog: true, at: 'spin', dazed: 'sit', holdMs: 1700, sounds: SPIN },
    lightShoved: { clip: 'gags-jog-shoved', jog: true, at: 'shove', dazed: 'lie', holdMs: 1700, sounds: { 'gags-jog-shoved': { 15: 'bellyFlop' } } },
    // The court's basketballs (14a, 14b; plan-the-rest §3 1.2): stiff as a plank onto her back or her face, from
    // her stand or her run's quarter, then lying so with the butterflies (`lie`, set on by `ball.dx`).
    // (`drop`: hit in the air, she stops there and drops straight down; the gag where she lands.)
    ballBack: { clips: 'gags-ball-back', jog: true, meta: 'ball', at: 'back', lie: 'gags-ball-back-lie', holdMs: 1700, drop: true, sounds: STIFF('headBonk', 'gags-ball-back') },
    ballFront: { clips: 'gags-ball-front', jog: true, meta: 'ball', at: 'front', lie: 'gags-ball-front-lie', holdMs: 1700, drop: true, sounds: STIFF('headBonk', 'gags-ball-front') },
    // The drill's boat (15; the user, 2026-11-21, in place of 14a's fall of 2026-11-19): bumped on the head, she sinks onto
    // all fours, dizzy, the butterflies over her head, and crawls out from under it the way she was facing (`crawl`, px
    // a second, at her crawl clip's pace), the boat resting just over her back (`DRILL.pinPx`); then `holdMs`, her
    // checkpoint (the ship scene's `crawlGag`, `assets/sprites/drill.png`).
    // (`crawlMs`: she crawls no longer than this, as short as the other gags: the user, 2026-11-21, "the time she takes to
    // crouch away is too long. Other gags are ended earlier".)
    // ("Don't stop her crouch until the screen fades away completely": she crawls on through the fade.)
    boat: { crawl: 45, crawlMs: 1200, drop: true, sounds: { 'drill-drop': { 1: 'boatThump' } } },
    // The breakfast stewardess's tray (10a, 10b; `fallGag`, her alone where she stands, the world's
    // stewardess and dropped tray staying), only when the stewardess had a tray in her hands (`tray`;
    // else the built fall stands in). 10a: she runs into it, reels and sits, the toast on her head
    // and the flower behind her ear. 10b: it meets her back: the same clip, and she turns round to
    // face it as she falls (`turn`: the clip flipped to her other side, on purpose; the user,
    // 2026-11-17, liked it so: a squirm on the spot looked wrong and the case is rare).
    trayFront: { fall: 'gag-tray-sit', tray: true, holdMs: 1800, sits: { 'gag-tray-sit': [4, 2] } },
    trayBack: { fall: 'gag-tray-sit', tray: true, turn: true, holdMs: 1800, sits: { 'gag-tray-sit': [4, 2] } },
    // Her trolley (10c, 10d, 10f; `fallGag`): the trip over it (10c) is set down by the trolley's
    // middle (`at`: px from it to the clip's middle), the world's trolley drawn over her while it
    // plays (`ride.hide()`); bumped back off it (10d) and bounced off the stewardess (10f), her
    // alone, `her` px behind her middle, as 8b's and 8d's.
    trolleyTrip: { fall: 'gag-trolley-trip', at: -20, holdMs: 900, sounds: { 'gag-trolley-trip': { 1: 'trolleyRattle', 7: 'bellyFlop' } } },
    trolleyPush: { fall: 'gag-cart-push', her: 18, holdMs: 1000, sits: { 'gag-cart-push': [6, 2] }, sounds: { 'gag-cart-push': { 1: 'trolleyRattle', 7: 'thump' } } },
    // The flamingo dad's ring (10g, row 62; the user, 2026-12-10: "He bounces her further back than a normal bounce (the
    // inflated flamingo is the cause)"): thrown about 1 m back onto her bottom, his ring bobbing; played by his own mover
    // (src/world/flamingo.js, `ride`), `walk` or `jump` by how she met it.
    flamingo: { holdMs: 1200 },
    towelWar: { fall: 'gag-cart-bounce', her: 18, knock: 70, holdMs: 1200, sits: { 'gag-cart-bounce': [3, 2] }, sounds: { 'gag-cart-bounce': { 5: 'thump' } } },
    // (`back`: met in a jump, a person throws her back at once from where she is (the ship scene's `throwBack`; the user, 2026-12-15:
    // "I jump onto an NPC, bump into them in mid air, slide down, and then the bounce gag plays"): `speed` px a second away
    // from them, the clip's frames in the air by `ms`, the last of them till she lands, its frame `sits` (from 0) there; `room` px kept
    // between her middle and a wall or shut door behind her, unless she met them nearer it.)
    trolleyBounce: { fall: 'gag-cart-bounce', back: { speed: 120, ms: [70, 90], sits: 3, room: 30 }, her: 18, holdMs: 1200, sits: { 'gag-cart-bounce': [3, 2] }, sounds: { 'gag-cart-bounce': { 1: 'trolleyRattle', 5: 'thump' } } },
    // Magnum's cocktail waiter (35): the same bounce, held longer: the tray comes down on her head 0.78 s in.
    // The casino's poker player (36, 37a, 37b; played by src/world/cards.js): her groping, then `sitMs` sat with the card on
    // her face, it drops off, `dazedMs`; the jogger's throw, the same; her built fall. No word over her. **Every sit at the
    // ground level of the others** (the user, 2026-12-07: "when she is sitting on her bottom, her ground level should match
    // that in other cases"): her seat's row (the lowest 10 px wide) the first under the floor line, as the built sit's:
    // the groping's on row 108 of 112 and the plain dazed sit's 81 of 84, 3 px; the throw (its skirt's
    // last row a px over theirs, 5 px) then hands over to that same sit, `back` px behind where she stood.
    cardFace: { holdMs: 200, sitMs: 900, dazedMs: 1300, wordless: true, sits: { 'gag-card-grope': [18, 3], 'her-dazed-sit-plain': [0, 3] }, sounds: { 'gag-card-grope': { 19: 'thump' } } },
    cardsThrown: { holdMs: 200, sitMs: 900, dazedMs: 1300, back: 22, wordless: true, sits: { 'gags-jog-bowled': [5, 5], 'her-dazed-sit-plain': [0, 3] }, sounds: { 'gags-jog-bowled': { 4: 'thump' } } },
    // Entourage's drone (38; played by src/world/entourage.js): the jogger's spin, `turns` round (hit in a jump from that moment on, `least`
    // of them on the floor), then her own sit, every sit at
    // the floor's level (`sitPx` the spin's seated frames', `dazedPx` her sit's); `headMs` with it on her head, then it goes.
    drone: { holdMs: 200, fps: 16, turns: 4, least: 2, sitPx: 5, dazedPx: 3, headMs: 1000, dazedMs: 1200, wordless: true },
    cardsFlat: { holdMs: 200, sitMs: 900, dazedMs: 2000, wordless: true, sounds: { 'her-tripfall': { 4: 'bellyFlop' } } },
    // The forward lobby's florist (39, 39b): the same bounce; the bouquet comes down on her head 0.75 s in. Too tall to hop, she
    // knocks a jump back.
    florist: { fall: 'gag-cart-bounce', her: 18, knock: 70, wordless: true, holdMs: 1800, sits: { 'gag-cart-bounce': [3, 2] }, sounds: { 'gag-cart-bounce': { 5: 'thump' } } },
    floristBack: { fall: 'gag-cart-bounce', her: 18, knock: 70, holdMs: 1200, sits: { 'gag-cart-bounce': [3, 2] }, sounds: { 'gag-cart-bounce': { 5: 'thump' } } },
    // The bulge under the atrium walk's carpet (40, 40b; src/world/fitter.js, `thingGag`): `airS` in the air, `up` px; sat `sitS`,
    // her seat `sitPx` lower (the floor's level); flat `lieS`, `way` px on from where it caught her.
    bulge: { holdMs: 200, airS: 0.62, up: 40, sitPx: 5, sitS: 1.7 },
    bulgeRun: { holdMs: 200, airS: 0.45, up: 26, lieS: 2, way: 90 },
    // The Arcade's girl's punch (41; src/world/vrgirl.js, `thingGag`): `airMs` the jogger's throw to its landing, `fly` px; then the funnel
    // stairway's last scene, `way` px back from where she stood, `dazedMs`. No word (the approved preview).
    // The elastic band's (48; src/world/band.js, `thingGag`): she runs on against it `runMs`, scrambles on the spot to `strainMs`, is slung back in `slingMs`
    // (`rise` px up), sits `seatedMs`.
    band: { holdMs: 300, strainMs: 1360, runMs: 920, scrambleMs: 70, easeMs: 220, downMs: 160, slingMs: 460, rise: 22, sitPx: 1, seatedMs: 1200 },
    // The barbell's (49; src/world/barbell.js, `thingGag`): to her grip in `easeMs`, her kicks `kickMs` a picture, her sit's pictures `sitMs` (her seat is set in them:
    // assets/source/gym/clean.py), then her dazed sit `dazedPx` lower, as everywhere, `dazedMs`.
    // No word over her: it hid her hands on the bar.
    // The gym ball's (51, `Roller.ride` in src/world/movers.js), as in its preview (assets/source/her-mishaps/gym-ball/preview.py): a hop onto it (`hopMs`, `up` px, `rise` over that), then
    // its pictures, [frame of `ball-balance`, ms] each; from the first 14 the ball is off from under her (`roll`: px/s and how it slows, px/s/s), and from `lie` on her legs sway.
    // `sway` px the ball goes to and fro under her. No word over her (the user).
    gymball: { holdMs: 150, wordless: true, hopMs: 170, up: 24, rise: 14, sway: 4, roll: [150, 90], lie: 25,
               play: [[0, 75], [1, 75], [2, 75], [3, 75], [4, 75], [5, 210], [6, 65], [7, 65], [8, 65], [9, 65], [10, 65], [11, 65], [12, 65], [13, 170],
                      [12, 60], [11, 60], [10, 60], [9, 60], [8, 60], [7, 60], [6, 60], [5, 150], [6, 55], [7, 55], [8, 55], [9, 55], [10, 55], [11, 55], [12, 55], [13, 260],
                      [14, 60], [15, 65], [16, 65], [17, 65], [18, 65], [19, 65], [20, 65], [21, 90], [22, 70], [23, 80], [24, 120],
                      [25, 95], [26, 95], [27, 95], [28, 95], [29, 95], [30, 95], [31, 95], [32, 95], [25, 95], [26, 95], [27, 95], [28, 95], [29, 95], [30, 95], [31, 95], [32, 95]] },
    barbell: { holdMs: 200, wordless: true, easeMs: 130, kickMs: 100, sitMs: 90, dazedMs: 1300, dazedPx: 3 },
    vrpunch: { holdMs: 200, airMs: 500, fly: 36, way: 39, dazedMs: 2300, wordless: true },
    cocktails: { fall: 'gag-cart-bounce', her: 18, wordless: true, holdMs: 1800, sits: { 'gag-cart-bounce': [3, 2] }, sounds: { 'gag-cart-bounce': { 5: 'thump' } } },
    // The towel stack (18): its own clips with her in them, played by the stack (`TowelStack.ride` in
    // src/world/movers.js, the ship scene's `thingGag`): buried, then her head up in a towel turban, a
    // towel swan on it; `holdMs` after, her checkpoint.
    // Her burnt gag at the coffee station (34; tools/build_coffee_burn.py): played by the station itself (`thingGag`), its
    // last frame held `holdMs` before her checkpoint.
    coffeeBurn: { holdMs: 500 },
    // A spider in her hair (42; src/world/shaftwind.js, `SHAFT.wind`).
    spider: { holdMs: 0 },
    // (Deck 10's sheet, 43: the ghost's last frame held this long before her checkpoint; the user: "Make her respawn at the end
    // of the sheet-wearing phase".)
    bedsheet: { holdMs: 600 },
    towels: { holdMs: 1400, sounds: { 'towels-bury': { 6: 'towelFlump' }, ...onClips(['towels-run0', 'towels-run2', 'towels-run4', 'towels-run6'], { 7: 'towelFlump' }) } },
    // Step 4a's first gags, each the thing's own clip with her (`gags` sheet, tools/build_gags.py),
    // played by the thing (`thingGag`). The door (13a): slammed flat on the wall, she slides down. The
    // tray (3): she rides it off at up to `speed` px/s (from her run's, `accel` px/s²). The deck chair
    // (7b): it takes her on `slideMs` along the wet patch, then collapses. The gull (20): it sits on her
    // head and she runs off flailing at her run's speed, out of the screen.
    door: { holdMs: 1200 },
    tray: { holdMs: 600, speed: 260, accel: 300 },
    chair: { holdMs: 1300, slideMs: 450 },
    // 7a: the chair head on (`WetPatch.ride`): she dives face first onto it and it folds flat; from the clip's frame
    // `sledFrom` she sleds on it the way she dived, from her slide's speed to a stop over `slideMs`, at most `reach` px
    // past the patch's end (clear of the palm's pot); a beat (`holdMs`), her checkpoint.
    sledge: { holdMs: 1300, slideMs: 500, sledFrom: 6, reach: 14 },
    // (`balconyMs`: on a balcony, shut in between its partitions, how long she runs to and fro with it before `holdMs`.)
    gull: { holdMs: 400, balconyMs: 2600 },
    // The sprinkler (16): from her run she slides to a stop over `slideMs`; soaked, she stands
    // `holdWetMs`, sneezes (its sound `sneezeAtMs` in), and squelches off at `walkV` px/s for `walkMs`.
    sprinkler: { holdMs: 150, slideMs: 330, holdWetMs: 250, sneezeAtMs: 450, walkV: 26, walkMs: 2300 },  // (walkMs 1300 until 2026-11-19, the user: "it cuts off a bit too soon")
    // Los Lobos' blender (50, `Blender.ride`): caught (`frameMs` a picture; from her run she slides to a stop over `slideMs`), then dripping (`dripMs` a picture); no word over her (the user).
    blender: { wordless: true, holdMs: 250, slideMs: 330, frameMs: 72, dripMs: 110 },
    // The steam (17): a burst wraps her for `coverMs` (from her run she slides to a stop over
    // `slideMs`; set `clear` px clear of the sauna's door) and thins over `clearMs`, her hair a huge puff; she stands `holdPuffMs`, fans herself,
    // swoons and sits (her plop `plopAtMs` into it; 1 px lower as she sits, the user, 2026-12-15).
    steam: { sits: { 'gags-steam-swoon': [4, 1] }, holdMs: 900, slideMs: 330, clear: 34, coverMs: 380, clearMs: 650, holdPuffMs: 250, plopAtMs: 500 },
    // The flare (19): a puff of black smoke wraps her for `coverMs` while she jumps back out of the
    // flame (`back` px past its reach, over `slideMs`), and thins over `clearMs`: her face sooty, her
    // hair on end; she stands `holdSootMs`, blinks, and coughs out a puff (its sound `coughAtMs` in).
    // Her shock (46): `sits` 2 px lower from the clip's frame 14 (seated) and in her dizzy loop (the user, 2026-11-30: "When
    // she sits down, move her two pixels down"); her dizzy loop `dazedMs` before her checkpoint.
    // (3 px since 2026-11-30, the user: "when sitting down, shift her one pixel down (all the sit-down gags should end at
    // the same ground level)".)
    // Her blast (31): pushed `back` px from him over the clip's first frames, then her plain dazed sit. Seated at the
    // ground level of her other sits (the user, 2026-12-01: "when she sits down as part of the gag, she has to be at the
    // same ground level as in the rest of the cases"): her seat row (the lowest 10 px wide) 1 px under the floor line,
    // as the shock's: the clip's seated frames (from 11) have it on their cell's row 109 of 112, as the shock's, so 3 px;
    // her plain dazed sit on row 81 of 84, so 3 px, as the pillow's `sink`.
    // Her trip over his cable (30): her feet kept on the spot as she falls forward (src/world/movers.js `TRIP_FEET`).
    cableTrip: { holdMs: 0, dazedMs: 1600 },
    blast: { holdMs: 200, dazedMs: 1600, back: 40, sits: { 'gag-blast': [11, 3], 'her-dazed-sit-plain': [0, 3] } },
    // Her coughing fit in the dust (32): standing, 1 px under her foot as her own picture (`PLAYER.sink`), then her
    // checkpoint, her last frame held through the screen's fade as every gag's is; no word over her (`wordless`: the user,
    // 2026-12-02, D4: "remove the bubble, the animation itself should be convincing", and "She doesn't vanish from the
    // screen": the preview's fade-out of her picture is gone).
    // (Its last cough played twice: the clip's frames 0 to 13, then 8 to 13 again, its sound again at the 16th.)
    planeHair: { holdMs: 0 },
    // Deck 9's waltzing couple's round (45; played by src/world/waltz.js, `WALTZ.round`): then her checkpoint.
    waltzRound: { holdMs: 200, wordless: true },     // (no word over her: the user, 2026-12-13, "Remove the bubble")
    cough: { holdMs: 0, wordless: true, sounds: { 'gag-cough': { 2: 'herCough', 6: 'herCough', 10: 'herCough', 16: 'herCough' } } },
    shock: { holdMs: 200, dazedMs: 1600, sits: { 'gag-shock': [14, 3], 'gag-shock-dazed': [0, 3] }, sounds: { 'gag-shock': { 2: 'yelp' } } },
    flare: { holdMs: 1000, slideMs: 260, back: 44, coverMs: 360, clearMs: 600, holdSootMs: 300, coughAtMs: 330 },
    // A funnel gull's swoop on the stairway (21): from the step's corner nearest her she sits down hard,
    // facing down the flight, and at once bumps down on her bottom, a step each three frames at a
    // constant pace (the user, 2026-11-18: "let her just bump down at a constant speed, starting
    // immediately"), to the foot, and off onto the roof, slumped; `frameMs` each frame. Then dizzy, butterflies
    // over her head (the user, 2026-11-18): her dazed loop `dazedLoops` times at `dazedMs` a frame, `holdMs` after.
    stairs: { stairs: true, word: 'bumpy', frameMs: 60, dazedMs: 110, dazedLoops: 2, holdMs: 0 },
    // 22: a gull across her glide with no tangerine on her (the ship scene's `parasolGag`): the parasol
    // blown inside out, `flipMs` a frame while she still sinks at the glide's pace; then she looks up at it
    // and kicks her legs, `kickMs` a frame, dropping out of the screen, a softer fall than a closed
    // parasol's (`fall` px/s², at most `maxFall` px/s: it still catches a little air).
    parasol: { air: true, word: 'whoa', flipMs: 80, kickMs: 100, fall: 500, maxFall: 240 },
    // 23 and 24: a "Do Not Disturb" door opened on its guest, or a balcony with someone on it, with no tangerine on her (the ship scene's `sorryGag`): a
    // startled hop, both hands over her eyes, her cheek blushing; then she turns away from the door and tiptoes off
    // at `speed` px/s (her planted foot's own pace, 2.6 px a frame, at the clip's 26 ms a frame) to the next wall or door across the
    // deck or a balcony's partition (`partitionShort`), a beat there (`holdMs`), or out of the screen; then her checkpoint.
    sorry: { sorry: true, speed: 100, holdMs: 600, sounds: { 'gags-dnd-tiptoe': { 3: 'tiptoe', 7: 'tiptoe' } } },
};

// Teppanyaki's flares (`Flare` in src/world/topdeck.js): the chef's flourish before the flame, s;
// the flame's rise to its full heat, s; the lull after a flare, when her running at it does not start
// another, ms; how much later her cry makes his next one, ms; how near she may be, of the way she runs
// in the flourish and the rise, for her coming to start one (nearer, the flame would rise behind her).
// The funnel's smoke (the user, 2026-11-27: "the approach we did with the DJ's smoke machine. Just less volume. Out of each
// pipe. Random cycles of more and less amount of smoke"): soft puffs drawn each frame by the ship scene (`drawSmoke`), out of
// each pipe's mouth across its width, rising (`rise` px) and bending aft with the wind (`drift` px) over a puff's `lifeMs`,
// swelling from `r0` to `r0 + grow` as they thin. Each pipe gives more and less by turns (two slow swells out of step,
// `swellMs`, its own phase), at least `least`; a puff born while its pipe gives little is never born, so a lull drifts off
// up the plume as one.
export const FUNNEL_SMOKE = { puffs: 44, lifeMs: 3000, rise: 55, drift: 100, r0: 3.5, grow: 7, alpha: 0.45, least: 0.15,
    swellMs: [2300, 1300], burst: { r: 3, alpha: 1.6 } };   // (`burst`: the horn's blast, `smokeBurst`)
// Her fists in her pull at the horn's cord (`her-pull`, frames 0 to 4 of her sheet's `pull`; the user, 2026-11-27: her hands
// held nothing): [the fist's front column, its top row] in her 84 px cell, facing right, measured from the front-most skin
// pixels. The handle follows them; at rest its top hangs `HORN_REST` px over the funnel's top, where the first frame
// takes it.
export const HORN_FISTS = [[50, 31], [51, 30], [52, 35], [53, 45], [53, 39]];
export const HORN_REST = 56;
// The horn's scene (src/world/horn.js; the user's remake, 2026-11-27, docs/horn-remake-log.md): one clock, in ms from
// the moment her fist closes on the handle. The camera pans from the top to the sun deck, on to the bow and back to her
// (the user: "I liked the pans"; as long as the old scene's), and is at each place a moment before Bumbot comes into
// it: he is what sets everyone off (the user: "What moves things around is running Bumbot, not the horn").
export const HORN = {
    stepSpeed: 62,                      // px/s: her step or two to the cord
    pullMs: 70,                         // a frame of her pull
    blastAt: 320, blastMs: 1500,        // the blast
    shake: 0.006, ringMs: 170,
    letGo: 560, cordMs: 260,            // she lets go of the handle; it swings back up
    earsMs: 70, trembleMs: 110,         // her hands to her ears, a frame; hunched, a frame
    downAfter: 150, turnAfter: 260,     // her hands down once it stops; she turns the way he went
    // Bumbot off the bar: px up and forward (clear of the trumpets' bells), in ms, a hang; his fall to the platform
    // `land` px forward of her; a crouch; away.
    cat: { up: 34, drift: 22, upMs: 240, hang: 120, fallMs: 400, land: 58, crouch: 110, run: 620, frameMs: 70, runMs: 55 },
    floorAt: 164,                       // a shot's floor on the screen, px from its top (where the top's own floor is)
    sunAt: 2100, panSun: 1500, sunCalm: 200,    // the pan to the sun deck; nothing there yet
    catRun: 520,                        // px/s: Bumbot through a shot
    // His leap over the old lady on her lounger and what stands at its foot: off the floor this far aft of its middle, down this
    // far forward of it, this high.
    catLeap: [92, 66, 54],
    // (The officer is off his knees as Bumbot is still this far aft of him, so that he is rising as Bumbot passes under
    // him: the user, 2026-11-27, of 14 px: "the rival jumps a bit late, Bumbot is already past him".)
    startBefore: 100, startMs: 90,
    cardFrame: 3, cardMs: 520, cardUp: 16,
    // (The old lady starts as Bumbot is this far aft of her: her arms are up, her hat or her book in the air, as he is over
    // her; her clips' paces are `OLDLADY`'s.)
    boltBefore: 120,
    turnMs: 140, chargeAfter: 420, charge: 340, chargeMs: 62,
    hurdle: [96, 68, 280],              // off the floor this far aft of the lounger's middle, down this far forward; px/s over it
    sunHold: 250, panBow: 1700,         // the sun deck as they left it; the pan to the bow
    // Bumbot into the bow's picture, by the kids' pool; each gull is off as he is still this far from it, with a burst
    // (it was 30 px and a slow start: he was on the gull before it had left the water).
    // (`liftSeen`: never before he is this far inside the picture.)
    bowCalm: 200, liftBefore: 80, liftMs: 2300, liftSeen: 12,
    bowHold: 1350, panBack: 1900,       // from his coming to the pan back to her
    endHold: 120,
};

// Deck 12's old lady on her lounger (made again, the user, 2026-12-14; src/world/oldlady.js). Her clips' ms a frame; a page turned every so
// often, ms; `near`: the glare, m. **The mojito:** where Bumbusik stands for it, px aft of the lounger's middle (the tray where her hand
// reaches), the frame of `take` her fingers are at the glass from, a sigh after each sip, how long after the glass is back the
// tray goes and in how long (before the book: the user), where the held-out book's top left corner is [px aft, px up]; `out`: clear of the wall, her middle. **The horn's scene:** her start's ms a
// frame, where her steps begin, px/s and ms a frame of them (by her planted foot); where her book lies if she still had it, [px
// from the middle, px up on the slats], seen from her start's `leftAt` frame. **A tangerine** off her: how tall she is, px up, over her chest and head, her lap,
// her legs, how far from the middle she reaches, where a lob from aft and from forward comes down on her [px from the middle, px up], and how
// far clear of the wall it lands. `z`: where her "z" starts.
export const OLDLADY = { readMs: 100, pageEvery: [5000, 9000], lookMs: 90, near: 4, dozeMs: 190,
    stand: 30, taken: 8, takeMs: 110, sipMs: 110, sighMs: 330, trayMs: 250, awayMs: 200, book: [11, 47], nodMs: 120, out: 8,
    upMs: 70, leftAt: 3, off: 2, hurry: 140, hurryMs: 50, lies: [7, 14],
    body: { chest: -8, knees: 20, reach: 41, head: 54, lap: 32, legs: 24, lobAft: [-18, 46], lobFore: [16, 26] }, fruitOut: 26, z: [-18, 56] };
export const FLARE = { tellS: 0.9, riseS: 0.13, coolMs: 2500, lateMs: 1500, nearK: 0.65 };

// The drill's boat (`DrillBoat`, src/world/outside.js; the user, 2026-11-19: "the drill starts too late, I can
// just run past it freely"): lowered over `lowerS`, hoisted over `hoistS`. Like the flares it answers her
// coming: running at it, the tell starts so that the keel is at her head as she is `inPx` under its end; not
// once she is nearer than `nearK` of that, and not for `lullMs` after it is hoisted (her way through). On her,
// it comes down over her lying (stiff on her back, 15) as far as on the bare walkway (`pinPx` higher: none, the
// user: "the first gif had the boat at a lower level") and stays down until she is back at her checkpoint.
export const DRILL = { lowerS: 1.1, hoistS: 1.6, lullMs: 1500, nearK: 0.6, inPx: 64, pinPx: 26 };

// Handing a tangerine over (§1.6, 23 and 24): her apology's clip, the tangerine in her held-out
// hands from its `frame` on (behind her, her hands over it: `dx` px ahead of her, `dy` up), taken
// by the hand at the door `giveMs` in; she stands for `ms`.
// The Library's books (GAME_DESIGN.md §6.1.2, docs/plan-three-uses.md §4.1): fifteen out on the ship (the fifteenth on
// Splash Academy's bookshelf since 2026-11-27, the user's; its title, text and cover to come from them); the shelf's
// gaps, the nook's `books_all`, the HUD's count and the pages all go by this.
export const BOOKS = 15;

export const HAND_OVER = { dx: 18, dy: 33, frame: 2, giveMs: 950, ms: 1400 };

// A tangerine she gets flies to the HUD's count (§1.7): `ms` along an arc `arc` px high (the
// screen's px), one after another `gapMs` apart; the count changes as each lands.
export const TALLY = { ms: 400, arc: 70, gapMs: 80 };

// A gull's take (the ship scene's `pocket()`): she flinches `flinchMs` (her duck: `recoverMs`), her
// way slowed by `slow` px a second each second, and blinks for `safeMs`, untouchable.
export const POCKET = {
    flinchMs: 340,
    safeMs: 1500,
    // (Out of her checkpoint's door after a scare: nothing touches her for a while, blinking between her own tone and a
    // washed one, a slower blink than a gull's take: the user, 2026-11-30, "Add a small invisibility delay when we appear
    // at a checkpoint after a respawn. Like, blinking by changing tone between standard and washed out. For 2 seconds".)
    respawnMs: 2000,
    respawnBlink: 140,
    slow: 300,
    recoverMs: 700,
};

// A tangerine loose in the world (src/world/tangerine.js): how it bounces (`bounce`, a share of
// its speed kept), how fast a floor slows its roll (px a second, each second), below what speed
// it lies still, how near her feet she picks it up, how long
// before she can catch it again, and from what speed down onto a floor it makes a sound.
export const LOOSE = {
    bounce: 0.35,
    rollDecel: 200,
    rest: 10,
    reach: 12,
    pickDelayMs: 600,
    thudAt: 60,
    landKeep: 0.45,     // of its speed along the floor kept when it comes down hard (a lob stops near where it lands)
    hardAt: 260,        // px/s down that is a hard landing
    // In a pool it floats in the water, not on it (the user, 2026-12-13: "A tangerine should float in the water, not lay on
    // top of its surface"): its middle `sink` px under the surface, the rest of it seen through the water, bobbing `bob` px
    // up and down in `bobMs`; dropped in, it goes under `dip` px, comes up and settles in about `dipMs`, gliding on `glide`
    // of its way along meanwhile.
    float: { sink: 2, bob: 1, bobMs: 1500, dip: 9, dipMs: 900, glide: 0.3 },
};

// F (RT on the controller): the throw (docs/plan-three-uses.md §1.2), one tangerine, underarm from
// her hand (`hand` px ahead of her middle, `handY` over her feet). The roll: low, it bounces once
// and rolls about six metres. With ↑, the lob: high and short, its top about 2.3 m ahead and just
// under a corridor's ceiling. She stands for `ms` while she throws; it leaves her hand at `releaseMs`.
export const THROW = {
    roll: { vx: 240, vy: 60 },
    lob: { vx: 250, vy: 355 },
    hand: 18,
    handY: 32,
    ms: 440,
    releaseMs: 250,
    fps: 16,
    // In the air (the user, 2026-11-20: "a player expects" to throw while jumping): F straight forward from her
    // hand's height, ↑ and F the lob from there; once a jump, her arc kept, her clip (`her-airtoss`) over her jump's
    // pose for `airMs`, the fruit off her hand at `airReleaseMs`; `carry` of her own speed along goes with it.
    // (Forward and a little up: a level throw dropped below a gull on a light within 1.5 m; this one meets it
    // from 0.5 to 2.5 m whenever in the jump it leaves her hand, but at the end of her fall.)
    air: { vx: 260, vy: 200 },
    airHand: 7,
    airHandY: 23,
    airMs: 400,
    airFps: 20,
    airReleaseMs: 150,
    carry: 0.5,
};

// A fall longer than one deck is a scare (§5.6). The margin keeps an ordinary one-deck drop, plus
// a little rounding, well clear of the limit, even from the top of a deck's end bulwark, 32px over
// its floor (the user fell from deck 9's stern bulwark to deck 8's terrace, 2026-11-07).
export const LONG_FALL_MARGIN = 56;

// While the game is being made, nothing is saved (the user, 2026-11-16: "remove save games (for
// now) ... Just don't save my progress"): every load is a new game, and every link works as it
// did (the plain one with the welcome screen and the intro, `?play`, `?at=`, the rest). `?real`
// keeps the save, as she will get it; every playtest opens with it. Set to false before the gift.
export const DEV_FRESH = true;

/** Whether this load keeps no save (`DEV_FRESH`, unless `?real`). */
export function devFresh() {
    return DEV_FRESH && !new URLSearchParams(location.search).has('real');
}

export const SAVE_KEY = 'bumbusik-save-v3';   // v2: the progression (§6.1); v3: the verbs, the books

// Deck 6's sticker door, the kid's water gun (part 11's third round, row 87; src/world/doorjet.js `DoorJet`). Its round in
// ms, stage by stage from the door coming ajar (the rest of `cycle` it is shut); his axis out and in from the door's left
// edge (`out`: his face clear of the wall's edge as the squirt leans him back; `in`: all of him behind it), his picture cut
// `edge` px in from it; `drop` px under the floor line (the user); the squirt's frame `hold` (his smirk) held while the
// jet runs; the walk's `steps` frames over a step in or out; the nozzle in that frame from his axis and the floor.
// (Composed and approved in docs/part-11-round-3/deck6/r87_kid_play.py.)
export const DOORJET = {
    cycle: 4500, offset: 0,
    stages: [['ajar', 100], ['out', 220], ['squirt', 400], ['jet', 1200], ['unsquirt', 400], ['back', 220], ['closing', 100]],
    out: 9, in: -19, edge: 4, drop: 1, hold: 3, steps: 4, nozzle: [20, -22],
};

// Magnum's champagne cork (part 11's third round, row 88; src/world/cork.js `Cork`; the user, 2026-12-05). The barman's four
// clips, each at its frames a second (his cork's: assets/source/people/barman-raw/cork/); the cork leaves the neck where
// `leave` (clip, frame from 0) starts, from `mouth` (px from his axis the way he faces, px over the floor: the cork's
// middle in that frame); in the air `fly` s each way (forward -1, aft 1; the user: "The cork has to fly faster"), along
// the bottle's line (45 degrees up) to its landing; one bounce (`bounceS`, `bouncePx` on, `bounceUp` high); a quarter
// turn each `tumbleMs`. Like the flares it answers her coming: the round starts so that the cork comes down through
// `meetPx` over the floor (her head) as she is there, not once she is nearer than `nearK` of that; `coolMs` after a round before the next; with her
// near and not coming, one every `periodMs`. He faces the way she comes from, and stays so.
// The boat walkway's tarp (row 78 made over, src/world/tarp.js): its round at `fps` frames a second after `rest` s lying
// (the data's): the lift, the flutter twice, the settle; out (her head's height, the flap's reach at the front) from its
// step `out[0]` to `out[1]` (the lift's last two, the flutters, the settle's first two); her gag at `gagFps`; `front`: px from her middle to her front as she runs aft (the
// gag's first frame: her front at the flap's reach); `hit`, the gag's frame the canvas closes over her (a sound), `lands`,
// the pull-off's frame it lies on the deck again; `stack`: the solid stack's from and to (px from the canvas's left) and
// its height (the canvas's top, 45 px over the floor, a px down for her picture's sink).
// It answers her coming (the user, 2026-12-06: "it is really hard to get trapped in this ... almost a secret"): running aft
// at it at rest, once `lull` s have passed since its last round, the gust begins so that the flap is fully out (its step
// `full`) as her front reaches its reach; while she runs aft at it on the floor within `near` px forward of its reach it
// starts no round of its own (it waits for her, so that her run always meets it; standing and watching, it flaps on); and
// while she runs at it, it flutters on rather than settle (the flutter loops by itself).
// Deck 7's duty-free carton on its cart (row 31, src/world/dolly.js): hopped onto, it rolls its data's `roll` m the way
// of her hop in `secs` s, slowing evenly to a stop (or to the shop's door); its wheels' sound every `click` px rolled. She
// is held standing where she lands until its speed is down to `free` of its start (the user, 2026-12-06).
export const DOLLY = { secs: 1.1, click: 22, minVx: 20, free: 0.15 };
// Tradewinds' perfume tester (row 23, src/world/perfume.js; the user, 2026-12-06: EK, the tap, the carton's block, and
// "She has to hold it like on the jet preview. And the spray has to go back at herself, and cover her in the perfume
// cloud"). Her clip at `fps`; a spray every `periodMs` (from the last one's end, her idle between), unless the carton is
// near. Its cap at `nozzle` (px in her 64 px canvas, its lowest row 61 on her floor), pressed at the clip's frames `press`:
// each press a stream back from the cap to her face (`face`) in `streamMs`, then a cloud round her (its middle `at`)
// swelling to `radius` px, living `lifeMs`. Caught in it while it is thick (`thick`, of its life): the Library dust's
// coughing fit (32; the user: "The gag should be as the one in the library"). `nearPx`: the
// carton rolling that near her, she holds her spray and turns to us (`tap`); stopped within `coverPx` of her middle, it
// blocks her; `resumeMs` after it has gone, she starts again. Her cloud's colours `tints`.
export const PERFUME = {
    fps: 8, periodMs: 2800, nearPx: 150, coverPx: 32, resumeMs: 1200, thick: [0.12, 0.75],
    clip: 'spray-jet', press: [3, 5], nozzle: [54, 19], face: [40, 14], at: [31, 22], radius: 28, streamMs: 180, lifeMs: 1500,
    tints: [0xfbd9e4, 0xf2b6c9, 0xffffff],
};

// Magnum's sitters and cocktail waiter (deck 7, row 32 made over; the user, 2026-12-06 and 07; src/world/cocktails.js, the
// pictures tools/build_magnums.py). `sipFps`: a sip's eight frames. `washBy`: his wash while she can pass him, this many times his place's 8%. His gag, px and seconds as in the approved rough
// (docs/part-11-round-3/deck7/r32_gag_rough.py, r32_gag_behind.py): `palm` [ahead of his middle, over the floor] the tray
// leaves from; `head` [behind her middle, over her feet] where it lands on her, `landS` in, up to `trayTop` px over the
// floor on the way; from behind, ahead of him on the floor (`ahead`, px from his middle), `aheadS` in, up to `aheadTop`, a
// hop of `hopS`; the glasses down at `smashS`, a quarter turn each `quarterS`: head on, one `by.her` px behind her head
// (30 in the rough: its pieces touched her hand) and one `by.him` px behind him (22: its pieces lay on his shoes); `tops`: how high, the red and the green.
// `meet`: px from his middle to hers as she runs into him, at his tray (`front`) or his back, as the rough has them (a hop
// over him keeps the line's own narrower reach). He scratches his head at `scratchFps`, from frame `scratchFrom` round and round.
export const COCKTAILS = {
    sipFps: 6, washBy: 1.75, meet: { front: 27, back: 22 }, palm: [13, 42], head: [20, 34], landS: 0.78, trayTop: 92, aheadS: 0.62, aheadTop: 76, hopS: 0.22,
    smashS: 0.55, smashFps: 12, quarterS: 0.11, by: { her: 38, him: 34, tops: [74, 84] }, ahead: { tray: 56, red: 34, green: 80, tops: [70, 78] },
    scratchFps: 10, scratchFrom: 4,
};
// Deck 8 forward's conga line (row 52, 2026-12-09; src/world/conga.js): px a second along the floor (0.6 m/s), px apart on
// the leader's trail, her place behind the tail (her hands 14 px ahead of her middle, the little one's back 6 px behind his),
// a turn's half circle (px), the kids' step (8 frames a bar), her step (8 frames, two steps: her planted foot slides 2.5 px
// a frame, so 11 a second keeps it on the floor at 29 px/s) and shake (frames a second);
// the leader turns `short` px short of her; over `over` px her feet are over their heads; held `reach` px from a kid's
// middle past half her body; `grace` ms after she lets go with no hold; a tangerine shared `share` ms.
// Deck 8 forward's choir door (the user, 2026-12-09; src/world/choir.js): the notes out of it while she is within `near` px
// on its deck, one every `every` ms; E within `reach` px of its middle and she steps to `spot` px from it on her own side
// (its edge, facing it) and leans in, her `listen` at `fps`, its last frame held; the choir (`src`, the user's video's second half)
// looped at `gain`, faded in over `fadeIn` s; any key of play and she is hers again, the singing gone in 0.08 s.
export const CHOIR = { near: 330, every: 900, reach: 24, spot: 24, fps: 10, gain: 0.9, fadeIn: 0.25,
                       src: 'assets/sound/choir.mp3' };
// Deck 8's lady with the bags (`fed: 'bag'` on her line in tools/population.py; src/world/hazards.js `bagging`; the user,
// 2026-12-09: "the tangerine bounces from her into her bag. She puts the bags down and looks into them. While she's doing
// that, she's passable"): the tangerine off her into the red bag's top (`bag`: its px on her standing picture's 64 px
// canvas, feet on row 62) in `fly` ms, `rise` px over the line; a `beat` ms; then `plan`, each [clip, its frames, frames a
// second]: the bags down, a look, her hand in the red bag (twice deeper), a look, the bags up (`bagsdown` backwards).
export const BAGS = { fly: 450, rise: 14, bag: [35.5, 41], beat: 250, plan: [
    ['bagsdown', [0, 1, 2, 3, 4, 5, 6, 7, 8], 10],
    ['bagslook', [0, 1, 2, 3, 0, 1, 2, 3], 6],
    ['bagssearch', [0, 1, 2, 3, 4, 3, 2, 3, 4, 3, 5, 6, 7], 8],
    ['bagslook', [0, 1, 2, 3, 0, 1, 2, 3], 6],
    ['bagsdown', [8, 7, 6, 5, 4, 3, 2, 1, 0], 10],
] };
// Deck 8's steward polishing the corridor's handrail on his knees (the user, 2026-12-10: KL, KP, KR, KU, KX, LL;
// src/world/polisher.js): his `polish` at `polishFps`, `loops` rounds of it at a stop (from, to); his `shuffle` on his knees,
// `step` px a round at `shuffleFps`; a stop each `every` shuffles where his cloth (`cloth` px ahead of his middle) is on the
// rail, never on a door (`doorPad` px round its picture); at her dash or her cry his `start` at `startFps`; `over` px his height
// on his knees (a hop clears him with her feet over it); `near` px: he turns back short of her standing in his way.
// Deck 8's flamingo dad (row 62, the user, 2026-12-10; src/world/flamingo.js): his walk paced by his planted foot (`step` px a
// frame at `walkFps`), at his door half turned to it his fumble in his side pocket `fumbleFps`, his half turn `turnMs` either
// side of it; her dash through him his hug (she came from behind) or his glance back (from ahead)
// `reactFps`, the ring's squeak; her bounce off his ring `bounceFps`, his ring's bob `ringFps` from the frame she is thrown;
// with a load within `load` px, or her cry, his back to her a while (`backMs`), out of her way.
// Her bounce off his ring: its frames `bounceMs` each, her contact frame `contactMs`, the throw's first frames a little longer
// (`throwMs`: the user, 2026-12-10, "slow down (a little bit) the initial speed up"; her fall and landing at the clip's own pace:
// eased to the end "it looks like she's hovering").
// Deck 10's guest of 10230 (row 65, the user, 2026-12-12; src/world/guest.js): his walk paced by his planted foot (`step` px a
// frame at `walkFps`); at each end of his stretch a look at his watch (`watchFps`), a pause (`turnMs`) and back; her dash past
// his front his look back after her (`glanceFps`); with the tea within `notice` px of him he walks ahead to his door and waits
// on its threshold; E there, she stands `stand` px aft of the door's middle holding it out, his take (`takeFps`), her hands
// down at its frame `grip` and half a pace back (`back` px, `backMs`), his hold `holdMs`, the book handed to her, `inMs`
// after its cover is closed the door shut on him; any other
// load within `load` px, or her cry with one, his back to her a while (`turnedMs`). Waiting at his door, his watch every
// `waitEvery` ms; while he waits there, E at his door reaches `reach` px either side of it (from where she hands it over).
export const GUEST = { walkFps: 8, step: 2.7, watchFps: 10, glanceFps: 10, takeFps: 10, turnMs: 300, notice: 240, stand: 30, grip: 4,
    back: 4, backMs: 160, holdMs: 600, load: 62, turnedMs: 1600, waitEvery: 3400, reach: 40, inMs: 500 };
// Deck 10's man photographing the dome (the user, 2026-12-13, 10AE; src/world/domeman.js): his shuffle backwards and his walk
// back, frames a second and px a frame (by their planted foot); the camera lowered, raised; his near-topple at her dash; how
// long he holds still before the click and after it, ms; how near her standing in his way stops him, px behind him (his
// backpack reaches 20) and ahead of him; a load this near turns his back, at least that long, ms; the middle of him she meets,
// px forward of his feet's (the backpack), how near it, and how high over the floor her feet clear him; his wash with a tangerine,
// the eaters' part of the place's (src/highlight.js's EATING_WASH).
export const DOMEMAN = { shuffleFps: 10, shuffle: 2, walkFps: 10, walk: 3, lowerFps: 10, toppleFps: 11, offerFps: 14, aimMs: 600, shotMs: 700,
    behind: 46, ahead: 40, load: 62, turnedMs: 1600, middle: 4, reach: 9, over: 42, fedWash: 0.6,
    // (A thrown tangerine's bounce off him into his hand: its time in the air, ms, from in front and from behind him (over his hat),
    // its weight, px/s2; under `catchLow` px over the floor he does not notice it.)
    catchMs: 430, overMs: 620, weight: 900, catchLow: 8 };
// Deck 10's officer who tosses his cap (the user, 2026-12-13, 10AT; src/world/capofficer.js): where on his round he starts (`startAt`), his
// stroll (px/s, px a frame by his planted foot, ms between tosses, `room` px from an end he does not toss), his stops and frames, ms;
// every second toss he drops. **The cap:** it rolls `rolls` px from his
// hands, `evenS` s at one speed, then slowing over `slowS`; its fall and its bounce; its rim's radius; its half width and
// height for her (a hop's); slower than `harmless` px/s it trips no one; tipping over, s a picture; how far past his round it may go (`past`).
// **The chase:** px/s, px a frame, how long he gapes first, `pickAt` px behind the cap he bends for it; bent, what she meets of him is
// lower (`bentOver`) and ahead of his feet. **The tangerine:** he sees one this near (`sees`, px), its time into the cap, ms; the cap's mouth from his
// middle and his feet (`bowl`); where he holds it as he takes it out (`held`, by the frame); off him it bounces at `offV` px/s.
export const CAPOFFICER = { startAt: 0.35, walk: 48, walkPx: 4.2, strollMs: [1800, 3600], room: 24, stopMs: 300, frameMs: 80, readyMs: 160, onMs: 600,
    rolls: 140, evenS: 1, slowS: 0.75, fallS: 0.14, bounceS: 0.2, bounce: 7, r: 7.5, capHalf: 5, capHop: 15, harmless: 25,
    tipS: 0.08, past: 150, chase: 112, chasePx: 8.4, startleMs: 520, pickAt: 24, waitMs: 900, pickMs: 95, saluteMs: 1000,
    reach: 8, over: 42, bentOver: 32, bentAhead: 9, ahead: 40, load: 62, turnedMs: 1600, fedWash: 0.6,
    sees: 110, catchLow: 10, catchMs: 400, weight: 900, bowl: [12, 37], digMs: [100, 100, 100, 100, 260, 100, 100, 100, 100, 120],
    held: { 4: [14, 44], 5: [16, 38], 6: [14, 36], 7: [14, 36], 8: [14, 36], 9: [13, 36] }, offV: [60, 130] };
// Deck 10's guest locked out on his balcony (the user, 2026-12-14, 10BD; src/world/lockedout.js): ms a frame; the window in his
// cabin's door (px in the room's picture from its left, over its floor); frames he listens between his knocks inside; his wave's own
// place by the way he faces, where his middle is at the door (`bodyDx`); his call not again for `heyMs`; a tangerine off him, px/s.
export const LOCKEDOUT = { frameMs: 100, window: [251, 81], rest: 5, waveDx: { '-1': 10, 1: 5 }, bodyDx: 4, heyMs: 6000, offV: [60, 130] };
// Deck 10's girl at hide-and-seek (the user, 2026-12-13, 10AL; src/world/hidegirl.js). px from her middle to her column's,
// hidden (`tuck`), peeking (`peekOut`), looking down after a tangerine (`lookOut`), and how fast she moves there (`slide`, px/s);
// Bumbusik this far past her column she slips out (`slip`), `behind` px behind her she stays, at `speed` (hers is 140),
// `tuckAt` px short of the next column she makes for its back; farther than `lost` she gives up; `duck` and `peekFar` the
// distances she peeks between, how long, how often; `turn`: how far past her column before she turns round behind it; px a
// frame of her steps; her start's and her head's frames a second; her shush not again for `shushEvery`; her wash.
export const HIDEGIRL = { tuck: 10, peekOut: 17, lookOut: 18, slide: 110, slip: 28, behind: 30, speed: 115, scurry: 150, tuckAt: 32, lost: 190,
    duck: 52, peekFar: 200, peekMs: 1500, peekEvery: [2600, 4800], settleMs: 2200, turn: 24, stride: 3.8, fps: 10, startFps: 11,
    notice: 70, shushEvery: 2500, wash: 0.2 };
// Deck 10 aft's two brothers in swim goggles (row 66, the user, 2026-12-12; src/world/goggles.js): their startle at her dash
// played `startleDy` px lower than the floor rule puts it ("When they startle, move them 1px down"); the scoop's frame whose
// hand is on the floor (`grab`) and how far ahead of his middle that hand is (`reach`, px); not startled again for `againMs`;
// a door stays ajar while he is within `ajarPx` of it, and `shutAfter` s after he is in; a thrown tangerine within `catchPx` of his
// middle (and between his feet and his head) has reached him.
export const GOGGLES = { startleDy: 1, grab: 4, reach: 10, againMs: 1500, ajarPx: 18, shutAfter: 0.25, catchPx: 8 };
// The sofa stuck on the midship stairs (the user, 2026-12-13; src/world/sofa.js), one round of `round` ms: the newcomer's `heaves`
// (8 frames of `heaveMs`, the sofa `rock`ed px by frame), his wipe (12 frames of `wipeMs`), listening until he bends to it again
// at `bendAt`; the old hand's arm up at `raiseAt` (6 frames), scratching, down at `lowerAt`, pointing at `pointAt`; heard within `near` px.
export const SOFA = { round: 6300, heaves: 3, heaveMs: 112.5, wipeMs: 110, bendAt: 5600, raiseAt: 900, raiseMs: 100, scratchMs: 135,
    lowerAt: 3120, pointAt: 4100, pointMs: 105, rock: { 2: [1, -1], 3: [2, -2], 4: [2, -2], 5: [1, -1] }, near: 300, wash: 0.12 };
// The carpenter on the midship stairs up from deck 11 (the user, 2026-12-14; src/world/carpenter.js): his wash, as the sofa's two men's one deck
// below; his panel's knock heard within `near` px.
export const CARPENTER = { wash: 0.12, near: 300 };
// The Garden Café's buffet (the user, 2026-12-14; src/world/buffet.js): how often each of the six stops at a stall they come to, for how long, how
// long they are out of sight between two rounds (ms, from and to), how far apart walkers keep (px, a metre), a reach's ms a frame, the rest between two.
export const BUFFET = { stops: 0.6, stand: [2000, 4500], behind: [1200, 5000], apart: 48, reachMs: 130, rest: [500, 1400] };
// Washie by the Garden Café's door from the pool deck (plan-the-rest §7g, the user, 2026-12-14; src/world/washie.js), px from his middle and ms: his stand; his two lines
// over and over while she is within `near`: `line` each, then `pause` ("make him repeat his singing bubble", the user), the bubble's sound only in the first round
// of a pass (`again`: how far she has to have gone); the first meeting taken from `from` forward of him to `to` aft, she at
// `spot`, `walk` px/s to it, its clock `scene` from the approved GIF (her hands and his squirts as [frame, ms], the mist's two puffs [from, long], the
// duet, its end); the duet again after `still` beside him (`duet`, from and to); a tangerine: his clip `wash`, the squirts, its release, tossed to her within
// `tossPx`; `sung`, one of his lines as he sings it aloud; `hum`, how many of her idles come with his song; `alone`: not aloud by himself with her this near and the first meeting about to begin, which has its own.
// (Their wiggle together slower and longer since the user played it, 2026-12-14, "Their singing together happens very fast": 120 ms a frame, 2.6 s, where it was
// 92 and 1.4; its step is five frames long, so that after frame 14 comes 5. His alone at her dash keeps the quick one, its wiggle once more round since his song is heard, 2.4 s.)
const TOGETHER = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 5, 6, 7, 8, 9, 10, 11].map(f => [f, 120]);
const QUICK = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14].map(f => [f, 92]);
export const WASHIE = {
    stand: 26, near: 260, again: 340, line: 800, pause: 500, singMs: 95, from: 62, to: 36, spot: 50, walk: 100, duet: [-56, 22], still: 900, sparkMs: 600, tossPx: 340,
    sung: 1440, catchMs: 120, hum: 0.25, alone: 130,
    scene: {
        turn: 90, duet: 1780, end: 4400, puffs: [[470, 200], [750, 220]],
        hands: [[0, 60], [1, 80], [2, 80], [3, 180], [4, 160], [5, 160], [6, 170], ...[8, 9, 10, 11, 12, 13, 14, 15, 16, 17].map(f => [f, 70]), [19, 90], [20, 400]],
        squirt: [[0, 70], [1, 70], [2, 70], [3, 110], [4, 60], [6, 180], [4, 80], [6, 200], [13, 90], [14, 80], [15, 80], [0, 150]],
        wiggle: [[1, 110], ...TOGETHER, [15, 110]], his: [[1, 110], ...TOGETHER, [1, 110]],
    },
    wash: [[3, 150], [4, 130], [3, 90], [4, 130], [3, 90], [10, 70], [11, 70], ...[12, 13, 14, 15, 16, 17, 18, 19].map(f => [f, 75]), [20, 120], [21, 90],
           [22, 80], [23, 80], [24, 80]],
    squirts: [150, 370], squirtMs: 190, release: 1450,
    loud: [[1, 80], ...QUICK, ...QUICK.slice(3), [1, 90]],
};
// The fan waiting on the aft stairs (the user, 2026-12-14, 10BH, and 2026-12-15, 11BY; src/world/stairfan.js): ms a frame, how many he rests
// between two sighs, his picture's corner from the stairs' foot (px along and up), the sofa's wash.
export const STAIRFAN = { frameMs: 100, rest: 12, at: [0, 104], wash: 0.12 };
// Deck 10's linen cart and the towel animals she folds at it (the user, 2026-12-13, 10T to 10W; src/world/towelart.js): the
// seven in the user's order (the things atlas' `towelart-<name>`), each with how far ahead of her middle its near end is held,
// px (the tall ones clear of her face, the low long ones in over her forearms); where she may stand at it (px from its middle, from and to) and how near E
// works; her folding clip's frames a second, the frames a rustle of cloth plays on; how long she shows what she has made;
// how high it is held (px); her steps to the door (ms a
// px); from the knock to the door (ms); the cart's wash at rest, the corridor's props'.
export const TOWELS = { animals: { elephant: 7, bear: 7, swan: 7, turtle: 1, dragon: 1, anteater: -2, alligator: -4 },
    stand: [-15, -3], reach: 26, foldFps: 9, cloth: [2, 7, 11], showMs: 600, up: 31, pxMs: 14, knockMs: 450, wash: 0.35,
    // (The tangerine tossed back to her out of the door's gap (the user, 2026-12-13): how high it leaves it and how high she
    // has it, px over the floor, the lob's top over the higher of them, its time, ms.)
    thanks: { up: 31, to: 28, top: 8, ms: 480 } };
export const FLAMINGO = { walkFps: 8, step: 4.3, fumbleFps: 8, turnMs: 160, reactFps: 10, bounceMs: 91, contactMs: 60, throwMs: [130, 115], ringFps: 12, load: 62, backMs: 1600, endMs: [600, 1400] };

// Deck 9 aft's kid in a towel cape (row 63, the user, 2026-12-11; src/world/capekid.js): his spin at her dash, its frames a
// second and how long his hero pose (its last frame) is held, ms; the frame of it he giggles at (facing us); not again for
// this long after.
export const CAPEKID = { spinFps: 12, holdMs: 900, giggleAt: 9, againMs: 1500 };

// Deck 9's holiday granny on her scooter in the atrium's gallery (row 73, the user, 2026-12-12; src/world/scooter.js): her brake
// at her dash, its frames a second (its last frame her drive's stand); not again for this long after.
export const SCOOTER = { brakeFps: 10, againMs: 1500 };
// Deck 9's golfer (src/world/golfer.js; part 11's deck 9, item 6, the user, 2026-12-12): ms at address before each putt,
// the clip's frame his putter meets the ball (`hit`), the ball's roll into the cup (ms),
// a beat watching it in; the ball's left edge at his putter's head (px ahead of him), the cup's band (its mouth's width, px:
// assets/ship/golf/cup.json), where he stands to pick it out (px from the cup's mouth), the pick's frame his hand has it
// (`take`), the frame back down that lets it go (`drop`), his walk's planted foot (px a frame); a tangerine's reach at his
// feet (px ahead of him, half its width), its roll (ms, px: it rolls badly, short of the cup), its drop off him to the floor
// (px/s², landing at his putter's head beside his ball); after a juggle, none for a while.
export const GOLFER = { address: 1600, hit: 3, roll: 1300, watch: 400, ballAt: 24, band: 5, fetch: -10, take: 6, drop: 2, slide: 3,
                        reachX: 14, reachW: 22, fruitRoll: 1100, fruitGoes: 60, fall: 900, againMs: 1500 };

// Deck 9's officer measuring the officers' corridor (part 11's deck 9, item 7; src/world/officer.js). Her walk (px walked a
// frame: 26 px a round of eight, her planted shoe matched frame to frame; she moves smoothly at her line's speed, the
// user: "between each step she weirdly glitches" when each frame moved her by its own step), her bend (frames a second), her bent steps back
// (frames a second; px each moves her, against the way she faces); the tape: let out (px, RR 3 m), its tab on a door's
// frame (px from the door's forward edge: its forward frame's face, the aft one's), where she stands to hook it (px from the
// door's edge, facing aft or forward), its start at her case (px from her middle, px over her floor), its read (ms), its
// reel back (px/s), the hold before her bend and her turn (ms); a tangerine come to rest near her (px either side; px
// ahead she backs to before measuring it; the tape over it, ms; one thrown at her glances off her back the way it came,
// px/s);
// her look after Bumbusik at a dash (RX, ms).
export const MEASURER = { walkSlide: 3.25, bendFps: 10, backFps: 10,
                          backStep: [-2, -3, -2, -2, -2, -3, 0, -1], out: 144, tab: [2, 30], standAt: [-14, 48],
                          exit: [15, 18], read: 1200, reel: 400, hook: 300, turn: 300, fruitReach: 80, fruitMin: 22, fruitRead: 900, glance: 50,
                          look: 1000 };

// Deck 11's towel war (item 1, VS; src/world/towelwar.js; the user, 2026-12-13). Px, from the middle between the two (`x`):
// where the bodies of the two stand (`ladies`), the group's half width. The tug's and the flight's frames a second, the
// flight's frames in turn (`fly`: up there until she is out from under it: her cry's bubble goes before it meanwhile); the
// towel's top `top` px up. `reach` past her own half her front meets one of them on the floor (where her back is drawn), `air` in a jump, come at them faster than `runAt` px/s (slower she is
// only held); `over`: her feet this high she is over them;
// `air`: in a jump, only this near her middle meets one. On the towel: `arms` px past its ends still catch her (the arms that
// hold it); the dent under her feet, px, `dentMs` each; then `up` px/s up (deck 12 is 128 px over the floor and she is 59) and on
// at what carries her `clear` px past the far one in `flightS`, at most `maxOn`. Her dash within `dashAt` px sends the towel
// up. A tangerine off the towel: `fruitUp` px/s up, `fruitOn` on at the least; `tall`: how high one of the two is to it. `drop`: their picture on the floor.
export const TOWELWAR = {
    ladies: [-50, 47], half: 72, tugFps: 9, flyFps: 16, fly: [0, 1, 2, 3, 4, 5, 4, 5, 4, 5, 6, 7, 8, 9], drop: 1, top: 38,
    reach: 23, over: 42, air: 11, arms: 14, runAt: 60,
    dent: [3, 6, 3], dentMs: 50, up: 225, flightS: 0.46, clear: 18, maxOn: 240,
    dashAt: 104, fruitUp: 230, fruitOn: 110, tall: 56,
};

// Deck 9's waltzing couple (item 8, RZ; src/world/waltz.js; the user, 2026-12-12): their glide (m/s, the line's own `v`),
// a whole turn of their clip every `turnPx` px or so (each leg of their stretch a whole number of turns, so that they come
// to its end on their standing frame); their dip at each end: down and up at `dipFps`, held `holdMs` (1.5 s), the moment
// they are passed, out of her way from its first frame to its last (walked or hopped through; the user, 2026-12-13);
// standing they are too tall to hop (`over` 70 px, her feet rise 65: never cleared); their missed step (TR) at `missFps`;
// their reach either side (px); a tangerine caught waist high and up (`catchLow`..`catchHigh` px over the floor, `catchX` px either side of
// their middle; the user: "If it hits them waist and up, it goes to their hands"), shared at `biteFps`: her bite at
// `bites[0]`, his at `bites[1]`, her last at the first again on the clip's first half; the fruit in her fingers (`fists`,
// px ahead of the cell's middle, up from its bottom, a frame each: bite/fists.json moved to the cell, its middle 3 px under
// her fingertips).
export const WALTZ = { turnPx: 38.4, dipFps: 10, holdMs: 1500, missFps: 10, biteFps: 10, over: 70, reach: 18,
                       // (`catchHigh` over their heads, her hands up: a lob reaches them there; the user, 2026-12-13. Under the
                       // waist one bounces off them, `offThem` of its speed back, and lies at their feet.)
                       catchLow: 28, catchHigh: 92, catchX: 22, offThem: 0.3, bites: [4, 12],
                       fists: [[14,44],[14,44],[-1,47],[2,47],[2,47],[1,47],[5,44],[6,44],[4,47],[1,47],[-3,49],[-2,49],[-3,49],[-3,49],[0,47],[-1,47]],
                       // Their round with her (45; the user's preview r8-pull.gif, 2026-12-13): her middle `r` px from theirs, round
                       // them the way they turn (clockwise seen from above: their leading side, behind them, the other side, in
                       // front), one round to a turn of theirs, facing their middle (the jogger's spin's frames by her place on the
                       // round, `byAngle`: west facing east, behind them facing us, east facing west, her back to us, then the
                       // fifth); `rounds` met head on, `behind` from their trailing side (she ends on it either way); into the
                       // round from where she was in `easeMs` (out of a jump, down to the floor); let go, she spins out on her own
                       // at `outFps` and sits (the spin's own sit, its seat `sitPx` under the floor row), then her dazed sit
                       // (butterflies, `dazedPx`) `dazedMs`.
                       round: { r: 24, rounds: 1.5, behind: 1, byAngle: [6, 2, 3, 4, 5], easeMs: 300, outFps: 10, sitPx: 5, dazedPx: 3,
                                dazedMs: 1500 } };

// Deck 9's cadets throwing paper planes from their doorways (item 8, SA; src/world/planes.js; the user, 2026-12-12): the
// throw at `fps` from the pocket (his frame 7, her 8) round to it, the plane let go at frame 3 from `release` (px from the
// thrower's middle the way they face, px over the floor: where the generator had it, the clip's frame taken out), its glide
// `flyMs` down to the floor `land` px short of the other's door's near edge, on along its own curve until 2 px lower (the
// user: "continue its path"), lying `lieMs` and gone (the user: "Be gone after a second"); `lullMs` between throws; their
// places in their doors (his middle `him` px in from his door's left edge, cut at `edge`; hers `her` px in, leaning out over
// its left jamb: "The door cannot be mirrored"); her head's band (px down from her top) where a plane tangles in her hair;
// a plane met head on in her dash goes `back` (the user, 2026-12-13; they no longer duck in): at `v` px/s over the whole way,
// fastest at first (`ease`: it must get ahead of her, dashing at 280), `up` its share rising (`lift` px, or to `high` over the
// floor if that is more), `least` px and `leastMs` at the least; at her "Excuse me!" with a load the throws wait `excuseMs`;
// a tangerine near, the nearer looks (`lookMs`, TF); both washed `wash` (20%), in their doorways too (the user, 2026-12-13, UQ).
export const PLANES = { fps: 10, pocket: { cadet_m: 7, cadet_f: 8 }, releaseFrame: 3, release: [25, 47], flyMs: 2200, fallMs: 450, lieMs: 1000,
                        lullMs: 1000, him: 14, her: 8, edge: 4, land: 26, head: 16, excuseMs: 3000, lookMs: 1800, wash: 0.2,
                        back: { v: 300, ease: 2.5, up: 0.3, lift: 6, high: 42, least: 24, leastMs: 450 } };

// The honeymooners' picture (deck 9; the user, 2026-12-13; src/world/honeymoon.js, the preview r10-film.gif, approved): the
// marks of its one clock (ms), and each clip's pace (ms a frame). `x0`: their cells' column 0, px from where the groom waits;
// `mark`: where she stands for it, px from that column (the two hands' cameras are one there). Their feet `down` px under the
// floor's row ("move them 1px down"). `reach`: how near E is. In at their door: `pushAt` ms into the carry it swings open.
export const HONEYMOON = {
    x0: -84, mark: 6, down: 1, reach: 70,
    at: { offer: 300, reach: 650, take: 1100, pose: 1250, eye: 1900, shot: 3350, step: 3900, lower: 4550, back: 5500, book: 5650,
          reach2: 7300, got: 7800, hers: 8460, up: 8650, carry: 10150, wave: 11600, walk: 12400, shut: 13050, over: 13500 },
    ms: { offer: 100, pose: 100, held: 140, step: 95, book: 105, up: 90, carry: 90, wave: 100, walk: 90, reach: 90, eye: 110, lower: 110 },
    pushAt: 700, openMs: 80, shutMs: 90,
};

// Deck 10's bedmaker shaking out a sheet in her doorway (10F; src/world/bedsheet.js, the art's README in
// assets/source/people/bedmaker-raw/sheet/): her loop's pace (ms a frame, as approved), the frame of the fling (its sound)
// and the one the catch is tested on (the sheet starting to fall); where she is caught, px from the doorway's middle (the
// sheet's tip as it falls, to 1 m short of the doorway) and how high her feet may be; how near a load or her dash makes
// her gather it in, and at what pace (times the loop's); the bundle let go of that long after; the startle and her toss;
// her ease to the nearest place, the drape's and the ghost's pace (as approved).
export const BEDSHEET = { frameMs: 120, flingFrame: 3, catchFrame: 12, catchFrom: -142, catchTo: -48, catchHigh: 70,
    loadNear: 290, dashNear: 400, gatherPace: 2, dashPace: 4, releaseMs: 600, startleAt: 40, startleMs: 80, tossMs: 1200,
    easeMs: 120, drapeMs: 90, gagMs: 110,
    washMs: 220,            // (her wash coming and going as the sheet is folded and let out, as a figure's: PEOPLE_EASE)
    wash: 0.2 };            // (how far, while passable: 20%, the user's after trying 12, 2026-12-12)

// A thing at a cabin door taken in by a hand that pulls it (the user's NH, 2026-12-11; src/world/world.js `handPulls`):
// where she stands to give a delivery (px aft of the door's middle), the frame's inner edge and the leaf's edge (px forward
// of it: hidden past them), how far the fingertips come out of the gap, and the steps' times (ms).
export const HANDOVER = { stand: 13, frame: 12, leaf: 10, reach: 10, openMs: 200, reachMs: 260, gripMs: 150, pullMs: 350, shutMs: 200 };
export const POLISHER = { polishFps: 8, loops: [2, 4], shuffleFps: 8, step: 10, every: 3, cloth: 14, doorPad: 6, startFps: 12,
                          over: 50, near: 40, load: 62, loadMs: 600 };   // (`load`: a load this near, his start; `loadMs` after it)
// Deck 8's older gent filming the atrium from the gallery's railing (the user, 2026-12-10: KO, KZ, LC, LE, LI, B; src/world/filmer.js):
// facing us, never turned; his `film` at `filmFps` for `filmMs` (from, to), then a side step (`step-r`, `step-l`) of `step` px at
// `stepFps`, turning back at his stretch's ends; a tangerine within `reach` px of his middle: he turns his tablet to it
// (`look-l`, `look-r` at `lookFps`), once; her dash or her cry: he films her going the way she runs, out of her way meanwhile.
export const FILMER = { filmFps: 6, filmMs: [2500, 4500], stepFps: 8, step: 12, lookFps: 8, reach: 72, near: 40 };
// Deck 12's birdwatcher (the user, 2026-12-17: 12AA; src/world/birdwatcher.js). `stride`: px a frame of his walk, by his planted foot; `lead`: he sets off once the
// gull is this far, px, short of its round's middle on its way back (so 2.5 s at each end); `railMs`: never less at the rail; `near`: she stands this near ahead of
// him, to the rail. **Her dash:** he looks once she is `by` px short of him, or after `wait` ms; his clip at `lookFps` each way, `lookMs` held. **The
// tangerine:** to his palm (px ahead of his middle, up) in `flyMs`, `rise` px over the straight way; the gull called at `callMs`, down to `over` px over
// it, from up to `reach` px past its own stretch; `pause` with his palm empty, then his joy.
export const BIRD = { stride: 4.55, lead: 60, railMs: 600, near: 40, by: 20, wait: 700, lookFps: 14, lookMs: 1100,
                      offerFps: 12, flyMs: 550, rise: 26, palm: [17, 56], callMs: 1000, over: 4, reach: 70, pause: 250, joyFps: 11 };

// Deck 12's tai chi class (55; src/world/taichi.js): their round, s: at the rail, the step in (and back), the pose; `solidFrom` s into the step they are in
// her way, `freeFrom` s into the way back no longer; a breath in the pose; the man's wobble at her dash; a tangerine off them, px/s along and up.
export const TAICHI = { rail: 3, step: 0.9, hold: 2, solidFrom: 0.55, freeFrom: 0.35, breath: 2, wobble: 1.5, offV: [40, 90],
                        reach: 18, body: 10 };     // (px from their middle, past half her body: on the floor, to their stretched-out foot; in the air)

// Champs' fan with the foam finger (56, the user, 2026-12-18; src/world/fan.js). Her round: `watch` s at the screen, `tell` s of crouching, the leap (the clip's frames
// `offAt` to `landAt`, `rise` px over the floor each), `cheer` s in the way from her landing, the turn, out of the way `freeAt` frames into it. `screen`: the
// pitch on the bar's screen [x, y, w, h] in the world; `way`: the ball's, [part of the time to the goal, px along, px down]. The bar's others (`bar`): the man in green eats a wing from
// `eat` s on and his fist goes up `fist` s after the goal for `fistS`; the blonde woman sips from `sip` s on and raises her beer `beer` s after the goal for `beerS`, held from her
// frame `held` of the raise; the bartender, on a clock of his own, rubs his mug `rubs` times, then holds it up to the light, `light` s at its highest. `counter`: the
// counter's top row in the room's picture, drawn again over him from there down, [its left edge, its right]. A tangerine: met `glove` px from her middle at the swing's frame `batAt` (over `armHigh` px, the first), sent back at `batV`.
export const FAN = { watch: 3.2, tell: 0.45, cheer: 1.5, watchFps: 5, fps: 14, offAt: 5, landAt: 11, rise: [15, 23, 26, 28, 22, 11], freeAt: 4, reach: 14, body: 10,
                     screen: [5000, 322, 77, 43], signS: 1.5,
                     way: [[0, 40, 21], [0.14, 30, 12], [0.27, 46, 7], [0.41, 38, 27], [0.55, 52, 31], [0.68, 48, 15], [0.79, 62, 10], [0.89, 60, 26], [1, 75, 21]],
                     glove: 34, batAt: [2, 3], batFps: 15, batHigh: 50, armHigh: 26, batV: [150, 70],
                     bar: { eat: 0.5, fist: 0.15, fistS: 1.6, sip: 1.3, beer: 0.3, beerS: 1.7, held: 5, rubs: 2, light: 0.6, counter: 90, span: [330, 563] } };

// Le Bistro's violinist (53, the user, 2026-12-18; src/world/violinist.js): `stay` s at each table, her walk between them (`v` on her line), her clips' paces; `near` px:
// she turns back short of her standing in her way; the couple's kiss `kissAt` s after she is at the other table, every `kissRest` s once she is gone; the bow's flick
// meets a tangerine `batAt` frames in, `bow` px before her middle, at a height of `batHigh` px, and sends it off at `batV`. Her music: `loop`, where in the recording it
// begins (it has a little of its end before that and of its beginning after) and how long it is, s; whole within `full` px of her, gone at `from`.
export const VIOLIN = { stay: 4, playFps: 8, walkFps: 9, noteFps: 12, near: 40, kissAt: 0.5, kissRest: 5, batFps: 15, batAt: 6, bow: 34, batHigh: [14, 58], batV: [150, 70],
                        src: 'assets/sound/violin.mp3', loop: [0.25, 33.97], gain: 0.5, full: 120, from: 480 };

export const CONGA = { speed: 29, gap: 18, herGap: 20, rad: 8, fps: 8, herFps: 11, shakeFps: 10, short: 40, over: 44, reach: 8,
                       grace: 4000, share: 3000 };
export const TARP = { fps: 10, flutters: 2, out: [5, 24], gagFps: 12, front: 17, hit: 3, lands: 9, stack: [102, 250, 44], lull: 0.3, full: 7, near: 900 };

// The casino's angry poker player (row 50; src/world/cards.js `CardSharp`). He loses as she comes within `near` px (not
// nearer than `notNear`), or every `periodMs` with her standing about, `coolMs` after the last: `boilS` of shaking, the
// slam at `slamFps` (the cards up at its frame `outFrame`), then up to `most` thrown cards, each wound up `windS` and
// followed through `followS`, at `v` px/s, none at her nearer than `tooNear`. `throws`: the winding frames he holds, the
// frame it goes at, his fist in the winding frames and where the card leaves (px in front of his middle, px over the floor:
// the skin's, measured), the card's grip off his fist, its lane's height. `stick`: how far off the middle of her head, chest, skirt
// or legs a card may stick (px along, px up and down). `spray`: how many, their spread (px/s apart), up.
export const CARDS = {
    near: 200, notNear: 90, tooNear: 50, coolMs: 3500, periodMs: 6000,
    boilS: 0.8, slamFps: 14, outFrame: 3, turnFps: 14, windS: 0.67, followS: 0.53, most: 3, v: 130, lieS: 4.2, stick: [6, 7],
    throws: {
        low: { hold: [2, 3], last: 4, go: 5, fist: [[-9, 22], [-16, 24], [-20, 26], [-20, 27], [9, 14]], out: [19, 19], grip: [-3, 3], lane: 13 },
        high: { hold: [1, 2], go: 4, fist: [[2, 40], [-22, 62], [-26, 59], [-29, 57]], out: [28, 50], grip: [-2, -4], lane: 76 },
    },
    spray: { n: 13, gap: 17, vy: [100, 250], up: 34, g: 420 },
};

// The forward lobby's florist (deck 7's play-test, 3; src/world/florist.js), px and ms as in the approved preview
// (docs/part-11-round-3/deck7/pt3b_preview.py). `rim`: the top of the bouquet in an urn, over the floor; `handMs` she stands at
// the urn with it, `fussMs` her fuss (`shake`: its frames she goes on with while Bumbusik is within `clear` of her); `stands`: how
// near Bumbusik standing in her way turns her back. From her middle to Bumbusik's: run into (`meet`), pressed against
// (`press`); `over`: higher than any hop. The bouquet flies from `arms` [ahead of her, up] to `head` [behind Bumbusik's middle, its lowest
// row over her feet], `landS`, up to `top`, its middle `sits` over that row; `gaspFps`, from `gaspFrom` round and round.
export const FLORIST = {
    rim: 71, handMs: 250, fussMs: 2600, shake: [14, 22], clear: 50, stands: 50, meet: { front: 44, back: 22 }, press: { front: 36, back: 18 }, over: 90,
    arms: [17, 44], head: [21, 27], landS: 0.75, top: 88, sits: 26, gaspFps: 10, gaspFrom: 4, petals: [0xe882aa, 0xfaf0e1, 0xf07828],
};

// The Sports Bar's waitress, deck 11 (src/world/barwaitress.js): px of her walk a frame; frames a second of her hands at the crate and the counter, of her look
// back and the mugs' wobble, of her kick; from how near Bumbusik standing in her way turns her back, and after how long. The kick: where the tangerine is under
// her foot ahead of her middle (px, with the mugs and without), the frame her foot is on it and the one it goes at, how it goes (px/s along and up), how
// long she lets it be after. Behind the counter (src/world/sportsbar.js): her middle from the room's forward end and how much higher than the floor she stands
// (px), her pictures' ms, how many she rests between two wipes.
export const BARWAITRESS = {
    stride: 3, handsFps: 9, lookFps: 11, kickFps: 11, stands: 40, waitMs: [700, 1300],
    foot: { mugs: 10, free: 12 }, trap: 4, kickAt: 12, kickV: [190, -70], letBe: 1500, clinkAt: 2,
    behind: { at: 136, up: 4, frameMs: 110, rest: 14 },
};

// The salon's man under the hood dryer, deck 11 (src/world/sneezer.js), ms but where said: asleep `sleepMs`, his "Ah..." `ahMs` before the sneeze and his "Ah... ah..."
// `ah2Ms`, "ACHOO!" over him for `shoutMs`; `out`: his frames as he is flung forward and sinks back, each until its ms; a fresh slice from `freshAt`, `freshMs` a
// frame. The slices: from `from` (px from his middle, px up), at `v` (px a second along, up), `gravity`; on the floor until `lieMs`; off her back with `bounce` of
// their speed; on her eyes in `onMs`, `eye` px from her head's middle. `word`: where his words come from. `body`: what of him a tangerine bounces off, [from, to
// px from his middle, over, under px up], and how it goes off again, `fruit`.
export const SNEEZER = {
    sleepMs: 1500, breathMs: 160, ahMs: 1100, ah2Ms: 600, shoutMs: 800, out: [[60, 17], [200, 18], [420, 19], [520, 20], [620, 21], [740, 22], [860, 23]],
    freshAt: 2400, freshMs: 100, from: [-20, 51], v: [[-129, 70], [-87, 95]], gravity: 300, lieMs: 3200, bounce: 0.3, onMs: 70, eye: [1, -0.6], word: [-3, 76],
    body: [[-32, -14, 2, 24], [-20, 14, 14, 54]], fruit: [70, 90],
};

// The Great Outdoors' reader, deck 11 (src/world/reader11.js): ms of her reading before each stretch, and how many rounds of it she stands for; px from her
// picture's middle back to her body's and to her chair's; how far a hop and a step are from her (`reach`); from which frame of `tab` she is in the way; how near a
// load keeps her down, Bumbusik standing there too (`stands`); how near the dash's shout reaches her, and how far before her it is seen going by (`by`); a tangerine
// `catchLow` px or more over the floor goes into her hands in `flyMs`, `arc` px up on the way. `slide`: the chair's place by the frame of `tab`; `fruit`: the
// tangerine's middle by the frame, px from her middle and over the floor (both measured: assets/source/people/reader11-raw/to_sheet.py).
export const READER11 = {
    readMs: 3500, stretches: 3, middle: 6, chair: 2, reach: 6, upFrom: 22, load: 110, stands: 44, hears: 96, by: 12, catchLow: 10, flyMs: 170, arc: 8,
    slide: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -4, -11, -16, -17, -17, -17, -17, -17, -17, -17, -17, -17, -17, -17, -17, -17],
    fruit: { catch: [[-25, 68], [-24, 73], [-10, 74], [6, 62], [7, 50], [2, 41], [-2, 36], [-2, 36]],
             bite: [[-2, 36], [-2, 36], [-3, 38], [-4, 39], [-7, 41], [-6, 40], [-5, 38], [-2, 37], [-2, 36]] },
};

// The atrium walk's carpet fitter and his bulge (deck 7's play-test, 4; src/world/fitter.js). His jump: `beside` px from it he
// gathers, then `airMs` up `up` px; never with Bumbusik within `clear` px of it. The bulge `high` px, `half` px to each side; its
// ripple `ripple` px high at `run` px/s, then `trembleMs` before it pops; `atHer` how often it makes for her, else `near` px or
// more from where it was; rising `popMs`, under her within `under` px, run into within `meet`.
export const FITTER = {
    cell: [64, 32], line: 28, frames: { 'fitter-bulge': 14, 'fitter-ripple': 5 },
    beside: 30, gatherMs: 417, airMs: 460, up: 18, clear: 44, scratchFps: 8,
    high: 11, half: 19, ripple: 3, run: 260, trembleMs: 400, atHer: 0.5, near: 80, popMs: 220, under: 18, meet: 14,
};

// The Arcade's girl boxing in a VR headset (deck 7's play-test, 7; src/world/vrgirl.js), as in the approved preview
// (docs/part-11-round-3/deck7/pt7_vr.py). `step`: px her planted foot has gone back by each frame of her walk, and by its end;
// `push`: the same in her flurry's frames; she is moved on by as much. `flurry`: its frames and their ms; `out`: where a fist is
// out, 1 ahead, -1 behind. `reach`, `back`: px from her middle a punch meets Bumbusik's; `fistUp`: px up her
// feet clear the fists; `body`: bumped into; `over`: px up her feet clear the girl.
const VR = px => px * 0.68;
export const VRGIRL = {
    walkFps: 18, rounds: 3, turnMs: 60, step: [0, 2, 5, 8, 10, 13, 16, 19, 22, 26, 30, 33, 37].map(VR),
    push: [0, 0, 0, 1, 5, 6, 7, 8, 8, 9, 10, 10, 10, 10, 10.5, 12.5, 13].map(VR),
    flurry: [[1, 80], [2, 110], [3, 90], [4, 70], [5, 60], [6, 60], [7, 90], [8, 110], [9, 90], [10, 90], [11, 130], [12, 90], [13, 90], [14, 80], [15, 80], [16, 60]],
    out: { 2: 1, 3: 1, 8: 1, 9: 1, 11: -1, 12: -1, 13: -1 }, reach: 37, back: 31, fistUp: 28, body: 13, over: 42,
    puffMs: 2200, afterMs: 900, punchMs: 350, jabMs: 300, fistX: 22, punchV: [250, -150], wash: 0.24, wall: 0x1d1f3a,
};

// Entourage's racing drone and vending machine (deck 7's play-test, 3; src/world/entourage.js). The drone: `near` px it flies
// and is heard within; `clear` px either side of a ring it must be in its opening, `gate` (px over the floor, its middle), past
// it in `gateMs`; `pocket` px of course past either ring; `high` its darts' heights (her crawl is always under it), `dive` how
// often one is at her head (`diveH`), `follow` how often it makes for the side of a ring she is on. The machine: cans within
// `canNear` px of her, `waitMs` then `shakeMs` of shudder; `atHer` how often her way; out in `outS`, then `roll` px from `v` px/s
// to a stop (2.1 m in all at most: the user, "narrower"), lying `lieS`.
export const ENTOURAGE = {
    near: 620, clear: 36, gate: [56, 82], gateMs: 280, pocket: 34, high: [42, 96], dive: 0.35, diveH: [44, 58], follow: 0.5,
    flyFps: 9, oopsFps: 10,
    canNear: 430, waitMs: [700, 1500], shakeMs: 600, atHer: 0.65, outS: 0.36, roll: [30, 52], v: 105, lieS: 5,
};

// The aerobics studio's man with the elastic band (deck 11, 11EF; src/world/band.js), as in the approved preview; px from his middle (`x0`), px up from the
// floor. His round: low `lowMs`, hauled up in `liftMs`, held `highMs`, down in `liftMs`. `bar`: its knot on the wall bars; `pull`, `tug`: his fists in each
// frame of those clips, ahead and up; `hip`: his other hand while he eats; `half`: half of her that it meets, `forgive` px of it over her feet or under her
// head let go by; `waist`: hers in each frame of `band-strain`, ahead and up; `far`: how far it stretches with her, going aft, going forward; `land`: where
// she lands, slung back forward of it, aft of him.
export const BAND = {
    lowMs: 1200, liftMs: 550, highMs: 1500,
    bar: [-59, 30], hip: [0, 18], half: 5, forgive: 3, far: [34, -116], land: [-90, 50],
    pull: [[10, 17], [12, 21], [13, 26], [14, 33], [14, 38], [14, 43], [14, 43], [14, 43], [14, 43]],
    tug: [[14, 43], [37, 41], [35, 41], [29, 40], [29, 40], [27, 40], [21, 40], [17, 41]],
    waist: [[5, 28], [6, 27], [5, 26], [10, 25], [5, 24], [5, 23], [7, 23], [4, 23], [5, 23], [6, 23], [7, 23], [6, 23]],
    light: 0x5ed6a0, dark: 0x1e7868, grip: 0x3c3c48,
};

// The gym's man with the barbell (deck 11, 11EK; src/world/barbell.js), as in the approved preview: ms of his round (`low` on the floor, `up`, `down` ms of each
// picture of the lift; `holds` pictures of `holdMs` over his head; `rest` on the floor after she is down; `snatchMs`, `hoistMs` a picture at her cry, with her on it;
// `shiftMs`, `biteMs` his hands' moves and his eating). `plate`: a plate's middle from his, its width, its height; `reach`: how near his middle she has it in her hands;
// `forgive` px; `over`: from this height on it is over her head; `kickAt`: from this height on she hangs; `grip`: where she hangs from his middle; `take`: how near a tangerine is his;
// `hand`: the fruit's middle in each picture of his eating, px in his picture.
export const BARBELL = {
    low: 1300, up: [0, 80, 80, 100, 260, 100, 120, 60, 60], down: [0, 80, 90, 110, 200, 200, 0, 80, 80], holds: 16, holdMs: 110, rest: 1500,
    snatchMs: 40, hoistMs: 80, shiftMs: 80, biteMs: 120,
    plate: [44, 14, 22], reach: 42, forgive: 6, over: 70, kickAt: 72, grip: 27, take: 16,
    hand: [[86, 53], [65, 47], [57, 46], [56, 44], [56, 43], [57, 45], [65, 48], [84, 53]],
};

// Los Lobos' bartender and his blender (deck 12, 12AT; the user, 2026-12-18; src/world/blender.js), as in the approved preview (docs/part-11-round-3/deck12/
// blender_preview.py). Px from the room's left edge: `dx` his canvas' left, `mid` the middle of the floor the drink comes down on, `zone` its ends, `pinata` where
// the pinata's crawl begins; `jug` the blender's and `palm` his hand's place on his canvas. `hit`: the pictures of the burst and the fall it wets her in;
// `splat`: those the floor and his head are struck in; `air`: the toss's pictures with the bottle in the air; `down` px he goes under the counter. `crawlMs`:
// longer under the pinata than at a run. `room`: its ends, where his own clock runs, its first round `firstMs` after she is in. `hears`: how near her cry startles him; `catch`: a tangerine's reach to him, px either side, from and to px over the floor.
export const BLENDER = {
    dx: 16, mid: 72, zone: [22, 122], pinata: 146, jug: 76, palm: [67, 64],
    tossMs: 72, restMs: 500, air: [3, 12], pressMs: 62, judderMs: 480, shakeMs: 50, burst: 7, burstMs: 62, fallMs: 76, greenMs: 1100, reachMs: 160,
    sinkMs: 360, underMs: 500, down: 36, hit: [10, 14], splat: [13, 16], crawlMs: 260,
    coolMs: 2500, periodMs: 6000, firstMs: 3000, room: [4, 280], nearK: 0.6, hears: 150,
    fumble: [60, 90, 90, 90, 90, 90, 90, 500, 160, 110, 110, 110],
    catch: [26, 26, 104], arc: 14, catchMs: 360, lookMs: 200, squeezeMs: 110, fullMs: 300, nodMs: 830, nodStepMs: 240,
};

export const CORK = {
    clips: [['cork-fetch', 12], ['cork-shake', 10], ['cork-pop', 12], ['cork-away', 10]],
    leave: ['cork-pop', 4], mouth: [18.5, 43.5],
    fly: { '-1': 0.35, '1': 0.22 }, meetPx: 40, bounceS: 0.2, bouncePx: 8, bounceUp: 6, tumbleMs: 40,
    coolMs: 2500, periodMs: 6000, nearK: 0.6,
};

// The wedding party's walk into the chapel (src/world/wedding.js; the user, 2026-12-17). `takeMs`, `cheerMs`: a frame of the planner's reach and of the couple's cheer; `giveMs` the tray across;
// `beatMs` from the cheer's start to the camera's going; `guestMs` between one guest's setting off and the next; `plannerMs` hers; `turnMs` she faces us as she turns round. `speed` px/s for all,
// `guestStep`, `pairStep`, `carryStep` how far each walk's planted foot goes back a frame, px (`walkFps` the people's sheet's own); `doorAhead` how far from the far door it opens for the first guest.
// At the chapel: `turnAt` where they turn in, from the door's middle; `opening` the door's own, past its leaf; `brideAt`, `groomAt` where the two stand in their picture arm in arm, from its middle;
// `backMs` their back to us, `inMs` the step in, `inUp` px up, `inside` how far on they go out of sight; `afterHerMs` the groom after his bride. `aside`, `asideMs`: the PRIVATE EVENT stand shoved along the wall by the door. `stands`: how wide the planner stands in her way, px.
export const WEDDING = {
    takeMs: 70, giveMs: 260, cheerMs: 75, beatMs: 250, guestMs: 280, plannerMs: 2150, turnMs: 110,
    speed: 80, guestStep: 5.7, pairStep: 5.2, carryStep: 4.2, walkFps: 8, doorAhead: 70,
    turnAt: 2, opening: [-7, 11], brideAt: 7, groomAt: -12, backMs: 110, inMs: 200, inUp: 2, inside: 34, afterHerMs: 420,
    aside: 28, asideMs: 260, stands: 42,
};

// Deck 12's shuffleboard (src/world/shuffle.js; 54, the user, 2026-12-17). `aimMs`: each one's still moment before the push, the lane safe; `man`, `lady`: a frame of the push, ms, how far ahead of their middle the cue's
// head is in each (hers in shuffle.json), how long their disc slides, s; `holdMs`, `backMs`: the lunge held, a frame of coming up again. `touch`: from the cue's head to a disc's middle; `apart`: a tangerine against it,
// middle to middle; `past`: px behind the far player, where it rolls to once knocked; `live`: px/s, from which a disc trips her within `reach` px; `near`: px, they play with her that near.
export const SHUFFLE = {
    aimMs: 1300, man: { ms: 85, head: [28, 29, 30, 32, 33], slideS: 1.45 }, lady: { ms: 75, slideS: 1.25 }, holdMs: 350, backMs: 90,
    touch: 5, apart: 10, past: 28, live: 25, reach: 10, near: 900,
};

// The ceremony in the Chapel (src/world/ceremony.js; 12V, the user, 2026-12-17), its clock the storyboard's (docs/part-11-round-3/deck12/ceremony_board.py), s. `at`: who stands where, px from the
// room's left; `apart` either of the couple from their middle; `cake` on the side table, px up. `kiss`, `toss`: each clip's frames and how long each is held; the kiss till `throwAt` (she is free all through);
// the bouquet leaves the bride's hands at `releaseAt` in her clip. `legs`: its flight, from, to (px, px up), its top, s: to the girl in mint, to the young man, to the old one. `reach`: how near the bouquet
// is to be, beside her middle and over her feet (her hands are 70 px over them in her catching picture), and how far off the floor she is; `topUp`: no higher, her feet, with it in her hands. `catchLow`: how high her feet are drawn in her catching picture. `lead`: the picture shifted aft, so that the whole
// room is in it (20 px of it the camera's own slack). `laughS`: the old man has it, they laugh; `back` his toss to the bride; `againS` later she throws again; `inS`: before her throw as Bumbusik comes back in, the kiss seen.
export const CEREMONY = {
    at: { planner: 28, old: 92, young: 118, mint: 146, couple: 202, hat: 259 }, apart: 11, cake: { x: 291, up: 25 },
    kissAt: 0.6, kiss: [[0, 0.09], [1, 0.09], [2, 0.09], [3, 0.09], [4, 1.35], [6, 0.09], [7, 0.09], [8, 0.09]],
    throwAt: 2.95, toss: [[0, 0.07], [1, 0.07], [2, 0.07], [3, 0.07], [4, 0.07], [5, 0.12], [6, 0.09], [7, 0.25], [8, 0.07], [9, 0.07], [10, 0.07], [11, 0.07], [12, 0.07], [13, 0.07], [14, 0.08], [15, 0.08], [16, 0.08], [17, 0.08], [18, 0.08], [19, 0.08]],
    releaseAt: 10, turnS: 0.11,
    legs: [{ from: [204, 74], to: [150, 72], top: 108, s: 1.5 }, { from: [150, 72], to: [122, 72], top: 106, s: 1.4 }, { from: [122, 72], to: [101, 46], top: 104, s: 1.3 }],
    reach: { air: 14, x: 18, low: 28, high: 82, hands: 70, snap: 16 }, topUp: 38, catchLow: 7,
    hearts: [-14, 10, -3, 16, -18, 4], idleMs: 160, joyMs: 85, holdMs: 500, lead: 42, laughS: 1.5, back: { from: [107, 50], to: [203, 34], top: 106, s: 1.35 }, againS: 0.35, inS: 1.2,
};
