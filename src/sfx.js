// Synthesised sound (§7.1): every effect and the ambience are made here in code, no audio files.
//
//   sfx.door()                 an effect, heard at her ears
//   sfx.at(x, y).door()        the same from a place in the world: fainter with distance (a deck up
//                              or down counts for more than the same way along), a little to its
//                              side, silent out of earshot, and silent from any deck but the one her
//                              ears are on (the user, 2026-11-28). For anything on a clock of its own.
//   sfx.hold('whirr')          an effect held for as long as something runs (a motor while a key is
//                              held): returns `{ stop() }`, which fades it out; `sfx.at(x, y).hold(...)` too
//   sfx.listen(x, y, deckOf, route)  where her ears are (the ship scene, each frame), a place's deck by its y, and her
//                              route: a sound out on the promenade's route is not heard inside the deck beside it, nor
//                              one from inside out there (the user's D11, 2026-12-02); `sfx.at(x, y, route)` names a
//                              sound's route, else it is the route of whoever is updated as it plays (`sfx.speaker`);
//                              `between(pos)`: what stands between a placed sound and her, the world's to say
//                              (src/world/soundscape.js): one shut door or wall, and it is muffled (`SOUND.muffle`: lower
//                              and dull); more, and it is not heard (the user, 2026-12-09)
//   sfx.ambience({ sea, ... }) how loud each layer of the ambience should be now (0 to 1)
//   sfx.toggle()               mute on and off (M in the game), remembered in the browser
//
// Sound is on with SOUND.on (src/config.js); `?sound=off` in the URL silences it for a session,
// (A bare `?sound` turned it on while SOUND.on was false: gone, 2026-11-24.) The context starts on the first key or click.
// What was played is counted in `sfx.counts` and listed in `sfx.log` whether it was heard or not
// (the playtests read them). `tools/soundboard.html` plays every one of them by a button;
// `python tools/check_sound.py` renders them all and measures them.

import { SOUND } from './config.js';

const params = new URLSearchParams(location.search);
const KEY = 'bumbusik-sound';
const enabled = SOUND.on && params.get('sound') !== 'off';
let muted = localStorage.getItem(KEY) === 'off';
let live = null;        // the page's context and its chain
let off = null;         // an offline one, while a tool renders
let cur = null;         // the effect being built: its context, where it goes, when it starts
let nextPos = null;
const ear = { x: 0, y: 0, set: false, deck: null, deckOf: null, route: null, between: null };
// (Whose route the sounds asked for now are from: the world sets it round each person's and each mover's update.)
let speaking = null;
// (The outside route, world.js's `OUTSIDE`: the promenade, the boat walkway, the balconies. Every other is inside.)
const outdoors = route => route === 'promenade';
const lastAt = {};
const log = [], counts = {};
// (What was played, not only asked for: out of earshot or on another deck it is asked and not played; for the tests.)
const played = [];
let playedN = 0;        // (how many were played since the page opened: `played` keeps only the last 300)
let muffledN = 0;       // (how many of them muffled, from behind a shut door or a wall)
const GAP = 0.03;       // the same effect twice within this many seconds is one

// Effects -> fx \
//                 master -> a compressor (several loud things at once never clip) -> out
// Ambience -> amb /
function chain(ctx, offline = false) {
    const master = ctx.createGain();
    master.gain.value = muted && !offline ? 0 : SOUND.volume;
    const squash = ctx.createDynamicsCompressor();
    squash.threshold.value = -10;
    squash.knee.value = 8;
    squash.ratio.value = 4;
    squash.attack.value = 0.003;
    squash.release.value = 0.2;
    master.connect(squash).connect(ctx.destination);
    const fx = ctx.createGain();
    fx.gain.value = SOUND.effects;
    fx.connect(master);
    const amb = ctx.createGain();
    amb.gain.value = SOUND.ambience;
    amb.connect(master);
    const n = ctx.sampleRate * 2, noise = ctx.createBuffer(1, n, ctx.sampleRate), d = noise.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    return { ctx, master, fx, amb, noise, layers: null, offline };
}

// (Held still while the game is paused: `sfx.freeze`; a key pressed in the pause screen does not wake it.)
let frozen = false;
function audio() {
    if (off) return off;
    if (!enabled) return null;
    if (!live) {
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return null;
        live = chain(new Ctx());
    }
    // Not started yet (no key pressed), or put to sleep by the browser: nothing is queued up to
    // burst out later.
    if (live.ctx.state !== 'running') {
        if (!frozen) live.ctx.resume?.().catch(() => {});
        return null;
    }
    return live;
}
for (const e of ['keydown', 'pointerdown']) window.addEventListener(e, () => audio(), { passive: true });

// Recorded sounds (the first: the choir behind deck 8's door, src/world/choir.js; every other sound is made here): each
// fetched and decoded once, the first time it is asked for with the sound running.
const recordings = {};
const looping = new Set();
function recording(url) {
    const r = (recordings[url] ??= { buf: null, wait: null });
    const a = audio();
    if (a && !a.offline && !r.buf && !r.wait) {
        r.wait = fetch(url).then(x => x.arrayBuffer()).then(b => a.ctx.decodeAudioData(b))
            .then(buf => (r.buf = buf), () => { r.wait = null; return null; });
    }
    return r;
}

// Washie's song, from the user's own recording of how he sang it (assets/source/sound/washie/): the one effect below that is not made here.
export const WASHIE_TAKES = Object.fromEntries(['alone', 'duet', 'loud', 'head'].map(how => [how, new URL(`../assets/sound/washie-${how}.mp3`, import.meta.url).href]));

// (`held`: its voices are made `HOLD` s long and kept, for `stop()` to fade out and end: a handle is returned.)
const HOLD = 30;
const NONE = { stop() {} };
function play(name, args, held = false) {
    const pos = nextPos;
    nextPos = null;
    counts[name] = (counts[name] || 0) + 1;
    log.push(name);
    if (log.length > 300) log.shift();
    const a = audio();
    if (!a || (muted && !a.offline)) return held ? NONE : undefined;
    const now = a.ctx.currentTime;
    let dest = a.fx;
    if (!a.offline) {
        // (Out of earshot first: a far one must not take the turn of a near one in the same moment.)
        let level = 1, dx = 0, muffled = false;
        if (pos && ear.set) {
            // (What stands between it and her: `walls`, the shut doors across the deck and the walls of a room, one
            // muffling it and two silencing it; `across`: heard from another deck all the same, the shaft's grilles
            // over deck 8. `free`: a sound nothing stands before, a gull somewhere off the ship.)
            const way = ear.between && !pos.free ? ear.between(pos) : null;
            if (way && way.walls >= 2) return held ? NONE : undefined;
            muffled = !!way && way.walls === 1;
            // (Only from the deck her ears are on: the people and things of the decks over and under her are not heard
            // through the floor, the user, 2026-11-28. A place of no deck, the funnel's top, by distance alone.)
            const deck = ear.deck !== null ? ear.deckOf(pos.y) : null;
            if (deck !== null && deck !== ear.deck && !way?.across) return held ? NONE : undefined;
            // (Nor through the ship's side: the promenade and the deck inside it share their floor; the user's D11, 2026-12-02,
            // "When on the promenade, I hear the sounds from the inside of the deck 6. This cannot happen. Vice versa as well.")
            if (pos.route && ear.route && outdoors(pos.route) !== outdoors(ear.route)) return held ? NONE : undefined;
            dx = pos.x - ear.x;
            const d = Math.hypot(dx, (pos.y - ear.y) * SOUND.deckWeight);
            level = d <= SOUND.near ? 1 : 1 - (d - SOUND.near) / (SOUND.far - SOUND.near);
            if (level <= 0.03) return held ? NONE : undefined;
        }
        if (!held && now - (lastAt[name] ?? -1) < GAP) return;
        lastAt[name] = now;
        played.push(name);
        playedN++;
        if (played.length > 300) played.shift();
        if (muffled) muffledN++;
        if (pos && ear.set) {
            const g = a.ctx.createGain();
            g.gain.value = level * level * (muffled ? SOUND.muffle.level : 1);
            // (Muffled: through a low-pass, flat up to its corner. Web Audio's Q of a low-pass is its peak in dB.)
            let out = g;
            if (muffled) {
                out = a.ctx.createBiquadFilter();
                out.type = 'lowpass';
                out.frequency.value = SOUND.muffle.cutoff;
                out.Q.value = -3;
                g.connect(out);
            }
            if (a.ctx.createStereoPanner) {
                const pan = a.ctx.createStereoPanner();
                pan.pan.value = Math.max(-0.7, Math.min(0.7, dx / 420));
                out.connect(pan).connect(a.fx);
            } else out.connect(a.fx);
            dest = g;
        }
    }
    let hold = null;
    if (held) {
        hold = a.ctx.createGain();
        hold.connect(dest);
        dest = hold;
    }
    const sources = [];
    cur = { c: a.ctx, a, dest, t: now + 0.005, sources };
    try {
        SOUNDS[name](...(held ? [HOLD, ...args] : args));
    } finally {
        cur = null;
    }
    if (!held) return;
    let done = false;
    return {
        stop(fade = 0.12) {
            if (done) return;
            done = true;
            const t = a.ctx.currentTime;
            hold.gain.setTargetAtTime(0, t, fade / 4);
            for (const src of sources) try { src.stop(t + fade + 0.05); } catch { /* already over */ }
        },
    };
}

// --- The voices every effect is made of -------------------------------------------------------------

// A value over an effect's length: a number, [from, to], or [[part of the length, value], ...].
function ramp(param, t0, dur, spec) {
    if (typeof spec === 'number') return void param.setValueAtTime(spec, t0);
    if (typeof spec[0] === 'number') spec = [[0, spec[0]], [1, spec[1]]];
    param.setValueAtTime(spec[0][1], t0);
    for (const [k, v] of spec.slice(1)) param.exponentialRampToValueAtTime(Math.max(v, 0.001), t0 + k * dur);
}

// Its loudness over its length: up in `attack`, then dying away to its end; with `release`, held
// until that long before the end; or a drawn `shape` (values 0 to 1, ending in 0).
function shaped(g, t0, dur, o) {
    const vol = o.vol ?? 0.1;
    // (Silent until its first value: a gain is 1 until then, and a source started a sample early by the rounding of a time
    // late in an effect let one sample of it through at full scale, a click: Bliss's 10 s disco groove, 2026-12-02.)
    g.gain.value = 0;
    if (o.shape) {
        g.gain.setValueAtTime(0, t0);
        g.gain.setValueCurveAtTime(Float32Array.from(o.shape, v => v * vol), t0 + 0.001, dur);
        return;
    }
    const attack = Math.min(o.attack ?? 0.004, dur * 0.5);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(vol, t0 + attack);
    if (o.release != null) g.gain.setValueAtTime(vol, t0 + Math.max(attack, dur - o.release));
    // (Down to a fiftieth by the end, then cut: dying away to nothing, most of its length was unheard.)
    g.gain.exponentialRampToValueAtTime(vol / 50, t0 + dur - 0.008);
    g.gain.linearRampToValueAtTime(0, t0 + dur);
}

// source -> (a low-pass `lp`) -> (a tremolo `trem`: [times a second, depth]) -> its loudness -> out
const DRIVES = {};
function driveCurve(k) {
    if (!DRIVES[k]) {
        const n = 1024, a = new Float32Array(n);
        for (let i = 0; i < n; i++) { const x = i * 2 / (n - 1) - 1; a[i] = (1 + k) * x / (1 + k * Math.abs(x)); }
        DRIVES[k] = a;
    }
    return DRIVES[k];
}

function finish(node, t0, dur, o) {
    const c = cur.c;
    let last = node;
    // `drive`: an overdriven amp, the note clipped softly (only the guitarist's solo).
    if (o.drive) {
        const w = c.createWaveShaper();
        w.curve = driveCurve(o.drive);
        w.oversample = '2x';
        last.connect(w);
        last = w;
    }
    if (o.lp) {
        const f = c.createBiquadFilter();
        f.type = 'lowpass';
        f.Q.value = o.lq ?? 0.7;
        ramp(f.frequency, t0, dur, o.lp);
        last.connect(f);
        last = f;
    }
    if (o.trem) {
        const g = c.createGain(), l = c.createOscillator(), d = c.createGain();
        g.gain.value = 1 - o.trem[1] / 2;
        l.frequency.value = o.trem[0];
        d.gain.value = o.trem[1] / 2;
        l.connect(d).connect(g.gain);
        l.start(t0);
        l.stop(t0 + dur + 0.05);
        cur.sources.push(l);
        last.connect(g);
        last = g;
    }
    const g = c.createGain();
    shaped(g, t0, dur, o);
    last.connect(g);
    g.connect(cur.dest);
}

// A note. `to`: it slides there; `path`: its pitch over its length; `vib`: [times a second, Hz];
// `t`: seconds after the effect's start.
function tone(freq, dur, o = {}) {
    const c = cur.c, t0 = cur.t + (o.t ?? 0);
    const osc = c.createOscillator();
    osc.type = o.type ?? 'triangle';
    ramp(osc.frequency, t0, dur, o.path ?? (o.to ? [freq, o.to] : freq));
    if (o.vib) {
        const l = c.createOscillator(), d = c.createGain();
        l.frequency.value = o.vib[0];
        d.gain.value = o.vib[1];
        l.connect(d).connect(osc.frequency);
        l.start(t0);
        l.stop(t0 + dur + 0.05);
        cur.sources.push(l);
    }
    finish(osc, t0, dur, o);
    osc.start(t0);
    osc.stop(t0 + dur + 0.04);
    cur.sources.push(osc);
}

// Noise through one filter: `lo` (low-pass), `band` or `hp` (high-pass), each a value over its
// length as above; `q` the filter's sharpness.
function noise(dur, o = {}) {
    const c = cur.c, t0 = cur.t + (o.t ?? 0);
    const src = c.createBufferSource();
    src.buffer = cur.a.noise;
    src.loop = true;
    const f = c.createBiquadFilter();
    f.type = o.band ? 'bandpass' : o.hp ? 'highpass' : 'lowpass';
    f.Q.value = o.q ?? 0.8;
    ramp(f.frequency, t0, dur, o.band ?? o.hp ?? o.lo ?? 1800);
    src.connect(f);
    finish(f, t0, dur, { ...o, lp: null });
    src.start(t0, Math.random() * 1.5);
    src.stop(t0 + dur + 0.04);
    cur.sources.push(src);
}

const r = (a, b) => a + Math.random() * (b - a);
const hz = m => 440 * 2 ** ((m - 69) / 12);         // a MIDI note's pitch
// The stall's four hummed phrases (`stallHum`): [MIDI note, beats], a beat STALL_BEAT s; src/world/soundscape.js draws a
// note over the stall as each starts.
export const STALL_BEAT = 0.22;
export const STALL_TUNES = [
    [[67, 1], [69, 1], [71, 2], [67, 3]],
    [[72, 1.5], [71, 0.5], [69, 1], [67, 1], [69, 3]],
    [[64, 1], [67, 1], [69, 2], [67, 3]],
    [[71, 1], [72, 1], [74, 1.5], [72, 0.5], [71, 3]],
];

// Magnum's pianist's music (the user, 2026-12-05: "Make mild piano music in the background"): four phrases of a gentle
// lounge tune, played one after another while she is near (src/world/soundscape.js, `PIANO`); each two chords of four
// beats, a beat PIANO_BEAT s: [bass, [chord], ...] and the right hand's [MIDI note, beats].
export const PIANO_BEAT = 0.55;
export const PIANO_TUNES = [
    { chords: [[48, [52, 55, 59]], [45, [48, 52, 55]]], tune: [[76, 1.5], [74, 0.5], [72, 2], [69, 1], [71, 1], [72, 2]] },
    { chords: [[50, [53, 57, 60]], [43, [53, 59, 62]]], tune: [[74, 1], [77, 1], [76, 1], [74, 1], [72, 1.5], [71, 0.5], [67, 2]] },
    { chords: [[52, [55, 59, 62]], [45, [55, 61, 64]]], tune: [[71, 1.5], [72, 0.5], [74, 2], [73, 1], [76, 1], [74, 2]] },
    { chords: [[50, [53, 57, 60]], [43, [53, 59, 62]]], tune: [[77, 1], [76, 1], [74, 1], [72, 1], [71, 2], [72, 2]] },
];
// What she plays at the Spinnaker's piano, each time the next of these, round and round (the user, 2026-12-15; `piano()` in src/world/bow.js):
// `beat` s, the right hand's [MIDI note, beats], the left hand's chords [the beat it starts on, its bass note, [the chord], how
// many beats, the chord every so many]. The Outlander theme is the old Scottish Skye Boat Song; Feliz Navidad is Jose Feliciano's
// (its chorus once, its rhythm read off a score of it); Завтра is Surface Tension's, the lead guitar's line after the chorus, read out of
// the user's recording (its notes, its chords; a tenth quicker).
export const SPINNAKER_SONGS = [
    { name: 'Jingle Bells', beat: 0.27,
      tune: [[76, 1], [76, 1], [76, 2], [76, 1], [76, 1], [76, 2], [76, 1], [79, 1], [72, 1.5], [74, 0.5], [76, 4],
             [77, 1], [77, 1], [77, 1.5], [77, 0.5], [77, 1], [76, 1], [76, 1], [76, 0.5], [76, 0.5], [79, 1], [79, 1], [77, 1], [74, 1], [72, 4]],
      left: [[0, 48, [55, 60, 64], 4, 2], [4, 48, [55, 60, 64], 4, 2], [8, 48, [55, 60, 64], 4, 2], [12, 48, [55, 60, 64], 4, 2],
             [16, 53, [57, 60, 65], 4, 2], [20, 48, [55, 60, 64], 4, 2], [24, 43, [55, 59, 65], 4, 2], [28, 48, [55, 60, 64], 4, 2]] },
    { name: 'Feliz Navidad', beat: 0.37,
      tune: [[67, 0.5], [72, 1], [71, 0.5], [72, 0.5], [69, 5.5], [69, 0.5], [74, 1], [72, 0.5], [69, 0.5], [67, 5.5], [67, 0.5], [72, 1], [71, 0.5], [72, 0.5], [69, 1.5], [65, 0.5], [69, 1], [69, 1], [67, 0.5], [67, 0.5], [69, 0.5], [67, 0.5], [65, 1], [65, 1], [64, 3]],
      left: [[2.5, 53, [57, 60, 65], 4, 1], [6.5, 43, [55, 59, 62], 4, 1], [10.5, 48, [55, 60, 64], 4, 1], [14.5, 48, [55, 60, 64], 4, 1],
             [18.5, 53, [57, 60, 65], 4, 1], [22.5, 43, [55, 59, 62], 4, 1], [26.5, 48, [55, 60, 64], 3, 1]] },
    { name: 'Outlander', beat: 0.19,
      tune: [[69, 3], [71, 1], [69, 2], [74, 4], [74, 2], [76, 3], [78, 1], [76, 2], [81, 6], [78, 3], [76, 1], [78, 2], [71, 4], [73, 2], [74, 6]],
      left: [[0, 50, [57, 62, 66], 6, 3], [6, 50, [57, 62, 66], 6, 3], [12, 45, [57, 61, 64], 6, 3], [18, 45, [57, 61, 64], 6, 3],
             [24, 50, [57, 62, 66], 6, 3], [30, 43, [55, 59, 62], 4, 2], [34, 45, [57, 61, 64], 2, 2], [36, 50, [57, 62, 66], 6, 3]] },
    { name: 'Завтра', beat: 0.6,
      tune: [[72, 1.5], [74, 0.75], [76, 0.75], [77, 1], [72, 1.75], [69, 0.25], [79, 0.75], [77, 0.75], [76, 0.5], [71, 2], [79, 0.75], [77, 0.75], [76, 0.5],
             [69, 2], [79, 0.75], [77, 0.75], [76, 0.5], [69, 2], [71, 2], [72, 2.5]],
      left: [[0, 53, [57, 60, 65], 4, 1], [4, 48, [55, 60, 64], 4, 1], [8, 43, [55, 59, 62], 4, 1], [12, 45, [57, 60, 64], 4, 1],
             [16, 53, [57, 60, 65], 4, 1], [20, 48, [55, 60, 64], 2.5, 1]] },
];
// A piano's string struck: the note, its octave and twelfth dying sooner, a soft felt knock, the top rolled off.
function pianoNote(m, dur, vol, t = 0) {
    const f = hz(m);
    tone(f, dur, { type: 'sine', vol, t, attack: 0.004, lp: 2600 });
    tone(f * 2, dur * 0.55, { type: 'sine', vol: vol * 0.32, t, attack: 0.004 });
    tone(f * 3, dur * 0.3, { type: 'triangle', vol: vol * 0.1, t, attack: 0.004, lp: 3000 });
    noise(0.012, { band: 1800, q: 0.9, vol: vol * 0.25, t });
}

// A struck bell or glass: a note with its overtones, the high ones dying first.
function bell(f, dur, vol, t = 0, ratios = [1, 2.76, 5.4, 8.93]) {
    ratios.forEach((k, i) => tone(f * k, dur / (1 + i * 0.7), { type: 'sine', vol: vol / (1 + i * 1.3), t }));
}
// Struck metal: overtones that are not in tune with each other, and the knock itself.
function clank(f, dur, vol, t = 0) {
    [1, 1.47, 2.09, 2.56, 3.39].forEach((k, i) => tone(f * k, dur / (1 + i * 0.4), { type: i ? 'triangle' : 'square', vol: vol / (1.6 + i), t, lp: 3200 }));
    noise(0.03, { hp: 2500, vol: vol * 0.7, t });
}
// Something soft and heavy coming down.
function thud(f, dur, vol, t = 0) {
    tone(f, dur, { type: 'sine', to: f * 0.55, vol, t });
}
// Notes one after another.
function run(notes, each, o = {}) {
    notes.forEach((f, i) => tone(f, (o.len ?? 1.6) * each, { ...o, t: (o.t ?? 0) + i * each }));
}
// A person's voice without words: a buzz through a mouth that opens and closes. `path` is its pitch.
function voice(path, dur, vol, t = 0, o = {}) {
    tone(path[0][1], dur, { type: 'sawtooth', path, vol, t, lp: o.lp ?? [[0, 800], [0.35, 1700], [1, 950]], lq: 2.2,
        attack: 0.02, release: dur * 0.35, vib: o.vib ?? [5.5, path[0][1] * 0.012] });
}
// A drawn loudness: `n` points from a function of 0..1, the last one 0.
function shape(n, fn) {
    const a = new Float32Array(n);
    for (let i = 0; i < n - 1; i++) a[i] = Math.max(0, Math.min(1, fn(i / (n - 1), i)));
    return a;
}
// Many hands clapping for `s` seconds, swelling and thinning out.
function applause(s, vol, t = 0) {
    const n = Math.round(s * 300);
    for (const band of [1300, 2100, 3000]) {
        noise(s, { band, q: 1.1, vol, t, shape: shape(n, k => (Math.random() < 0.3 ? r(0.5, 1) : 0.12) * Math.min(1, k * 5) * (1 - k) ** 0.8) });
    }
}
// A bubble rising: a short note that slides up.
function bloop(f, vol, t = 0) {
    tone(f, 0.07, { type: 'sine', to: f * 1.7, vol, t, attack: 0.01 });
}

// --- The effects --------------------------------------------------------------------------------------

const her = {
    jump: () => { tone(360, 0.13, { to: 740, vol: 0.144 }); noise(0.06, { band: 900, vol: 0.072 }); },
    // With a tray in her hands, or Bumbot in her arms: a small careful one.
    hop: () => tone(330, 0.1, { to: 520, vol: 0.104 }),
    // Her feet coming down on: 'carpet' (inside), 'deck' (the open decks' planks), 'metal', 'duct'.
    land: (on = 'carpet') => {
        thud(on === 'deck' ? 150 : 120, 0.09, 0.2);
        if (on === 'deck') noise(0.04, { band: 1400, q: 2, vol: 0.14 });
        else if (on === 'metal') clank(520, 0.12, 0.05);
        else if (on === 'duct') { tone(230, 0.16, { to: 180, vol: 0.12 }); noise(0.08, { band: 500, q: 3, vol: 0.16 }); }
        else noise(0.07, { lo: 480, vol: 0.16 });
    },
    // One footstep on the same, or on a 'stair', or a 'crawl''s shuffle.
    step: (on = 'carpet') => {
        if (on === 'deck') { noise(0.03, { band: 1700, q: 2.5, vol: 0.207 }); tone(170, 0.035, { type: 'sine', vol: 0.092 }); }
        else if (on === 'metal') { tone(r(760, 860), 0.06, { vol: 0.0805 }); noise(0.02, { hp: 3500, vol: 0.069 }); }
        else if (on === 'duct') { tone(r(210, 250), 0.08, { to: 190, vol: 0.115 }); noise(0.05, { band: 500, q: 3, vol: 0.23 }); }
        else if (on === 'stair') { noise(0.04, { lo: 900, vol: 0.161 }); tone(140, 0.03, { type: 'sine', vol: 0.069 }); }
        else if (on === 'crawl') noise(0.09, { lo: 520, vol: 0.115, attack: 0.03 });
        else noise(0.045, { lo: 650, vol: 0.19 });
    },
    // A ladder's rung under her hand.
    rung: () => { tone(r(600, 700), 0.05, { vol: 0.08 }); noise(0.015, { hp: 3000, vol: 0.06 }); },
    // The grip socks taking hold, as a move of theirs begins (a partition, a post): the sole's squeak, then up.
    wallKick: () => { tone(1500, 0.05, { type: 'sine', to: 2100, vol: 0.04 }); noise(0.05, { band: 900, vol: 0.1 }); tone(330, 0.11, { to: 640, vol: 0.1, t: 0.02 }); },
    // The parasol snapping open over her, and folding.
    parasolOpen: () => { noise(0.16, { band: [450, 1500], q: 0.9, vol: 0.2, attack: 0.06 }); thud(210, 0.06, 0.14, 0.14); },
    parasolShut: () => noise(0.1, { band: [1300, 420], q: 0.9, vol: 0.3 }),
    // "Кісюнічка!!!" (D): a bright rising cry, then its four syllables.
    cry: () => {
        tone(620, 0.18, { type: 'sawtooth', to: 1250, vol: 0.09, lp: 3200 });
        [1000, 1250, 1000, 1400].forEach((f, i) => tone(f, 0.09, { type: 'square', vol: 0.06, t: 0.18 + i * 0.07, lp: 3600 }));
    },
    // "Excuse me!" (D with a load in her hands, no dash): three syllables, lower and softer than the cry, the
    // middle one up.
    excuse: () => {
        [[560, 0.08], [820, 0.12], [640, 0.1]].forEach(([f, d], i) => tone(f, d, { type: 'square', to: f * 0.94, vol: 0.05, t: i * 0.1, lp: 2600 }));
    },
    // The lunge with it: a rush of air past her, and its end, a breath out.
    lunge: () => { noise(0.32, { band: [700, 2600], q: 0.8, vol: 0.16, attack: 0.04 }); thud(160, 0.05, 0.1, 0.1); },
    lungeEnd: () => tone(700, 0.16, { to: 400, vol: 0.112 }),
    // A hit taken by the pocket: a soft knock, and the tangerine popping out of it.
    pocket: () => { thud(200, 0.07, 0.16); tone(520, 0.09, { type: 'sine', to: 880, vol: 0.07, t: 0.04 }); noise(0.03, { band: 1800, vol: 0.06, t: 0.04 }); },
    // Her reactions to a hit taken by the pocket (docs/plan-three-uses.md §1.6), each with it: a
    // yelp at a flare's heat, a splutter at water in her face, a gasp at water down her back, a
    // sniff as she rubs her nose after a door.
    yelpHot: () => { tone(900, 0.07, { type: 'square', to: 1700, vol: 0.07, lp: 3600 }); tone(1500, 0.1, { type: 'square', to: 1100, vol: 0.05, t: 0.08, lp: 3200 }); },
    splutter: () => { [0, 0.09, 0.17].forEach((t, i) => noise(0.06, { band: [700 + i * 200, 2400], q: 1.2, vol: 0.12, t })); tone(420, 0.12, { type: 'sawtooth', to: 300, vol: 0.04, t: 0.05, lp: 1400 }); },
    gasp: () => { noise(0.22, { band: [1200, 3800], q: 0.9, vol: 0.1, attack: 0.04 }); tone(700, 0.18, { type: 'sine', to: 1100, vol: 0.05 }); },
    sniff: () => { noise(0.08, { band: [2200, 4200], q: 1.4, vol: 0.09 }); noise(0.1, { band: [2400, 4600], q: 1.4, vol: 0.08, t: 0.12 }); },
    // Her gags' own (§3 1.3, 2026-11-19; played on their clips' frames, `GAGS[...].sounds`):
    // spun round like a top (9a, 12a): a whirl that rises and falls over her turns.
    spin: () => { noise(0.62, { band: [[0, 600], [0.5, 1500], [1, 500]], q: 2, vol: 0.2, attack: 0.05, trem: [7, 0.6] }); tone(480, 0.62, { type: 'sine', path: [[0, 480], [0.5, 1100], [1, 420]], vol: 0.04, vib: [7, 60] }); },
    // Flat on her belly or her back on the floor (9c, 12b, 10c; the balls' and the boat's stiff fall): a slap and the floor.
    bellyFlop: () => { noise(0.05, { band: 1400, q: 0.8, vol: 0.26 }); thud(120, 0.16, 0.26, 0.01); noise(0.12, { lo: 500, vol: 0.12, t: 0.02 }); },
    // Tiptoeing off (23, 24): one tiny step, a soft tick.
    tiptoe: () => { noise(0.035, { band: 2600, q: 2, vol: 0.2 }); tone(r(1250, 1450), 0.04, { type: 'sine', vol: 0.06 }); },
    // Her cough, out of the steam or the soot (17, 19): two short light ones.
    herCough: () => [0, 0.18].forEach((t, i) => { noise(0.08, { band: [1500, 900], q: 1, vol: 0.2 - i * 0.05, t, attack: 0.008 }); voice([[0, 560], [1, 440]], 0.07, 0.035, t); }),
    // Her sneeze, soaked (16, 11a, 11b): a little breath in, then the "choo".
    herSneeze: () => { voice([[0, 520], [1, 680]], 0.14, 0.04, 0, { lp: [[0, 900], [1, 1800]] }); noise(0.16, { hp: [2400, 3800], vol: 0.1, t: 0.18, attack: 0.008 }); voice([[0, 780], [1, 460]], 0.12, 0.05, 0.18); },
    // Her "Brrrr!" at a pool's cold water, without the Gdańsk winter swimmers' badge (the user, 2026-12-03): her voice
    // trilled fast through closed lips and falling, her teeth chattering under it.
    brrr: () => {
        tone(400, 0.75, { type: 'sawtooth', path: [[0, 400], [1, 300]], vol: 0.07, lp: [[0, 1100], [1, 700]], lq: 2.2, attack: 0.02, release: 0.25, trem: [24, 0.8], vib: [24, 8] });
        [0.08, 0.17, 0.26, 0.35, 0.44, 0.53].forEach(t => noise(0.02, { band: 3000, q: 3, vol: 0.08, t }));
    },
    // A fright: her yelp.
    scare: () => { tone(760, 0.11, { type: 'square', to: 1480, vol: 0.08, lp: 3400 }); tone(1480, 0.14, { type: 'square', to: 1000, vol: 0.07, t: 0.11, lp: 3400 }); },
    // Running off after one.
    runOff: () => noise(0.35, { band: [500, 1500], q: 0.8, vol: 0.14, attack: 0.08 }),
    // A long fall out of the picture.
    fall: () => { tone(1300, 0.7, { type: 'sine', to: 280, vol: 0.09, attack: 0.03 }); noise(0.6, { band: [1400, 500], vol: 0.07, attack: 0.1 }); },
    // Into the water, all of her; and a small one (a jet, a paw, stepping out).
    splash: () => {
        noise(0.55, { lo: [2800, 500], vol: 0.3, attack: 0.01 });
        thud(240, 0.28, 0.16);
        for (let i = 0; i < 4; i++) bloop(r(700, 1500), 0.04, 0.16 + i * r(0.05, 0.09));
    },
    splashSmall: () => { noise(0.2, { lo: [2600, 800], vol: 0.182 }); bloop(r(800, 1200), 0.04, 0.06); },
    // A swimming stroke.
    stroke: () => noise(0.22, { lo: [900, 1900], vol: 0.091, attack: 0.08 }),
    // The cabin's shower running for `s` seconds, and a note of the song she hums in it (n = 0, 1, 2...).
    shower: (s = 4) => noise(s, { hp: 2600, vol: 0.036, attack: 0.3, release: 0.4 }),
    hum: (n = 0) => { const f = hz([72, 76, 79, 76, 81, 79, 77, 74][n % 8]); tone(f, 0.42, { type: 'sine', vol: 0.06, attack: 0.05, vib: [5.5, f * 0.012] }); },
    // The cabin's bed under her bounce.
    // The aerobics studio's elastic band: hauled up, stretched along with her, let fly.
    bandPull: () => tone(130, 0.4, { type: 'sawtooth', path: [[0, 120], [1, 190]], vol: 0.05, lp: 700, lq: 3, attack: 0.1, vib: [14, 5] }),
    bandStretch: () => tone(140, 1.2, { type: 'sawtooth', path: [[0, 130], [0.6, 330], [1, 380]], vol: 0.09, lp: 1000, lq: 4, attack: 0.08, vib: [17, 9] }),
    twang: () => { tone(220, 0.5, { type: 'triangle', path: [[0, 420], [0.1, 210], [1, 170]], vol: 0.2, vib: [26, 30] }); noise(0.03, { band: 1500, q: 1.2, vol: 0.14 }); },
    // The gym's barbell: the man heaves at it; it is set down, its plates on the floor.
    heave: () => voice([[0, 130], [0.35, 175], [1, 105]], 0.34, 0.07),
    barDown: () => { clank(230, 0.4, 0.13); clank(310, 0.25, 0.06, 0.03); thud(80, 0.14, 0.3); },
    boing: () => tone(150, 0.3, { type: 'sine', path: [[0, 150], [0.25, 330], [1, 170]], vol: 0.168, vib: [17, 14] }),
    // Leaning into a cart: its wheels turning (one turn; called as it rolls).
    roll: () => { noise(0.12, { lo: 260, vol: 0.28, attack: 0.03 }); tone(r(900, 1100), 0.03, { type: 'sine', vol: 0.03, t: 0.05 }); },
    // Wading through the kids' ball pit: a few of its balls knocking.
    balls: () => { for (let i = 0; i < 5; i++) tone(r(500, 1300), 0.03, { type: 'sine', vol: 0.05, t: r(0, 0.18) }); },
};

const ship = {
    // A door on hinges opening (the latch, the leaf); shutting; one that slides (a lift's leaves, a
    // balcony's glass, the shower's); a steel one (an escape trunk, a wall across a deck).
    door: () => { noise(0.025, { hp: 2600, vol: 0.09 }); thud(150, 0.1, 0.14, 0.03); },
    doorShut: () => { thud(130, 0.1, 0.18); noise(0.02, { hp: 2600, vol: 0.08, t: 0.05 }); },
    doorSlide: () => noise(0.32, { band: [800, 1700], q: 1.2, vol: 0.1, attack: 0.1 }),
    doorHeavy: () => { thud(95, 0.26, 0.24); noise(0.07, { band: 1100, vol: 0.14 }); tone(480, 0.08, { type: 'square', vol: 0.03, lp: 1500, t: 0.02 }); },
    // One that flies open by itself, with a bang.
    doorBang: () => { thud(125, 0.2, 0.3); noise(0.09, { lo: 1600, vol: 0.26 }); },
    // A door that won't open from this side: two dull knocks of the handle.
    rattle: () => [0, 0.09].forEach(t => { noise(0.06, { lo: 520, vol: 0.2, t }); tone(310, 0.03, { type: 'square', vol: 0.02, lp: 900, t }); }),
    // A card reader: yes, and no (also a rope or a sign in her way).
    beep: () => { tone(1320, 0.07, { type: 'square', vol: 0.04, lp: 4000 }); tone(1760, 0.11, { type: 'square', vol: 0.04, lp: 4000, t: 0.08 }); },
    deny: () => [0, 0.15].forEach(t => tone(185, 0.12, { type: 'square', vol: 0.07, lp: 1200, t })),
    // An old twin-bell alarm clock ringing (the sleepwalker's, row 86: "it rings loudly"): its hammer between the two
    // bells, a fast trill of 0.6 s, played again while it rings.
    alarmClock: () => { for (let i = 0; i < 9; i++) bell(i % 2 ? 2350 : 2093, 0.09, 0.07, i * 0.066, [1, 2.4, 4.1]); },
    // A reception desk's call bell, tapped once (the Medical Center's).
    deskBell: () => { noise(0.012, { hp: 3000, vol: 0.06 }); bell(2217, 1.1, 0.08, 0.005, [1, 2.71, 5.2]); },
    // A paging microphone, over the ship's loudspeakers (Guest Services'): a fingertip on it, dull and big; and its squeal, the
    // feedback: at once on one high note, harsh and dead level (no slide and no wobble: "more like a ghost making a woo", the
    // user, 2026-12-14), and cut off as the microphone is switched off, with a pop (`s`: its length).
    micTok: () => { tone(150, 0.09, { type: 'sine', path: [[0, 190], [1, 95]], vol: 0.2 }); noise(0.05, { band: 900, q: 1.2, vol: 0.12 }); noise(0.16, { band: 1400, q: 2, vol: 0.03, t: 0.05 }); },
    micSqueal: (s = 1.6) => {
        const held = { attack: 0.09, release: 0.012 };
        tone(3150, s, { type: 'sine', drive: 6, vol: 0.06, ...held });
        tone(6300, s, { type: 'sine', vol: 0.014, ...held });
        noise(s, { band: 3150, q: 14, vol: 0.03, ...held });
        tone(95, 0.07, { type: 'sine', vol: 0.16, t: s });
        noise(0.02, { lo: 2500, vol: 0.08, t: s });
    },
    // A heavy switch pressed: the lighting booth's console.
    breaker: () => { noise(0.025, { band: 1900, q: 1.2, vol: 0.2 }); thud(150, 0.07, 0.14); },
    // A stage lamp switched on: its breaker's clack and the filament's ping as it warms (the lighting booth's three).
    lampOn: () => { noise(0.025, { band: 1900, q: 1.2, vol: 0.2 }); thud(150, 0.07, 0.14); tone(1480, 0.35, { type: 'sine', vol: 0.016, attack: 0.03, t: 0.04 }); },
    // A ladder's folded lower part let down from above (the promenade's aft end, part 11's P1): it slides down its
    // rails, 0.28 s, and lands on the deck.
    ladderDrop: () => { noise(0.26, { band: 2200, vol: 0.1 }); clank(380, 0.24, 0.13, 0.27); thud(110, 0.14, 0.16, 0.27); },
    // A hatch's steel lid.
    hatch: () => { clank(310, 0.3, 0.14); thud(90, 0.15, 0.14, 0.02); },
    // Any struck metal: a grille kicked out of the duct, a pan.
    clang: () => clank(260, 0.45, 0.18),
    // An elevator: its car under way for `s` seconds, and its bell.
    liftMove: (s = 1) => { tone(72, s, { type: 'sine', path: [[0, 62], [0.2, 84], [0.8, 84], [1, 62]], vol: 0.06, attack: 0.15, release: 0.2 }); noise(s, { lo: 300, vol: 0.036, attack: 0.15, release: 0.2 }); },
    liftDing: () => { bell(988, 0.5, 0.07); bell(784, 0.7, 0.07, 0.16); },
    // The stage's trap going from under someone.
    trapdoor: () => { noise(0.04, { band: 1500, vol: 0.2 }); thud(160, 0.22, 0.24, 0.02); },
    // Down the laundry chute, and into the towels at its foot.
    chute: () => { noise(0.75, { band: [500, 1900], q: 1.4, vol: 0.2, attack: 0.1 }); tone(640, 0.75, { type: 'sine', to: 210, vol: 0.05 }); },
    flump: () => { noise(0.2, { lo: 320, vol: 0.51, attack: 0.02 }); thud(90, 0.21, 0.12); },
    // A rope whipping away (the stage's, into a door).
    whip: () => noise(0.14, { band: [1200, 4200], q: 1.6, vol: 0.16, attack: 0.04 }),
    // Old wood or a hinge complaining.
    creak: () => tone(300, 0.4, { type: 'sawtooth', path: [[0, 290], [0.5, 400], [1, 330]], vol: 0.05, lp: 1100, lq: 4, attack: 0.08, vib: [11, 9] }),
    // Something of wood or crockery going to pieces under the dash; and the same, generic.
    smash: () => { noise(0.2, { lo: [3000, 700], vol: 0.3 }); for (let i = 0; i < 4; i++) noise(0.03, { band: r(900, 2600), q: 3, vol: 0.14, t: r(0.02, 0.2) }); thud(140, 0.12, 0.14); },
    // A crate giving way under her feet: the lid's crack, then its boards, one after another, knocking down.
    giveWay: () => { noise(0.05, { band: 1500, q: 2, vol: 0.24 }); thud(170, 0.08, 0.12); for (let i = 0; i < 4; i++) { noise(0.035, { band: r(500, 1100), q: 3, vol: 0.13, t: 0.07 + i * 0.05 + r(0, 0.02) }); thud(r(130, 200), 0.05, 0.07, 0.07 + i * 0.05); } },
    // Crockery, fruit, a tray going over.
    crash: () => { noise(0.14, { hp: 1800, vol: 0.2 }); for (let i = 0; i < 6; i++) bell(r(1700, 3600), 0.12, 0.035, r(0, 0.26), [1, 2.3]); thud(170, 0.1, 0.1); },
    // Something soft going over: a cake, an ice cream cone.
    splat: () => { noise(0.16, { lo: [1500, 320], vol: 0.3, attack: 0.01 }); thud(120, 0.1, 0.14); bloop(r(240, 320), 0.05, 0.05); },
    // A thin metal tray coming down flat (Magnum's waiter's, on her head or on the floor): a bright ring, wobbling out.
    trayClang: () => { clank(760, 0.42, 0.12); [0.07, 0.13, 0.18].forEach((t, i) => clank(820 + i * 40, 0.08, 0.05 - i * 0.012, t)); },
    // A load on her tray swaying near to going over: two anxious little notes.
    wobble: () => { tone(520, 0.07, { type: 'sine', to: 470, vol: 0.06 }); tone(560, 0.08, { type: 'sine', to: 500, vol: 0.06, t: 0.1 }); },
    // A lever thrown.
    lever: () => { tone(170, 0.08, { type: 'square', to: 100, vol: 0.08, lp: 700 }); noise(0.02, { hp: 2000, vol: 0.09, t: 0.06 }); },
    // A bookcase, a wall sliding aside.
    rumble: () => { noise(0.9, { lo: 240, vol: 0.204, attack: 0.15, release: 0.3 }); tone(48, 0.9, { type: 'sine', vol: 0.072, attack: 0.15, release: 0.3, trem: [13, 0.5] }); },
    // The gate's bars coming down, one clank each.
    ratchet: () => clank(r(420, 520), 0.09, 0.08),
    // The ship's horn: three low notes together, with the breath of the steam.
    horn: (s = 3) => {
        for (const [f, v] of [[103.8, 0.04], [130.8, 0.034], [155.6, 0.026]]) {
            for (const d of [-0.5, 0.6]) {
                tone(f + d, s, { type: 'sawtooth', vol: v, attack: Math.min(0.18, s / 4), release: Math.min(0.45, s / 3),
                    lp: [[0, 260], [0.12, 1000], [0.9, 900], [1, 240]], trem: [5.2, 0.08] });
            }
        }
        tone(51.9, s, { type: 'sine', vol: 0.09, attack: Math.min(0.25, s / 4), release: Math.min(0.5, s / 3) });
        noise(s, { band: 420, q: 0.7, vol: 0.045, attack: Math.min(0.2, s / 4), release: Math.min(0.4, s / 3) });
    },
    // The bridge's alarm: `n` whoops, half a second each.
    alarm: (n = 2) => {
        for (let i = 0; i < n; i++) {
            tone(520, 0.44, { type: 'sawtooth', path: [[0, 520], [0.85, 1040], [1, 1040]], vol: 0.1, lp: 2600, t: i * 0.5, attack: 0.02, release: 0.05 });
        }
    },
};

const finds = {
    // A tangerine; something into her hands (a tray, a cup, a load); something handed over.
    tangerine: () => { tone(880, 0.08, { vol: 0.1 }); tone(1320, 0.13, { vol: 0.1, t: 0.06 }); },
    // That tangerine landing at the HUD's count after its flight (§1.7): a small soft pluck.
    tally: () => { tone(1760, 0.05, { type: 'sine', vol: 0.06 }); tone(2640, 0.07, { type: 'sine', vol: 0.04, t: 0.03 }); },
    pickup: () => { tone(880, 0.08, { vol: 0.1 }); tone(1320, 0.13, { vol: 0.1, t: 0.06 }); },
    take: () => { tone(620, 0.06, { vol: 0.09 }); tone(930, 0.1, { vol: 0.09, t: 0.05 }); },
    give: () => { tone(930, 0.06, { vol: 0.09 }); tone(700, 0.11, { vol: 0.09, t: 0.05 }); },
    // A checkpoint's lamp coming on.
    checkpoint: () => { run([523, 659, 784], 0.07, { vol: 0.1, len: 2.2 }); tone(1568, 0.5, { type: 'sine', vol: 0.03, t: 0.14 }); },
    // A key card; a new way to move; an errand done; a secret found.
    card: () => run([1047, 1319, 1568, 2093], 0.06, { vol: 0.08, len: 2.4 }),
    verb: () => { run([392, 523, 659, 784], 0.08, { vol: 0.09, len: 2 }); [523, 659, 784, 1047].forEach(f => tone(f, 0.7, { type: 'sine', vol: 0.045, t: 0.34, attack: 0.02 })); },
    done: () => { run([659, 784, 1047], 0.07, { vol: 0.09, len: 2 }); [784, 988, 1319].forEach(f => tone(f, 0.5, { type: 'sine', vol: 0.04, t: 0.2 })); },
    secret: () => [1568, 2093, 1760, 2637, 2349, 3136].forEach((f, i) => tone(f, 0.22, { type: 'sine', vol: 0.05, t: i * 0.055 })),
    // A glint: three small high notes.
    sparkle: () => [2093, 2637, 3136].forEach((f, i) => tone(f, 0.16, { type: 'sine', vol: 0.04, t: i * 0.05 })),
    // Paper: a page turned, a book pushed home on its shelf.
    page: () => noise(0.14, { hp: [2500, 5000], vol: 0.09, attack: 0.04 }),
    book: () => { thud(210, 0.105, 0.14); noise(0.1, { hp: 3000, vol: 0.075, attack: 0.03 }); },
    // A camera.
    shutter: () => { noise(0.015, { hp: 3000, vol: 0.16 }); noise(0.025, { hp: 2200, vol: 0.14, t: 0.07 }); },
    // Her bubble or theirs popping up; a little heart.
    bubble: () => { tone(900, 0.035, { vol: 0.068 }); tone(1250, 0.05, { vol: 0.068, t: 0.03 }); },
    heart: () => { tone(784, 0.14, { type: 'sine', vol: 0.07 }); tone(988, 0.24, { type: 'sine', vol: 0.07, t: 0.1 }); },
    // One struck bell: an elevator's, a counter's.
    ding: () => { bell(988, 0.4, 0.07); bell(784, 0.6, 0.07, 0.14); },
    // Air moved by something quick, generic.
    whoosh: () => noise(0.35, { band: [500, 1300], q: 0.8, vol: 0.14, attack: 0.1 }),
    // The welcome screen: a plate chosen with the arrows, or the language switched.
    choose: () => tone(2000, 0.035, { type: 'square', vol: 0.09, lp: 5000 }),
    // The intro's camera diving down from the sky into the ship: a soft rush of air, swelling.
    swell: () => noise(2.2, { band: [300, 1400], q: 0.7, vol: 0.09, attack: 1.5, release: 0.35 }),
    // Sound switched on again (M).
    soundOn: () => run([660, 990], 0.07, { vol: 0.08 }),
};

const cat = {
    // Bumbot: his "mrrp" as he slips away, a meow, his purr for `s` seconds, his claws on the floor.
    mrrp: () => { tone(520, 0.09, { to: 820, vol: 0.1 }); tone(820, 0.15, { to: 560, vol: 0.09, t: 0.09 }); },
    meow: () => tone(600, 0.5, { type: 'sawtooth', path: [[0, 590], [0.25, 900], [0.6, 840], [1, 610]], vol: 0.07,
        lp: [[0, 1100], [0.3, 2700], [1, 1300]], lq: 3, attack: 0.04, release: 0.2, vib: [6, 7] }),
    purr: (s = 1.6) => {
        const n = Math.round(s * 400), breath = k => 0.35 + 0.65 * Math.sin(Math.PI * ((k * s / 0.8) % 1)) ** 0.7;
        noise(s, { lo: 210, vol: 0.3, shape: shape(n, (k, i) => (1 - ((i / 16) % 1)) * breath(k)) });
        tone(54, s, { type: 'sawtooth', vol: 0.07, lp: 320, shape: shape(n, (k, i) => (1 - ((i / 16) % 1)) * breath(k)) });
    },
    // His small quick bites, eating off the floor.
    nom: () => [0, 0.11, 0.22].forEach(t => noise(0.04, { lo: [2400, 900], vol: 0.08, t, attack: 0.01 })),
    scramble: () => { for (let i = 0; i < 6; i++) noise(0.018, { hp: 2800, vol: 0.09, t: i * 0.045 + r(0, 0.01) }); },
};

const people = {
    // Magnum's pianist (deck 7), mild in the background: a phrase of his lounge tune (n: which of PIANO_TUNES), the left
    // hand a bass note on each chord's first beat and the chord soft on its second and fourth, the right hand the tune.
    pianoPhrase: (n = 0) => {
        // (Its volumes 0.7 of the first ones: the user, 2026-12-05, "make it a bit quieter".)
        const P = PIANO_TUNES[n % PIANO_TUNES.length], B = PIANO_BEAT;
        P.chords.forEach(([bass, chord], i) => {
            const t0 = i * 4 * B;
            pianoNote(bass, 2.4, 0.035, t0);
            for (const beat of [1, 3]) chord.forEach((m, k) => pianoNote(m, 1.4, 0.015, t0 + beat * B + k * 0.012));
        });
        let at = 0;
        for (const [m, beats] of P.tune) {
            pianoNote(m, Math.max(0.9, beats * B * 1.8), 0.038, at);
            at += beats * B;
        }
    },
    // Someone humming in a shut stall (the restrooms by the Chapel): a phrase of a tune through the door, muffled (n: which).
    stallHum: (n = 0) => {
        // (Louder than at first and its door a little less thick: the user could not hear anyone, 2026-11-25. Its phrases
        // are STALL_TUNES below, which src/world/soundscape.js also reads to draw a note over the stall as each starts.)
        // (A man humming through a closed mouth (the user, 2026-12-05: separate buzzing notes were "playing it on a flute",
        // and joining them alone was not enough): one voice that never stops through the phrase, each note scooped up into
        // its pitch and swelling a little, a dip between notes but no gap; notes of a tune's uneven lengths; a nearly pure
        // tone (a triangle and a sine under it), with a nasal murmur (a sawtooth through a narrow peak near 300 Hz); a
        // breath in through the nose before it.)
        const tune = STALL_TUNES[n % 4], lead = 0.14;
        let at = 0;
        const notes = tune.map(([m, beats]) => { const s = at; at += beats * STALL_BEAT; return { f: hz(m - 17), s, e: at }; });
        const dur = at + 0.25, path = [];
        notes.forEach(({ f, s, e }, i) => {
            if (i) path.push([s / dur, notes[i - 1].f]);
            path.push([Math.min(1, (s + 0.05) / dur), f * 0.975], [Math.min(1, (s + 0.11) / dur), f], [Math.min(1, e / dur), f]);
        });
        path[0] = [0, notes[0].f * 0.95];
        path.push([1, notes.at(-1).f * 0.985]);
        const loud = shape(Math.round(dur * 120), k => {
            const x = k * dur, note = notes.findLast(o => o.s <= x) ?? notes[0], local = x - note.s;
            const swell = 0.62 + 0.38 * Math.min(1, local / 0.07) * (1 - 0.25 * Math.min(1, local / (note.e - note.s + 0.001)));
            const fadeOut = x > notes.at(-1).e - 0.15 ? Math.max(0, 1 - (x - (notes.at(-1).e - 0.15)) / 0.4) : 1;
            return swell * Math.min(1, x / 0.05) * fadeOut;
        });
        noise(0.12, { band: 1100, q: 0.7, vol: 0.018 });
        const vib = [4.6, notes[0].f * 0.011];
        tone(path[0][1], dur, { type: 'triangle', path, vol: 0.095, t: lead, lp: [[0, 520], [1, 480]], lq: 0.8, shape: loud, vib });
        tone(path[0][1], dur, { type: 'sine', path, vol: 0.07, t: lead, shape: loud, vib });
        tone(path[0][1], dur, { type: 'sawtooth', path: path.map(([x, f]) => [x, f * 1.004]), vol: 0.042, t: lead,
            lp: [[0, 300], [1, 290]], lq: 6, shape: loud, vib });
    },
    // Voices without words. A shout at her ("Гей!"), a startled "oh", a kid's giggle, a man's yelp
    // as his feet go, a grumble, a pleased "aah".
    hey: () => voice([[0, 300], [0.3, 440], [1, 380]], 0.24, 0.1),
    oh: () => voice([[0, 520], [1, 360]], 0.2, 0.08, 0, { lp: [[0, 1300], [1, 800]] }),
    giggle: () => [1050, 1250, 1100, 1350, 1150].forEach((f, i) => tone(f, 0.07, { vol: 0.06, t: i * 0.075, to: f * 1.12 })),
    yelp: () => voice([[0, 330], [0.35, 620], [1, 300]], 0.36, 0.1),
    grumble: () => voice([[0, 150], [0.5, 130], [1, 110]], 0.4, 0.09, 0, { lp: [[0, 500], [1, 380]], vib: [9, 5] }),
    aah: () => voice([[0, 330], [0.4, 390], [1, 350]], 0.5, 0.07, 0, { lp: [[0, 900], [0.4, 1500], [1, 1100]] }),
    // Someone asleep behind a door: in, and out.
    // A yawn, falling asleep (deck 12's old lady).
    yawn: () => voice([[0, 230], [0.35, 340], [0.6, 320], [1, 170]], 1.1, 0.06, 0, { lp: [[0, 500], [0.4, 1300], [1, 420]] }),
    snore: () => { noise(0.8, { band: [170, 240], q: 4, vol: 0.65, attack: 0.5, trem: [28, 0.6] }); tone(880, 0.5, { type: 'sine', to: 700, vol: 0.0156, t: 0.95, attack: 0.1 }); },
    // Hands: clapping for `s` seconds; with voices on top.
    clap: (s = 1.6) => applause(s, 0.2),
    cheer: (s = 2.2) => { applause(s, 0.18); for (let i = 0; i < 4; i++) voice([[0, r(330, 420)], [0.5, r(520, 680)], [1, r(420, 520)]], r(0.5, 0.9), 0.035, r(0, s * 0.4)); },
    // Le Bistro's violinist dashed through (deck 12): the bow slips, two strings scraped up and apart, a scratch of hair on them.
    wrongNote: () => { tone(587, 0.34, { type: 'sawtooth', path: [[0, 587], [0.3, 940], [1, 1210]], vol: 0.085, attack: 0.012, release: 0.12, vib: [31, 26] });
        tone(622, 0.3, { type: 'sawtooth', path: [[0, 622], [0.5, 760], [1, 700]], vol: 0.06, t: 0.02, attack: 0.012, release: 0.12 }); noise(0.26, { band: [2600, 4200], q: 2.2, vol: 0.1, attack: 0.01 }); },
    // Her bow flicked out, a tangerine off it.
    bowFlick: () => { noise(0.12, { band: [2400, 1200], q: 1.2, vol: 0.14, attack: 0.02 }); tone(330, 0.09, { type: 'sine', to: 210, vol: 0.12, t: 0.05 }); },
    // A goal on the bar's screen (Champs, deck 12): the crowd's roar out of the television, swelling and sinking, a few voices in it.
    goal: () => { noise(1.9, { band: [420, 760], q: 0.7, vol: 0.3, attack: 0.12, release: 1.1 }); noise(1.6, { band: 1500, q: 0.9, vol: 0.12, t: 0.05, attack: 0.2, release: 1 });
                  for (let i = 0; i < 4; i++) voice([[0, r(260, 330)], [0.3, r(420, 520)], [1, r(340, 400)]], r(0.8, 1.2), 0.03, r(0, 0.25)); },
    // A kiss.
    kiss: () => { tone(1300, 0.06, { type: 'sine', to: 2500, vol: 0.112 }); tone(2100, 0.2, { type: 'sine', vol: 0.048, t: 0.08 }); },
    // An officer's whistle.
    whistle: () => tone(2200, 0.5, { type: 'sine', vol: 0.06, attack: 0.02, release: 0.06, vib: [28, 60] }),
    // A sneeze, a "shh", someone chewing, a man's short laugh.
    sneeze: () => { voice([[0, 420], [1, 520]], 0.16, 0.05, 0, { lp: [[0, 700], [1, 1400]] }); noise(0.2, { hp: [1800, 3200], vol: 0.09, t: 0.17, attack: 0.01 }); voice([[0, 600], [1, 330]], 0.16, 0.07, 0.17); },
    // A man's breath drawn in before a sneeze, "ah..." (the salon's, deck 11); his slice of cucumber down on the floor or off her hair.
    breathIn: () => voice([[0, 190], [0.6, 250], [1, 300]], 0.34, 0.07, 0, { lp: [[0, 700], [1, 1500]] }),
    plip: () => { noise(0.05, { lo: [1800, 700], vol: 0.12, attack: 0.004 }); bloop(r(420, 520), 0.04, 0.03); },
    shush: () => noise(0.45, { band: [3600, 4600], q: 1.2, vol: 0.07, attack: 0.08, release: 0.12 }),
    // Her soft call to Bumbot on the bridge (near-catch 6): three short hisses, "pss-pss-pss".
    pspsps: () => [0, 0.17, 0.34].forEach(t => noise(0.1, { band: [5200, 6800], q: 1.4, vol: 0.07, t, attack: 0.012, release: 0.05 })),
    munch: () => [0, 0.17, 0.34].forEach(t => noise(0.07, { lo: [1300, 500], vol: 0.14, t, attack: 0.015 })),
    // A sip from a cup or a glass, and its swallow; a lick of an ice cream cone.
    sip: () => { noise(0.24, { band: [1100, 2600], q: 2.5, vol: 0.08, attack: 0.05, trem: [38, 0.5] }); tone(240, 0.09, { type: 'sine', to: 150, vol: 0.05, t: 0.32 }); },
    lick: () => noise(0.16, { band: [2600, 1700], q: 1.8, vol: 0.11, attack: 0.04 }),
    // Washie's song on deck 11 (src/world/washie.js), a recording (`WASHIE_TAKES`): he 'alone', the two together ('duet'), louder and quicker at her dash ('loud'), its
    // first half hummed in her head ('head'). Not loaded yet, nothing is heard (he asks for them ahead, `sfx.preload`).
    washie: (s = 0, how = 'alone') => {
        const buf = recording(WASHIE_TAKES[how]).buf;
        if (!buf) return;
        const src = cur.c.createBufferSource(), g = cur.c.createGain();
        src.buffer = buf;
        g.gain.value = 0.55;
        src.connect(g).connect(cur.dest);
        src.start(cur.t);
        cur.sources.push(src);
    },
    laugh: () => [0, 0.13, 0.26, 0.39].forEach((t, i) => voice([[0, 300 - i * 18], [1, 240 - i * 14]], 0.1, 0.07 - i * 0.01, t, { vib: [0, 0] })),
    // Knuckles on a door, once.
    knock: () => { thud(210, 0.06, 0.2); noise(0.02, { band: 900, vol: 0.12 }); },
    // Someone going over: a tumble.
    tumble: () => [0, 0.11, 0.2].forEach((t, i) => { thud(140 - i * 20, 0.09, 0.2 - i * 0.04, t); noise(0.05, { lo: 600, vol: 0.14, t }); }),
    // A party horn through a door.
    toot: () => tone(440, 0.3, { type: 'sawtooth', path: [[0, 400], [0.15, 470], [1, 455]], vol: 0.06, lp: 2200, lq: 3, attack: 0.02, release: 0.05 }),
    // Wedding bells: two, ringing on.
    bells: () => { bell(659, 1.8, 0.07, 0, [0.5, 1, 1.19, 1.5, 2, 2.51]); bell(523, 2, 0.07, 0.32, [0.5, 1, 1.19, 1.5, 2, 2.51]); bell(784, 1.6, 0.06, 0.64, [0.5, 1, 1.19, 1.5, 2, 2.51]); },
    // The Windjammer's blues guitarist (deck 6): his riff, a shuffle in E on an electric guitar (root and fifth, root and
    // sixth, swung), about 2.4 s, played again while he plays.
    bluesRiff: () => {
        const g = (m, t, d) => { tone(hz(m), d, { type: 'sawtooth', vol: 0.034, lp: 1500, lq: 1.5, attack: 0.008, release: 0.06, t });
                                 tone(hz(m) * 1.003, d, { type: 'square', vol: 0.012, lp: 1100, attack: 0.008, release: 0.06, t }); };
        [0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1].forEach((t, i) => {
            const sixth = i % 2 === 1, swing = 0.2;
            for (const m of [40, sixth ? 49 : 47]) { g(m, t, swing); g(m, t + swing, 0.09); }
        });
        tone(hz(52), 0.25, { type: 'sawtooth', vol: 0.03, lp: 1800, t: 2.1, path: [[0, hz(52)], [0.5, hz(53)], [1, hz(52)]] });
    },
    // His solo as he bends back, a shred (the user, 2026-12-02: "the solo sounds like a squeal. Can we make the solo sound
    // more like a shred?"): fast picked runs up the E minor pentatonic in sixes on an overdriven tone, a run down the
    // blues scale, then a high note bent up a tone with a wide fast vibrato, to `s` seconds.
    bluesSolo: (s = 2.2) => {
        const pick = (m, t, d, v = 0.03) => {
            tone(hz(m), d, { type: 'sawtooth', vol: v, drive: 6, lp: 3400, lq: 1.2, attack: 0.002, release: 0.025, t });
            tone(hz(m) * 1.004, d, { type: 'square', vol: v * 0.35, drive: 6, lp: 2400, attack: 0.002, release: 0.025, t });
            noise(0.012, { hp: 3000, vol: 0.006, t });
        };
        const up = [[76, 74, 71, 74, 76, 79], [79, 76, 74, 76, 79, 81], [81, 79, 76, 79, 81, 83], [83, 81, 79, 81, 83, 86]];
        const down = [88, 86, 83, 82, 81, 79, 76, 74, 71];
        let t = 0;
        for (const g of up) for (const m of g) { pick(m, t, 0.06); t += 0.05; }
        for (const m of down) { pick(m, t, 0.05); t += 0.042; }
        const end = Math.max(0.4, s - t);
        tone(hz(86), end, { type: 'sawtooth', vol: 0.034, drive: 6, lp: 3400, lq: 1.2, attack: 0.004, release: 0.2, t, vib: [7, 14],
                            path: [[0, hz(86)], [0.15, hz(88)], [1, hz(88)]] });
        tone(hz(86) * 1.004, end, { type: 'square', vol: 0.012, drive: 6, lp: 2400, attack: 0.004, release: 0.2, t, vib: [7, 14],
                                    path: [[0, hz(86)], [0.15, hz(88)], [1, hz(88)]] });
    },
    // Bliss's DJ for her dance (the user, 2026-12-02: "the dance with the music will last 10 seconds"): a disco groove,
    // 120 a minute, five bars of four (Am, Dm, G, C, Am) and a last hit on the tenth second: four on the floor, open hats
    // on the off-beats, claps on two and four, an octave bass in eighths, chord stabs on the off-beats of two and four.
    discoGroove: () => {
        const B = 0.5, V = 0.65, bars = [[45, 57, 60, 64], [50, 57, 62, 65], [43, 55, 59, 62], [48, 55, 60, 64], [45, 57, 60, 64]];
        bars.forEach(([root, ...chord], bar) => {
            for (let k = 0; k < 4; k++) {
                const t = (bar * 4 + k) * B;
                thud(62, 0.2, V * 0.3, t);                                                   // the kick
                noise(0.11, { hp: 7000, vol: V * 0.035, t: t + B / 2, release: 0.06 });      // an open hat
                for (const q of [0.25, 0.75]) noise(0.04, { hp: 6000, vol: V * 0.014, attack: 0.002, t: t + q * B });
                if (k % 2) { noise(0.13, { band: 1600, q: 0.9, vol: V * 0.09, t }); noise(0.05, { band: 2600, vol: V * 0.05, t: t + 0.012 }); }
                for (const h of [0, 0.5]) {                                              // the octave bass
                    const m = root - 12 + (h ? 12 : 0);
                    tone(hz(m), 0.2, { type: 'sawtooth', vol: V * 0.05, lp: 700, lq: 4, attack: 0.005, release: 0.05, t: t + h * B });
                }
                if (k % 2) for (const m of chord) {                                      // a stab of the chord
                    tone(hz(m), 0.16, { type: 'sawtooth', vol: V * 0.016, lp: 2600, lq: 1.5, attack: 0.006, release: 0.08, t: t + B / 2 });
                }
            }
        });
        // The last hit: the chord and the bass held, a crash.
        const end = 20 * B;
        thud(62, 0.3, V * 0.32, end - 0.02);
        for (const m of [45, 57, 60, 64, 69]) tone(hz(m), 0.6, { type: 'sawtooth', vol: V * (m < 50 ? 0.05 : 0.018), lp: 2400, attack: 0.006, release: 0.4, t: end - 0.02 });
        noise(0.7, { hp: 5000, vol: V * 0.05, t: end - 0.02, release: 0.5 });
    },
    // One of her songs at the Spinnaker's piano (n: which of SPINNAKER_SONGS), whole and in one go: the keys sent one by one, two in
    // the same moment were one (`GAP`), and the tune lost a note under every bass note (2026-12-15).
    pianoSong: (n = 0) => {
        const S = SPINNAKER_SONGS[n % SPINNAKER_SONGS.length], B = S.beat;
        let at = 0;
        for (const [m, beats] of S.tune) {
            pianoNote(m, Math.min(2.2, Math.max(0.45, beats * B * 1.3)), 0.1, at * B);
            at += beats;
        }
        for (const [from, bass, chord, beats, every] of S.left) {
            pianoNote(bass, Math.min(1.8, beats * B), 0.042, from * B);
            for (let b = every; b < beats; b += every) chord.forEach((m, k) => pianoNote(m, Math.min(0.9, every * B), 0.014, (from + b) * B + k * 0.008));
        }
    },
    // A key struck by a tangerine coming down on them: note `n` of a made-up run.
    piano: (n = 0) => {
        const f = hz([64, 67, 72, 71, 67, 69, 65, 67, 64, 62, 60, 64, 67, 72, 74, 72][n % 16]);
        tone(f, 0.9, { type: 'triangle', vol: 0.1, attack: 0.005 });
        tone(f * 2, 0.5, { type: 'sine', vol: 0.03 });
        tone(f * 3, 0.25, { type: 'sine', vol: 0.012 });
    },
};

const things = {
    // The delivery robot with her in its way.
    robotBeep: () => [0, 0.13].forEach(t => tone(1400, 0.07, { type: 'square', vol: 0.042, lp: 4000, t })),
    // Housekeeping's vacuum: its motor winding up (the tell), and its dart.
    vacRev: () => tone(170, 0.32, { type: 'sawtooth', to: 560, vol: 0.112, lp: 1500 }),
    // The small dog on deck 4's lead: a yap (two short barks), and its howl back at her cry.
    bark: () => [0, 0.14].forEach(t => { tone(820, 0.08, { type: 'sawtooth', path: [[0, 760], [0.3, 980], [1, 640]], vol: 0.07, lp: 2600, t, attack: 0.01 }); noise(0.05, { band: 1400, vol: 0.08, t }); }),
    howl: () => tone(620, 1.0, { type: 'sawtooth', path: [[0, 520], [0.35, 880], [0.8, 820], [1, 560]], vol: 0.06, lp: 2200, lq: 3, attack: 0.1, release: 0.3, vib: [6, 14] }),
    // A folded paper skimmed along the carpet (the paper round).
    paperSlide: () => noise(0.4, { band: [2600, 1600], q: 1.2, vol: 0.12, attack: 0.02, release: 0.2 }),
    // A vacuum that has swallowed a tangerine: the motor chokes, sputters and winds down.
    vacChoke: () => { tone(420, 0.8, { type: 'sawtooth', path: [[0, 420], [0.25, 560], [1, 80]], vol: 0.08, lp: 1400, trem: [16, 0.6] }); [0.12, 0.34, 0.58].forEach(t => noise(0.08, { lo: [900, 300], vol: 0.22, t })); },
    // Entourage's racing drone, a dart of it.
    droneBuzz: () => { const f = r(205, 240); tone(f, 0.34, { type: 'sawtooth', to: f * r(1.15, 1.4), vol: 0.035, lp: 1500, attack: 0.05, release: 0.12, trem: [46, 0.4] }); },
    vacDart: () => { tone(560, 0.5, { type: 'sawtooth', path: [[0, 560], [0.2, 720], [1, 420]], vol: 0.07, lp: 1700 }); noise(0.5, { band: 1100, vol: 0.12, attack: 0.05 }); },
    // Cloth: a stack of towels leaning, and coming down; a sheet in the wind.
    cloth: () => { noise(0.1, { lo: 900, vol: 0.2, attack: 0.03 }); noise(0.1, { lo: 900, vol: 0.16, attack: 0.03, t: 0.13 }); },
    towelFall: () => { noise(0.32, { lo: [1200, 300], vol: 0.34, attack: 0.03 }); thud(85, 0.2, 0.14, 0.1); },
    flap: () => { for (let i = 0; i < 5; i++) noise(0.06, { band: r(600, 1000), q: 1.2, vol: 0.14, attack: 0.02, t: i * 0.075 }); },
    // A sprinkler: the ticks before it, and its rain for `s` seconds.
    tick: () => [0, 0.14, 0.28].forEach(t => tone(2400, 0.025, { type: 'square', vol: 0.042, lp: 5000, t })),
    spray: (s = 1.2) => noise(s, { hp: 3200, vol: 0.066, attack: 0.08, release: 0.3 }),
    // A thin jet of water (the kid's pistol).
    jet: () => noise(0.24, { band: [2800, 1700], q: 1.6, vol: 0.2, attack: 0.02 }),
    // Her foot going on a wet floor.
    slip: () => { tone(900, 0.24, { type: 'sine', to: 1600, vol: 0.06, vib: [22, 40] }); noise(0.25, { band: [700, 1500], vol: 0.1, attack: 0.05 }); },
    // Furniture dragged or rocking: a deck chair's legs.
    scrape: () => noise(0.3, { band: [620, 760], q: 5, vol: 0.75, attack: 0.04, trem: [34, 0.7] }),
    // A gull: its cry (three falling calls); taking off; diving at her.
    gull: () => [0, 0.2, 0.4].forEach((t, i) => tone(1500, 0.17, { type: 'sawtooth', path: [[0, 1250 - i * 60], [0.25, 1650 - i * 80], [1, 1100 - i * 60]], vol: 0.045 - i * 0.008, lp: 3400, lq: 2, t, attack: 0.015 })),
    gullDive: () => { tone(1700, 0.34, { type: 'sawtooth', path: [[0, 1750], [1, 1150]], vol: 0.05, lp: 3400, lq: 2, attack: 0.02 }); noise(0.4, { band: [1400, 600], vol: 0.12, attack: 0.12 }); },
    // Wind: a gust rising and dying over `s` seconds.
    gust: (s = 1.6) => noise(s, { band: [[0, 320], [0.45, 950], [1, 380]], q: 1.1, vol: 0.204, attack: s * 0.4 }),
    // The pool emptying: `s` seconds of gurgle, and the last suck.
    drain: (s = 2.6) => {
        noise(s, { lo: [700, 260], vol: 0.2, attack: 0.2, release: 0.4, trem: [7, 0.5] });
        for (let i = 0, n = Math.round(s * 9); i < n; i++) bloop(r(160, 420) * (1 - 0.4 * i / n), 0.07, (i + r(0, 0.8)) * s / n);
        tone(300, 0.4, { type: 'sine', to: 90, vol: 0.1, t: s - 0.3 });
    },
    // The soft serve machine: its motor for `s` seconds (held while she holds E: `sfx.hold('whirr')`), its
    // running down when she lets go; a cough when it is empty.
    // The restrooms' hand dryer for `s` seconds: a blower's rush and its motor under it.
    dryer: (s = 2.4) => {
        noise(s, { band: 900, q: 0.6, vol: 0.16, attack: 0.15, release: 0.35 });
        noise(s, { hp: 2400, vol: 0.05, attack: 0.15, release: 0.35 });
        tone(210, s, { type: 'sawtooth', vol: 0.03, lp: 700, attack: 0.15, release: 0.3, trem: [37, 0.3] });
    },
    whirr: (s = 1) => tone(118, s, { type: 'sawtooth', vol: 0.06, lp: 520, attack: 0.08, release: 0.12, trem: [31, 0.4] }),
    whirrDown: () => tone(118, 0.35, { type: 'sawtooth', to: 62, vol: 0.05, lp: [520, 300], trem: [24, 0.4] }),
    cough: () => [0, 0.16].forEach(t => noise(0.1, { lo: [900, 350], vol: 0.26, t })),
    // A drink poured, glass on glass, a cup put down.
    pour: () => { for (let i = 0; i < 9; i++) bloop(r(500, 900) + i * 40, 0.035, i * 0.07 + r(0, 0.03)); noise(0.7, { band: 2400, q: 1.5, vol: 0.05, attack: 0.1 }); },
    clink: () => { bell(2637, 0.224, 0.05, 0, [1, 2.3]); bell(3520, 0.32, 0.04, 0.03, [1, 2.3]); },
    // A dull knock on the head (a lamp, a door's leaf).
    bonk: () => { thud(190, 0.12, 0.26); tone(560, 0.07, { type: 'sine', vol: 0.05 }); noise(0.02, { band: 800, vol: 0.12 }); },
    // A small soft thing dropped on the deck.
    plop: () => { thud(230, 0.07, 0.14); noise(0.04, { lo: 700, vol: 0.12 }); },
    // The hot tub bubbling for `s` seconds.
    bubbles: (s = 1.2) => { for (let i = 0, n = Math.round(s * 14); i < n; i++) bloop(r(260, 620), 0.035, r(0, s)); noise(s, { lo: 500, vol: 0.08, attack: 0.15, release: 0.3 }); },
    // A flash unit charging: its rising whine.
    flashCharge: (s = 0.7) => tone(1800, s, { type: 'sine', to: 5200, vol: 0.02, attack: s * 0.6 }),
    // The casino: chips, and a machine's little win.
    chips: () => { for (let i = 0; i < 7; i++) tone(r(2600, 4200), 0.025, { vol: 0.056, t: r(0, 0.22) }); },
    // The theatre's popcorn: the tub's rustle as it tips (the tell), and the popcorn pattering onto the carpet.
    popcornRustle: () => { for (let i = 0; i < 6; i++) noise(0.05, { band: r(2200, 3400), q: 1.4, vol: 0.09, attack: 0.01, t: i * 0.11 + r(0, 0.04) }); },
    // The Art Gallery's painting: its frame set down on the floor (a soft knock of wood), and dropped (a heavier bang).
    frameDown: () => { thud(140, 0.1, 0.18); noise(0.03, { band: 900, vol: 0.08 }); },
    frameDrop: () => { thud(110, 0.16, 0.32); noise(0.06, { band: 700, vol: 0.18 }); clank(240, 0.12, 0.05, 0.02); },
    // The party's balloons on deck 8: one rolled aside by her (a rubbery squeak), one popped by her landing.
    balloonSqueak: () => { const f = r(760, 880); tone(f, 0.13, { type: 'sawtooth', path: [[0, f], [0.5, f * 1.25], [1, f * 0.9]], vol: 0.09, lp: 2600 }); },
    balloonPop: () => { noise(0.012, { vol: 0.9 }); noise(0.07, { lo: 2600, vol: 0.5, t: 0.004 }); thud(110, 0.09, 0.4); },
    // Magnum's champagne (deck 7's fill, 88): the cork out of the neck, a sharp pop and the foam's hiss after it; the
    // cork's light tick where it lands.
    corkPop: () => { noise(0.012, { vol: 0.7 }); tone(560, 0.05, { type: 'sine', to: 280, vol: 0.12 }); noise(0.55, { hp: 3500, vol: 0.06, attack: 0.04, t: 0.03 }); },
    corkTick: () => { thud(900, 0.03, 0.05); noise(0.015, { band: 2400, vol: 0.05 }); },
    // Los Lobos' blender with no lid (deck 12): its motor for `s` seconds, growling up under the rattle of its jug; the drink bursting out of it; the thing set
    // down on the counter full again; a tangerine's juice into a glass.
    blenderRun: (s = 0.9) => { tone(96, s, { type: 'sawtooth', path: [[0, 70], [0.25, 150], [1, 205]], vol: 0.055, lp: 1100, attack: 0.04, release: 0.12, trem: [38, 0.45] }); noise(s, { band: 1900, q: 1.2, vol: 0.06, attack: 0.05, release: 0.12 }); for (let i = 0, n = Math.round(s * 22); i < n; i++) noise(0.01, { band: 3200, q: 2, vol: 0.05, t: i / 22 }); },
    blenderBurst: () => { noise(0.5, { lo: [[0, 400], [0.2, 2300], [1, 500]], vol: 0.26, attack: 0.03 }); thud(170, 0.16, 0.2); for (let i = 0; i < 6; i++) bloop(r(300, 720), 0.045, 0.05 + i * r(0.04, 0.07)); },
    blenderDown: () => { thud(210, 0.07, 0.18); noise(0.02, { band: 1500, vol: 0.1 }); bell(2100, 0.12, 0.02, 0.01, [1, 2.3]); },
    juice: () => { noise(0.55, { band: [1300, 2300], q: 1.6, vol: 0.09, attack: 0.05, release: 0.15 }); for (let i = 0; i < 4; i++) bloop(r(650, 1100), 0.025, 0.1 + i * r(0.08, 0.12)); },
    popcornSpill: () => { for (let i = 0; i < 10; i++) noise(0.02, { band: r(1500, 2600), q: 2, vol: 0.1, t: r(0, 0.35) }); },
    slot: () => run([hz(84), hz(88), hz(91), hz(96)].sort(() => Math.random() - 0.5), 0.07, { vol: 0.0455, len: 1.8 }),
    // The jackpot (deck 7, the secrets' refinement 16): its reels whirring for `s` seconds (a quick ticking over a low
    // hum), a reel coming to a stop (a clack and a ding), and the jackpot's bells ringing over a rising run.
    reels: (s = 1.7) => { for (let i = 0, n = Math.round(s * 18); i < n; i++) noise(0.012, { band: 2200, q: 2, vol: 0.05, t: i / 18 }); tone(110, s, { type: 'square', vol: 0.012, lp: 600, attack: 0.05, release: 0.1 }); },
    reelStop: () => { thud(300, 0.05, 0.12); bell(hz(88), 0.35, 0.05, 0.02, [1, 2.4]); },
    jackpot: () => { for (let i = 0; i < 16; i++) bell(i % 2 ? hz(96) : hz(91), 0.16, 0.045, i * 0.12, [1, 2.4, 4.1]); run([hz(84), hz(88), hz(91), hz(96)], 0.09, { vol: 0.04, len: 2 }); },
    // The court: a ball on the deck, through the air, through the net.
    bounce: () => { thud(165, 0.1, 0.26); noise(0.025, { band: 650, q: 2, vol: 0.14 }); tone(420, 0.06, { type: 'sine', vol: 0.03, t: 0.01 }); },
    toss: () => noise(0.2, { band: [700, 1300], vol: 0.1, attack: 0.07 }),
    swish: () => noise(0.2, { band: [3200, 1500], q: 1.4, vol: 0.2, attack: 0.03 }),
    // Teppanyaki's burner flaring up; the sauna's stove letting off steam for `s` seconds.
    flare: () => { noise(0.55, { lo: [[0, 260], [0.25, 1700], [1, 220]], vol: 0.242, attack: 0.1 }); for (let i = 0; i < 5; i++) noise(0.012, { hp: 3000, vol: 0.0385, t: r(0.15, 0.5) }); },
    // Deck 4's power board: its crackle (the tell: a few dry snaps), its discharge for `s` seconds (a buzz, snaps in it).
    crackle: () => { for (let i = 0; i < 6; i++) noise(0.018, { hp: 2600, vol: 0.07, t: r(0, 0.7) }); },
    zap: (s = 1.2) => { tone(120, s, { type: 'sawtooth', vol: 0.03, lp: 1400, attack: 0.02, release: 0.15 }); noise(s, { band: 3000, q: 0.7, vol: 0.05, attack: 0.02, release: 0.15 }); for (let i = 0; i < 10; i++) noise(0.02, { hp: 3000, vol: 0.08, t: r(0, s) }); },
    steam: (s = 1) => noise(s, { hp: 4200, vol: 0.066, attack: Math.min(0.15, s / 3), release: Math.min(0.4, s / 2) }),
    // Tradewinds' perfume tester (row 23): one press of an atomiser, a short fine hiss with a click of its pump.
    spritz: () => { noise(0.006, { band: 2600, q: 2, vol: 0.12 }); noise(0.22, { hp: 5200, vol: 0.11, attack: 0.008, release: 0.12, t: 0.01 }); },
    // A net swung through the air.
    net: () => noise(0.18, { band: [900, 3600], q: 1.5, vol: 0.2, attack: 0.07 }),
    // The kids' slide under her.
    slide: () => { noise(0.8, { band: [700, 1600], q: 1.6, vol: 0.2, attack: 0.1 }); tone(700, 0.8, { type: 'sine', path: [[0, 700], [0.45, 1350], [1, 620]], vol: 0.05, vib: [7, 16], attack: 0.06 }); },
    // A telescope's draw-tube.
    scope: () => { tone(520, 0.14, { type: 'sine', to: 1500, vol: 0.05 }); noise(0.015, { hp: 3000, vol: 0.09, t: 0.14 }); },
    // Small steady things of a place: the bridge's radar, a party's beat through its door.
    ping: () => { tone(1480, 0.5, { type: 'sine', vol: 0.09 }); tone(1480, 0.4, { type: 'sine', vol: 0.028, t: 0.24 }); },
    thump: () => thud(78, 0.15, 0.3),
    // The sofa stuck on the midship stairs: its frame creaking as it gives, its feet back on the step.
    sofaCreak: () => tone(210, 0.28, { type: 'sawtooth', path: [[0, 190], [0.6, 260], [1, 230]], vol: 0.04, lp: 900, lq: 4, attack: 0.06, vib: [13, 8] }),
    sofaThump: () => thud(88, 0.13, 0.2),
    // The shuffleboard on deck 12: the cue's shove, the disc sliding off along the deck (`s` long), a disc against whatever lies in its way.
    discPush: () => { thud(150, 0.07, 0.18); noise(0.05, { band: 700, vol: 0.1 }); },
    discSlide: (s = 1.3) => noise(s, { band: [1500, 700], q: 1.2, vol: 0.12, attack: 0.03 }),
    discClack: () => { thud(320, 0.04, 0.2); noise(0.025, { band: 1900, vol: 0.16 }); },
    // The carpenter's wall panel slipping off its corner on the stairs up from deck 11: a small dry knock of a board, its rattle after.
    panelKnock: () => { thud(230, 0.07, 0.16); tone(460, 0.06, { type: 'triangle', to: 390, vol: 0.06, lp: 1600 }); noise(0.02, { band: 1100, q: 1.2, vol: 0.12 }); thud(260, 0.05, 0.07, 0.11); },
    // The gags' things (§3 1.3, 2026-11-19; on their clips' frames, `GAGS[...].sounds`):
    // the porter's luggage cart bumped (8a to 8d): its rail's knock, the bags rocking on it.
    cartBump: () => { clank(330, 0.16, 0.1); thud(150, 0.12, 0.18, 0.01); [0.07, 0.15].forEach(t => noise(0.05, { lo: 700, vol: 0.12, t })); },
    // The breakfast trolley jolted (10c, 10d, 10f): cups and plates jingling on it, its wheels.
    trolleyRattle: () => { for (let i = 0; i < 5; i++) bell(r(2300, 3400), 0.1, 0.03, r(0, 0.2), [1, 2.3]); noise(0.22, { lo: 600, vol: 0.12, trem: [24, 0.6] }); },
    // A basketball on her head (14a, 14b): a hollow rubber bonk.
    headBonk: () => { tone(330, 0.16, { type: 'sine', path: [[0, 380], [0.15, 300], [1, 250]], vol: 0.16 }); noise(0.025, { band: 700, q: 1.5, vol: 0.14 }); tone(660, 0.08, { type: 'triangle', vol: 0.03 }); },
    // The drill's boat on her head (15): a hollow wooden thump.
    boatThump: () => { thud(105, 0.24, 0.3); noise(0.06, { band: 450, q: 1.2, vol: 0.2 }); tone(210, 0.12, { type: 'triangle', to: 180, vol: 0.05, lp: 900 }); },
    // The towel stack's heap landing on her (18): soft, muffled, heavy.
    towelFlump: () => { noise(0.28, { lo: [700, 200], vol: 0.4, attack: 0.02 }); thud(80, 0.18, 0.12, 0.03); },
};

const ending = {
    // The sun going down before her: a quiet chord, swelling and going for `s` seconds.
    sunset: (s = 5) => [196, 246.9, 293.7, 370, 587.3].forEach((f, i) => tone(f, s, { type: 'sine', vol: 0.0315 - i * 0.004, attack: s * 0.35, t: i * 0.25 })),
    // Bumbot in her arms.
    caught: () => { [392, 494, 587, 784].forEach((f, i) => tone(f, 1.6, { type: 'sine', vol: 0.042, t: i * 0.09, attack: 0.03 })); [1568, 1976, 2349].forEach((f, i) => tone(f, 0.3, { type: 'sine', vol: 0.021, t: 0.5 + i * 0.08 })); },
    // The win screen: four chords, picked out and left ringing.
    win: () => {
        [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [72, 76, 79, 84]].forEach((chord, c) => {
            chord.forEach((m, i) => bell(hz(m), c === 3 ? 2.4 : 0.9, c === 3 ? 0.055 : 0.045, c * 0.52 + i * 0.07, [1, 2, 3.01]));
        });
        tone(hz(36), 3.6, { type: 'sine', vol: 0.042, attack: 0.3 });
    },
};

const GROUPS = { 'Her': her, 'The ship': ship, 'Finds and signs': finds, 'Bumbot': cat, 'People': people, 'Things': things, 'The end': ending };
const SOUNDS = Object.assign({}, ...Object.values(GROUPS));

// --- The ambience: layers that run all the time, each as loud as the game says -------------------------

function startAmbience(a) {
    const c = a.ctx;
    const src = rate => {
        const s = c.createBufferSource();
        s.buffer = a.noise;
        s.loop = true;
        s.playbackRate.value = rate;
        s.start(0, Math.random() * 1.5);
        return s;
    };
    const filter = (type, f, q = 0.7) => {
        const n = c.createBiquadFilter();
        n.type = type;
        n.frequency.value = f;
        n.Q.value = q;
        return n;
    };
    const gain = v => { const g = c.createGain(); g.gain.value = v; return g; };
    const lfo = (hz, depth, param) => { const o = c.createOscillator(); o.frequency.value = hz; o.start(); o.connect(gain(depth)).connect(param); };
    const osc = (type, f) => { const o = c.createOscillator(); o.type = type; o.frequency.value = f; o.start(); return o; };
    const layer = build => { const g = gain(0); build(g); g.connect(a.amb); return g; };
    a.layers = {
        // The sea along the side: a low wash that swells and sinks, and the hiss of its foam.
        sea: layer(g => {
            const wash = gain(0.3);
            lfo(0.09, 0.13, wash.gain);
            lfo(0.151, 0.08, wash.gain);
            src(0.9).connect(filter('lowpass', 520)).connect(wash).connect(g);
            const hiss = gain(0.04);
            lfo(0.113, 0.028, hiss.gain);
            src(1.1).connect(filter('bandpass', 2600, 0.5)).connect(hiss).connect(g);
        }),
        // The engines, felt more than heard: low notes with a slow throb.
        engine: layer(g => {
            const throb = gain(0.14);
            lfo(1.9, 0.02, throb.gain);
            const low = filter('lowpass', 300);
            osc('sine', 46.2).connect(gain(0.5)).connect(low);
            osc('sine', 92.9).connect(gain(0.3)).connect(low);
            osc('triangle', 138.6).connect(gain(0.1)).connect(low);
            src(0.7).connect(filter('lowpass', 110)).connect(gain(0.5)).connect(low);
            low.connect(throb).connect(g);
        }),
        // The wind over the open decks, never quite steady.
        wind: layer(g => {
            const band = filter('bandpass', 520, 1.1);
            lfo(0.07, 170, band.frequency);
            lfo(0.23, 90, band.frequency);
            const blow = gain(0.34);
            lfo(0.13, 0.15, blow.gain);
            lfo(0.31, 0.07, blow.gain);
            src(1).connect(band).connect(blow).connect(g);
        }),
        // Inside: the ventilation's hush.
        air: layer(g => src(0.8).connect(filter('highpass', 180)).connect(filter('lowpass', 850)).connect(gain(0.07)).connect(g)),
        // Water in a pool, lapping at its side.
        water: layer(g => {
            const lap = gain(0.2);
            lfo(0.7, 0.1, lap.gain);
            lfo(1.13, 0.065, lap.gain);
            const band = filter('bandpass', 950, 1);
            lfo(0.43, 260, band.frequency);
            src(1.2).connect(band).connect(lap).connect(g);
        }),
    };
}

function ambience(levels) {
    const a = audio();
    if (!a) return;
    if (!a.layers) startAmbience(a);
    const now = a.ctx.currentTime;
    for (const [name, node] of Object.entries(a.layers)) {
        const v = Math.max(0, Math.min(1.5, levels[name] ?? 0));
        if (a.offline) node.gain.value = v;
        else node.gain.setTargetAtTime(v, now, 0.5);
    }
}

// --- What the game calls --------------------------------------------------------------------------------

export const sfx = {
    unlock: () => audio(),
    // The whole sound held where it is while the game is paused (src/pause.js), and let go.
    freeze(on) {
        frozen = on;
        if (!live) return;
        if (on) live.ctx.suspend?.().catch(() => {});
        else live.ctx.resume?.().catch(() => {});
    },
    // (Only for an effect whose first argument is its length in seconds.)
    hold: (name, ...args) => play(name, args, true),
    at(x, y, route = speaking, free = false) {
        nextPos = { x, y, route, free };
        return sfx;
    },
    speaker(route) {
        speaking = route ?? null;
    },
    listen(x, y, deckOf = null, route = null, between = null) {
        ear.x = x;
        ear.y = y;
        ear.set = true;
        ear.deckOf = deckOf;
        ear.deck = deckOf ? deckOf(y) ?? null : null;
        ear.route = route;
        ear.between = between;
    },
    ambience,
    get muted() {
        return muted;
    },
    get enabled() {
        return enabled;
    },
    get running() {
        return !!live && live.ctx.state === 'running';
    },
    toggle() {
        muted = !muted;
        localStorage.setItem(KEY, muted ? 'off' : 'on');
        if (live) live.master.gain.setTargetAtTime(muted ? 0 : SOUND.volume, live.ctx.currentTime, 0.03);
        if (!muted) sfx.soundOn();
        return muted;
    },
    // A recording looped at her ear (through the master: M mutes it) until `stop()`, faded in over `fadeIn` s and out in
    // 0.08 s. Not loaded yet, it starts once it is, unless stopped by then. `part`: only a part of it, round and round, s (a seamless
    // loop kept with its own end before it and its beginning after it: the coding puts a little silence at a recording's head).
    // `level(v)`: its gain from now on (Le Bistro's violinist, by how near she is).
    loop(url, gain = 1, fadeIn = 0.2, part = null) {
        const r = recording(url);
        let src = null, g = null, stopped = false;
        const start = buf => {
            const a = audio();
            if (stopped || !buf || !a || a.offline) return;
            const t = a.ctx.currentTime;
            src = a.ctx.createBufferSource();
            src.buffer = buf;
            src.loop = true;
            g = a.ctx.createGain();
            g.gain.setValueAtTime(0, t);
            g.gain.linearRampToValueAtTime(gain, t + fadeIn);
            src.connect(g).connect(a.master);
            if (part) Object.assign(src, { loopStart: part.from, loopEnd: part.from + part.length });
            src.start(t, part?.from ?? 0);
            looping.add(url);
        };
        if (r.buf) start(r.buf); else r.wait?.then(start);
        return {
            get gain() { return gain; },
            level(v) {
                gain = v;
                if (g && src) g.gain.setTargetAtTime(v, g.context.currentTime, 0.08);
            },
            stop() {
                stopped = true;
                looping.delete(url);
                if (!src) return;
                const t = g.context.currentTime;
                g.gain.cancelScheduledValues(t);
                g.gain.setValueAtTime(g.gain.value, t);
                g.gain.linearRampToValueAtTime(0, t + 0.08);
                src.stop(t + 0.1);
                src = null;
            },
        };
    },
    // How much of a recording at (x, y) reaches her ears, 0 to 1: whole within `full` px, none from `from` on, through a shut door or a
    // wall as the effects are (one muffles it, two silence it), from her own deck only.
    reaches(x, y, full, from) {
        if (!ear.set) return 0;
        const deck = ear.deck !== null ? ear.deckOf(y) : null, way = ear.between?.({ x, y }) ?? null;
        if ((deck !== null && deck !== ear.deck && !way?.across) || way?.walls >= 2) return 0;
        const k = 1 - Math.max(0, Math.min(1, (Math.abs(x - ear.x) - full) / (from - full)));
        return k * k * (way?.walls === 1 ? SOUND.muffle.level : 1);
    },
    // (Fetched ahead, so that it is ready when asked for: as she nears the thing that plays it.)
    preload: url => { recording(url); },
    // (What recordings are playing now, for the tests.)
    get looping() {
        return [...looping];
    },
    counts,
    log,
    played,
    get playedCount() {
        return playedN;
    },
    get muffledCount() {
        return muffledN;
    },
    // For the tools: the effects by group, and one of them (or the ambience at some levels)
    // rendered to samples.
    groups: Object.fromEntries(Object.entries(GROUPS).map(([k, v]) => [k, Object.keys(v)])),
    layers: ['sea', 'engine', 'wind', 'air', 'water'],
    // (An effect that takes something is shown on the soundboard once for each of these.)
    demos: {
        land: [['carpet'], ['deck'], ['metal'], ['duct']],
        step: [['carpet'], ['deck'], ['metal'], ['duct'], ['stair'], ['crawl']],
        horn: [[3], [0.5]],
        piano: [[0], [1], [2], [3]], pianoSong: [[0], [1], [2], [3]],
        hum: [[0], [1], [2]],
        washie: [[0, 'alone'], [0, 'duet'], [0, 'loud'], [0, 'head']],
    },
    async render(name, args = [], seconds = 2, rate = 44100) {
        const ctx = new OfflineAudioContext(2, Math.ceil(seconds * rate), rate);
        // (A recorded one is loaded first.)
        if (name === 'washie') {
            const r = recording(WASHIE_TAKES[args[1] ?? 'alone']);
            r.buf ??= await ctx.decodeAudioData(await (await fetch(WASHIE_TAKES[args[1] ?? 'alone'])).arrayBuffer());
        }
        off = chain(ctx, true);
        try {
            if (name === 'ambience') ambience(args[0] || {});
            else play(name, args);
        } finally {
            off = null;
        }
        const buf = await ctx.startRendering();
        return [buf.getChannelData(0), buf.getChannelData(1)];
    },
};
for (const name of Object.keys(SOUNDS)) sfx[name] = (...args) => play(name, args);
