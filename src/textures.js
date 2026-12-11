// Placeholder sprites, drawn from text pixel maps at boot. They exist so the ship is playable and
// tunable before the real pixel art is made (§2.1); swap them out, don't polish them. Bumbusik
// herself is real art now: assets/sprites/her.png, built by tools/build_sprites.py.

const PALETTE = {
    k: '#2a1f1d', // hair
    s: '#f3cfb6', // skin
    e: '#f2c14e', // earring, epaulettes, gold
    w: '#ffffff', // blouse
    g: '#d9dee5', // blouse shading
    r: '#c8343f', // neck scarf
    n: '#1d2b53', // skirt
    b: '#14161c', // shoes
    o: '#f28c28', // tangerine
    O: '#d9711a',
    l: '#4c9a2a', // leaf
    c: '#9a6a3a', // crate
    C: '#7a5028',
    d: '#5b6470', // dark grey
    m: '#9aa3ad', // mid grey
    p: '#c9ced3', // pale grey
    u: '#2f9bd6', // blue light
    R: '#e04848', // life ring red
    W: '#f4f4f4',
    y: '#3fbf5f', // green light
    G: '#b8f5c4', // green light highlight
    Y: '#ffd98a', // warm cabin light
    L: '#fff1c9',
    t: '#b9ad97', // background furniture, muted
    T: '#a39780',
    D: '#33373e', // inside an escape trunk
    M: '#6c737c',
    a: '#f28c28', // trunk arrow lamp, lit
    A: '#ffd98a',
    Z: '#ab947a', // the elevators' bronze doors
    z: '#966c6c',
    q: 'rgba(170, 220, 240, 0.35)', // glass
    Q: 'rgba(220, 245, 255, 0.6)',
};

const SPRITES = {
    crate: [
        'CCCCCCCCCCCCCCCC',
        'CccccccccccccccC',
        'CcCccccccccccCcC',
        'CccCccccccccCccC',
        'CcccCccccccCcccC',
        'CccccCccccCccccC',
        'CcccccCccCcccccC',
        'CccccccCCccccccC',
        'CccccccCCccccccC',
        'CcccccCccCcccccC',
        'CccccCccccCccccC',
        'CcccCccccccCcccC',
        'CccCccccccccCccC',
        'CcCccccccccccCcC',
        'CccccccccccccccC',
        'CCCCCCCCCCCCCCCC',
    ],
    // A small side table, background furniture (muted, so it never reads as something to stand on).
    sidetable: [
        'TTTTTTTTTTTTTTTTTTTT',
        'tttttttttttttttttttt',
        'tttttttttttttttttttt',
        ...Array(18).fill('..t..............t..'),
        '..T..............T..',
    ],
};

// Crew cabin door, 28x74: sized to her, like every human-scale thing on board (§2.1). Closed until
// she passes it; activated, it stands ajar with warm light spilling out of the cabin, so an active
// checkpoint reads from across the deck (§5.5).
function doorRows(open) {
    const rows = [];
    for (let y = 0; y < 74; y++) {
        let row = '';
        for (let x = 0; x < 28; x++) {
            const frame = x <= 1 || x >= 26 || y <= 1;
            if (frame) row += 'd';
            else if (open && x <= 9) row += x >= 8 ? 'L' : 'Y';                                                             // lit gap
            else if (y >= 11 && y <= 16 && x >= 13 && x <= 22) row += y === 11 || y === 16 || x === 13 || x === 22 ? 'm' : 'W'; // number plate
            else if (y >= 37 && y <= 38 && x >= (open ? 12 : 19) && x <= (open ? 14 : 23)) row += 'd';                     // handle
            else row += open && x === 10 ? 'm' : 'p';                                                                         // door edge
        }
        rows.push(row);
    }
    return rows;
}

// An escape trunk's door, open (§5.1): the leaf swung out to one side, and the ladder in the dark
// shaft behind it. Closed, it is the plain crew door.
export const TRUNK_INSIDE = { x0: 5, x1: 26, y0: 2 }; // the doorway she shows through, door-local
function trunkOpenRows() {
    const rows = [];
    for (let y = 0; y < 74; y++) {
        let row = '';
        for (let x = 0; x < 28; x++) {
            if (x <= 1 || x >= 26 || y <= 1) row += 'd';                     // frame
            else if (x <= 4) row += x === 4 ? 'm' : 'p';                     // the leaf, edge-on
            else if (x === 8 || x === 23) row += 'M';                        // ladder rails
            else if (x > 8 && x < 23 && y % 9 === 5) row += 'm';             // rungs
            else row += 'D';
        }
        rows.push(row);
    }
    return rows;
}

// Arrow lamps above a trunk door, 9x7: amber when she can go that way, grey when she can't.
function arrowRows(up, lit) {
    const rows = [];
    for (let y = 0; y < 7; y++) {
        let row = '';
        for (let x = 0; x < 9; x++) {
            const corner = (x === 0 || x === 8) && (y === 0 || y === 6);
            const step = up ? y - 2 : 4 - y;                                  // 0 at the arrow's tip
            if (corner) row += '.';
            else if (x === 0 || x === 8 || y === 0 || y === 6) row += 'd';
            else if (step >= 0 && step <= 2 && Math.abs(x - 4) <= step) row += lit ? (step === 0 ? 'A' : 'a') : 'm';
            else row += 'D';
        }
        rows.push(row);
    }
    return rows;
}

// A card reader beside a locked door, 6x10; its light is tinted to the card's colour (§6.2).
const READER = ['dddddd', 'dppppd', 'dWWWWd', 'dWWWWd', 'dppppd', 'dpddpd', 'dppppd', 'dppppd', 'dppppd', 'dddddd'];

// Elevators (§5.1). A doorway is 36x74, closed by two 18px leaves that slide apart (the scene crops
// them, so they are plain all the way across).
function grid(w, h, pick) {
    const rows = [];
    for (let y = 0; y < h; y++) {
        let row = '';
        for (let x = 0; x < w; x++) row += pick(x, y);
        rows.push(row);
    }
    return rows;
}

// The brass frame round a core elevator's doorway, 40x76 (the user's photos).
const liftFrameRows = () => grid(40, 76, (x, y) => (x <= 1 || x >= 38 || y <= 1 ? (y === 0 || x === 0 || x === 39 ? 'C' : 'e') : '.'));
// Inside the car, lit: warm walls and a handrail.
const liftCarRows = () => grid(36, 74, (x, y) => (y === 44 || y === 45 ? 'm' : y < 3 ? 'L' : 'Y'));
// Bronze leaves, brushed in vertical strokes.
const liftLeafRows = () => grid(18, 74, (x, y) => (y === 0 || y === 73 ? 'C' : x % 6 === 2 ? 'z' : 'Z'));

// The glass car, 64x80, about a 2 m cylinder at her scale (the user's photos): a slim steel frame,
// a roof, and glass all round, its curve caught in two highlights. Its floor is the bottom 3 rows,
// sitting just under the deck's floor line. Its doors are two 30px glass leaves.
// (Since 2026-12-11 the atrium's two glass cars are generated, tools/build_atrium.py: `atrium-car`, its doors two 26 px
// leaves, `atrium-leaf`. The car and the leaf drawn here are no longer used.)
export const GLASS_LEAF = 26;
const glassCarRows = () => grid(64, 80, (x, y) => {
    if (y <= 2 || y >= 77) return 'd';
    if (x <= 1 || x >= 62) return 'm';
    return x === 8 || x === 9 || x === 54 ? 'Q' : 'q';
});
const glassLeafRows = () => grid(GLASS_LEAF, 74, (x, y) => (y === 0 ? 'm' : x === 15 ? 'Q' : 'q'));

const LAMP = {
    off: ['.dddddd.', 'dmmmmmmd', 'dmmmmmmd', '.dddddd.'],
    on: ['.dddddd.', 'dGyyyyGd', 'dyyyyyyd', '.dddddd.'],
    // On a balcony's ceiling (the user, 2026-12-10): flat against the ceiling, its dome hanging under it by the back wall.
    ceilingOff: ['dddddddd', 'dmmmmmmd', '.dmmmmd.', '..dddd..'],
    ceilingOn: ['dddddddd', 'dGyyyyGd', '.dyyyyd.', '..dddd..'],
};

// The tangerine (docs/plan-three-uses.md §1.7): PixelLab's (pixen, job bd5fec36), chosen by the
// user from five on 2026-11-16 and made 10 px by taking two rows and two columns out of its peel,
// its colours put on Resurrect 64 by hand. Its own colours, so that the letters mean what they do
// here. The fruit fills rows 2 to 9 under its leaves: its middle is at (5, 6).
const FRUIT_PALETTE = {
    K: '#2e222f', // outline
    o: '#fb6b1d', // peel
    O: '#ea4f36', // peel in shade
    h: '#fdcbb0', // highlight
    l: '#239063', // leaf
    L: '#165a4c', // leaf in shade
    y: '#fbb954', // the fruit inside, where it is bitten
};
const FRUIT = {
    tangerine: [
        '....K.KK..',
        '...KlKllK.',
        '..KollLK..',
        '.KoooooOK.',
        'KoohhooOOK',
        'KohoooooOK',
        'KOoOoooOOK',
        '.KOOOOOOK.',
        '..KOOOOK..',
        '...KKKK...',
    ],
    // Bitten into (someone eating one: src/world/people.js `eat`), then half of it: its leaves
    // gone with the peel, the bite showing the fruit inside.
    'tangerine-bit1': [
        '..........',
        '..........',
        '..KKK.....',
        '.KoooK....',
        'KoohhyK...',
        'KohooyyKK.',
        'KOoOoooyOK',
        '.KOOOOOOK.',
        '..KOOOOK..',
        '...KKKK...',
    ],
    'tangerine-bit2': [
        '..........',
        '..........',
        '..........',
        '..........',
        '..........',
        'KyyyyyyyyK',
        'KOoOoooOOK',
        '.KOOOOOOK.',
        '..KOOOOK..',
        '...KKKK...',
    ],
    // Cut halfway through by the Photo Studio's Viking's axe (src/world/viking.js), the blade in it from the left: the
    // fruit inside showing along the cut (approved in his preview, 2026-12-02). Mirrored facing the other way.
    'tangerine-cut': [
        '....K.KK..',
        '...KlKllK.',
        '..KollLK..',
        '.KoooooOK.',
        'KyyhhooOOK',
        'yyyyyoooOK',
        'KyyOoooOOK',
        '.KOOOOOOK.',
        '..KOOOOK..',
        '...KKKK...',
    ],
};

function paint(ctx, rows, ox = 0, oy = 0, palette = PALETTE) {
    rows.forEach((row, y) => {
        [...row].forEach((ch, x) => {
            if (ch === '.' || !palette[ch]) return;
            ctx.fillStyle = palette[ch];
            ctx.fillRect(ox + x, oy + y, 1, 1);
        });
    });
}

function makeSingle(scene, key, rows, palette) {
    const tex = scene.textures.createCanvas(key, rows[0].length, rows.length);
    paint(tex.getContext(), rows, 0, 0, palette);
    tex.refresh();
}

export function makeTextures(scene) {
    for (const [key, rows] of Object.entries(SPRITES)) makeSingle(scene, key, rows);
    for (const [key, rows] of Object.entries(FRUIT)) makeSingle(scene, key, rows, FRUIT_PALETTE);
    makeSingle(scene, 'door', doorRows(false));
    makeSingle(scene, 'door-on', doorRows(true));
    makeSingle(scene, 'lamp', LAMP.off);
    makeSingle(scene, 'lamp-on', LAMP.on);
    makeSingle(scene, 'lamp-ceiling', LAMP.ceilingOff);
    makeSingle(scene, 'lamp-ceiling-on', LAMP.ceilingOn);
    makeSingle(scene, 'trunk-open', trunkOpenRows());
    for (const up of [true, false]) {
        makeSingle(scene, `arrow-${up ? 'up' : 'down'}`, arrowRows(up, false));
        makeSingle(scene, `arrow-${up ? 'up' : 'down'}-on`, arrowRows(up, true));
    }
    makeSingle(scene, 'reader', READER);
    makeSingle(scene, 'lift-frame', liftFrameRows());
    makeSingle(scene, 'lift-car', liftCarRows());
    makeSingle(scene, 'lift-leaf', liftLeafRows());
    makeSingle(scene, 'glass-car', glassCarRows());
    makeSingle(scene, 'glass-leaf', glassLeafRows());

    // Soft round glow, used behind the lit checkpoint lamp.
    const glow = scene.textures.createCanvas('glow', 32, 32);
    const gctx = glow.getContext();
    const rad = gctx.createRadialGradient(16, 16, 0, 16, 16, 16);
    rad.addColorStop(0, 'rgba(120, 255, 150, 0.9)');
    rad.addColorStop(1, 'rgba(120, 255, 150, 0)');
    gctx.fillStyle = rad;
    gctx.fillRect(0, 0, 32, 32);
    glow.refresh();

    // Sky: a vertical gradient strip, stretched across the world.
    const sky = scene.textures.createCanvas('sky', 4, 256);
    const sctx = sky.getContext();
    const grad = sctx.createLinearGradient(0, 0, 0, 256);
    grad.addColorStop(0, '#5fb8f0');
    grad.addColorStop(1, '#cdeeff');
    sctx.fillStyle = grad;
    sctx.fillRect(0, 0, 4, 256);
    sky.refresh();

    // Sea: a tile of small waves, scrolled to show the ship under way.
    const sea = scene.textures.createCanvas('sea', 32, 32);
    const wctx = sea.getContext();
    wctx.fillStyle = '#2a7fbf';
    wctx.fillRect(0, 0, 32, 32);
    wctx.fillStyle = '#3f95d1';
    wctx.fillRect(0, 0, 32, 3);
    wctx.fillStyle = '#7cc3ee';
    for (const [x, y, w] of [[2, 0, 6], [18, 1, 5], [10, 9, 4], [25, 14, 5], [4, 21, 3], [16, 27, 4]]) {
        wctx.fillRect(x, y, w, 1);
    }
    sea.refresh();

    // Small white square for particles.
    const dot = scene.textures.createCanvas('dot', 2, 2);
    dot.getContext().fillStyle = '#ffffff';
    dot.getContext().fillRect(0, 0, 2, 2);
    dot.refresh();
}
