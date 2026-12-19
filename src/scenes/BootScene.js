import { PLAYER, BUMBOT, THROW, GAG_CELL, BOOKS, DESK_THINGS, BED_THINGS, SHRUG, PROBE, QUIET, STAGE, SWIM, TOWELS, VERBS } from '../config.js';
import { makeTextures } from '../textures.js';

// The people's sheet from its parts (tools/build_people.py, `ROWS`): one texture `people` of several sources, frame n
// in part n / (cols x rows) at its place there, numbered as one spritesheet's frames were, so that nothing that plays
// a person's frames knows of the parts. Each part's own texture is let go once its picture is taken.
function peopleSheet(scene) {
    const meta = scene.cache.json.get('people-meta'), T = scene.textures, cell = meta.cell, cols = meta.cols;
    const per = cols * meta.rows;
    const pics = meta.sheets.map((_file, n) => T.get(`people-part-${n}`).getSourceImage());
    meta.sheets.forEach((_file, n) => T.remove(`people-part-${n}`));
    const tex = T.create('people', pics);              // (no size given: each part keeps its own)
    tex.add('__BASE', 0, 0, 0, pics[0].width, pics[0].height);
    pics.forEach((pic, n) => {
        for (let i = 0; i < cols * Math.floor(pic.height / cell); i++) {
            tex.add(n * per + i, n, (i % cols) * cell, Math.floor(i / cols) * cell, cell, cell);
        }
    });
}

export class BootScene extends Phaser.Scene {
    constructor() {
        super('boot');
    }

    preload() {
        // Relative paths only: on GitHub Pages the game lives under /<repo>/ (§7.2).
        this.load.tilemapTiledJSON('ship', 'maps/ship.json');
        // The plan's world (tools/population.py through the map builder): rooms, people, things.
        this.load.json('world', 'maps/world.json');
        // (The shapes of what she can use inside a room, for its pulse and its wash at rest: tools/build_use_shapes.py.)
        this.load.json('use-shapes', 'assets/ship/rooms/use-shapes.json');
        // Its rooms that are drawn (tools/draw_rooms.py); the others the game draws bare.
        this.load.once('filecomplete-json-world', (_key, _type, world) => {
            for (const r of world.rooms) if (r.art) this.load.image(`room-${r.id}`, `assets/ship/rooms/${r.id}.png`);
            // (What of a room's picture is in front of the things lying in it: a bowl's side.)
            for (const r of world.rooms) if (r.front) this.load.image(`room-${r.id}-front`, `assets/ship/rooms/${r.id}-front.png`);
            // (What of a room is in front of her while she stands on its bed: the maid's cabin's swan.)
            for (const e of world.ents) if (e.kind === 'platform' && e.front) this.load.image(`room-${e.front}`, `assets/ship/rooms/${e.front}.png`);
        });
        this.load.image('tiles', 'assets/tiles/placeholder.png');
        this.load.atlas('shipart', 'assets/ship/ship.png', 'assets/ship/ship.json');
        this.load.atlas('livery', 'assets/ship/livery.png', 'assets/ship/livery.json');
        // The sea's blue by depth, from which src/sea.js draws its surface (tools/build_sea.py).
        this.load.json('sea-meta', 'assets/ship/sea/sea.json');
        // A one-way glass door's open leaf, its push bar across it (assets/source/ship/pushbar/).
        this.load.image('door-glass-pushbar', 'assets/ship/door-glass-pushbar.png');
        // (The vase's tray, generated: assets/source/things/tray-vase/, the user's A, 2026-12-11.)
        this.load.image('tray-18', 'assets/ship/tray-18.png');
        // (The tea's tray, generated: assets/source/things/tray-tea/, the user's A, 2026-12-12; loaded as the texture the tea's
        // load asks for, `tray-22`.)
        this.load.image('tray-22', 'assets/ship/tray-tea.png');
        // (The wedding cake's tray, silver with a lace doily, generated: assets/source/things/tray-cake/, the user's 12T, 2026-12-17.)
        this.load.image('tray-cake', 'assets/ship/tray-cake.png');
        // (And its fall: tools/build_cake_fall.py.)
        // (The party's walk into the chapel: tools/build_wedding.py, src/world/wedding.js.)
        this.load.spritesheet('wedding', 'assets/ship/wedding.png', { frameWidth: 112, frameHeight: 84 });
        this.load.json('wedding-meta', 'assets/ship/wedding.json');
        // (The ceremony in the Chapel: tools/build_ceremony.py, src/world/ceremony.js.)
        this.load.spritesheet('shuffle', 'assets/ship/shuffle.png', { frameWidth: 112, frameHeight: 96 });
        this.load.json('shuffle-meta', 'assets/ship/shuffle.json');
        this.load.image('shuffle-disc', 'assets/ship/shuffle-disc.png');
        this.load.spritesheet('ceremony', 'assets/ship/ceremony.png', { frameWidth: 128, frameHeight: 104 });
        this.load.json('ceremony-meta', 'assets/ship/ceremony.json');
        this.load.spritesheet('bouquet', 'assets/ship/bouquet.png', { frameWidth: 15, frameHeight: 15 });
        this.load.image('heart-small', 'assets/ship/heart-small.png');
        this.load.spritesheet('cake-fall', 'assets/ship/cake-fall.png', { frameWidth: 96, frameHeight: 80 });
        this.load.image('door-glass-oneway-edge', 'assets/ship/door-glass-oneway-edge.png');
        // (A "Do Not Disturb" door shut with its sign on the lever's mount, and the sign alone, on the balconies'
        // partitions: `assets/source/ship/dnd-hanger/`.)
        this.load.image('door-cabin-dnd', 'assets/ship/door-cabin-dnd.png');
        this.load.image('dnd-hanger', 'assets/ship/dnd-hanger.png');
        for (const n of [1, 3, 7, 9]) this.load.image(`lifeboat-${n}`, `assets/ship/lifeboat-${n}.png`);
        this.load.image('lifeboat-round', 'assets/ship/lifeboat-round.png');   // (number 5, the one she goes into)
        // (The promenade and the boat walkway, strips the length of them and their pieces: tools/build_promenade.py, 2026-12-17.)
        for (const k of ['back', 'walk', 'front', 'column', 'opening', 'ladder', 'ladder-low']) this.load.image(`prom-${k}`, `assets/ship/promenade/${k}.png`);
        this.load.json('promenade-layout', 'assets/ship/promenade/promenade.json');
        this.load.image('tender', 'assets/ship/tender.png');
        // (The atrium's double staircase and its two glass lifts, tools/build_atrium.py, in their own colours.)
        for (const k of ['stairs-back', 'stairs-front', 'pier', 'tubes', 'car', 'car-front', 'leaf']) this.load.image(`atrium-${k}`, `assets/ship/atrium/${k}.png`);
        // (The atrium's walls, columns and Guest Services' counter, the same builder: the user's visual overhaul, 2026-12-12.)
        for (const k of ['wall-5', 'wall-6', 'wall-7', 'wall-upper', 'glass-6', 'glass-7', 'column', 'counter']) this.load.image(`atrium-${k}`, `assets/ship/atrium/${k}.png`);
        this.load.json('atrium-walls', 'assets/ship/atrium/walls.json');
        // (Bliss's room, its stage's lamps' lenses and its disco ball, tools/build_bliss.py: the user's, 2026-12-15.)
        for (const k of ['room', 'lens', 'ball']) this.load.image(`bliss-${k}`, `assets/ship/bliss/${k}.png`);
        this.load.json('bliss', 'assets/ship/bliss/bliss.json');
        // (The rooms whose back is one still picture, src/world/roompicture.js: the Excursion Hall's, tools/build_excursion.py, the
        // Four Seasons', tools/build_seasons.py, the Seven Seas', tools/build_sevenseas.py, deck 11's aerobics studio's,
        // tools/build_aerobics.py, its gym's, tools/build_gym.py, Champs Bar's, tools/build_champs.py, and Le Bistro's and Los Lobos',
        // tools/build_restaurants.py, Cagney's, tools/build_cagneys.py, the Sushi Bar's, tools/build_sushi.py, Teppanyaki's, tools/build_teppanyaki.py,
        // deck 6's Internet Cafe's, tools/build_cafe6.py, deck 7's Tradewinds', tools/build_tradewinds.py, its Art Gallery's, tools/build_artgallery.py, and deck 4's gangway lobby's, tools/build_gangway.py.)
        for (const id of ['excursion', 'seasons', 'sevenseas', 'aerobics', 'gym', 'champs', 'bistro', 'lobos', 'cagneys', 'sushi', 'teppanyaki', 'cafe6', 'tradewinds', 'artgallery', 'gangway', 'casino']) {
            this.load.image(`${id}-room`, `assets/ship/${id}/room.png`);
            this.load.json(id, `assets/ship/${id}/${id}.json`);
        }
        // (The stair and lift halls: their back, the lift's car, frame and doors, the flights, the pictures: tools/build_halls.py, the
        // user's, 2026-12-17.)
        this.load.image('halls-room', 'assets/ship/halls/hall.png');
        for (const k of ['lift-car', 'lift-frame', 'lift-leaf-l', 'lift-leaf-r', 'flight-up-back', 'flight-up-front', 'flight-up-front-top', 'flight-down-back', 'flight-down-front', 'flight-down-front-top']) this.load.image(k, `assets/ship/halls/${k}.png`);
        this.load.atlas('halls-art', 'assets/ship/halls/art.png', 'assets/ship/halls/art.json');
        this.load.json('halls', 'assets/ship/halls/halls.json');
        // (The Spinnaker Lounge's room, its counter and its stage's lamps' lenses, tools/build_spinnaker.py: the user's, 2026-12-15.)
        for (const k of ['room', 'counter', 'lens']) this.load.image(`spinnaker-${k}`, `assets/ship/spinnaker/${k}.png`);
        this.load.json('spinnaker', 'assets/ship/spinnaker/spinnaker.json');
        this.load.image('rescue-boat', 'assets/ship/rescue-boat.png');
        this.load.image('crate-galley', 'assets/ship/crate-galley.png');
        // (The Photo Gallery's cat photo, whole framed photos a frame: tools/build_cat_photo.py.)
        this.load.spritesheet('cat-photo', 'assets/ship/cat-photo.png', { frameWidth: 26, frameHeight: 25 });
        this.load.json('cat-photo', 'assets/ship/cat-photo.json');
        // Her burnt gag at the coffee station (tools/build_coffee_burn.py; the frame's size is its json's `w`, `h`).
        this.load.spritesheet('coffee-burn', 'assets/ship/coffee-burn.png', { frameWidth: 53, frameHeight: 63 });
        this.load.json('coffee-burn', 'assets/ship/coffee-burn.json');
        // The ice cream cone's fall at the soft serve machine (tools/build_cone_fall.py), and the cone the gull pulls out of it.
        this.load.spritesheet('cone-fall', 'assets/ship/cone-fall.png', { frameWidth: 26, frameHeight: 33 });
        this.load.json('cone-fall', 'assets/ship/cone-fall.json');
        this.load.image('load-wafer', 'assets/ship/cone-wafer.png');
        // The holders of the bars of what melts, cools or sways in her hands (tools/build_bars.py).
        for (const n of ['icecream', 'coffee', 'tea', 'cake']) this.load.image(`bar-${n}`, `assets/ship/bars/${n}.png`);
        this.load.json('bars', 'assets/ship/bars/bars.json');
        this.load.image('wedding-rail', 'assets/ship/wedding-rail.png');       // (deck 11's handrail dressed: assets/source/things/tries/wedding-rail/make.py)
        for (const n of ['glass', 'arrows']) this.load.image(`auction-box-${n}`, `assets/ship/auction-box-${n}.png`);   // (deck 7's auction boxes: assets/source/things/tries/auction-crates/mend.py)   // (the galley's crate: assets/source/things/tries/crate-galley/make.py)
        // The funnel's top: the horn on its post, its cord, the engineer's toolbox (tools/build_funnel_top.py).
        for (const n of ['horn', 'cord-rope', 'cord-handle', 'toolbox', 'telescope']) this.load.image(`funnel-${n}`, `assets/ship/funnel-top/${n}.png`);
        this.load.json('funnel-top', 'assets/ship/funnel-top/funnel-top.json');
        // (The horn's scene remade, 2026-11-27: the officer's and the old lady's own clips, tools/build_horn.py.)
        this.load.spritesheet('horn-clips', 'assets/ship/horn/clips.png', { frameWidth: 96, frameHeight: 112 });
        this.load.json('horn-clips-meta', 'assets/ship/horn/clips.json');
        // Her climb up the kids' pool's slide and her ride down it (tools/build_slide_ride.py).
        this.load.spritesheet('slide-ride', 'assets/ship/slide/ride.png', { frameWidth: 128, frameHeight: 128 });
        this.load.json('slide-ride-meta', 'assets/ship/slide/ride.json');
        // Her playing at the Spinnaker's piano (tools/build_piano_play.py).
        this.load.spritesheet('piano-play', 'assets/ship/piano/play.png', { frameWidth: 128, frameHeight: 128 });
        this.load.json('piano-play-meta', 'assets/ship/piano/play.json');
        // Guest Services' letters (tools/build_guest_services.py; src/world/guestservices.js).
        this.load.spritesheet('guest-give', 'assets/ship/guest-services/give.png', { frameWidth: 128, frameHeight: 96 });
        this.load.spritesheet('guest-tap', 'assets/ship/guest-services/tap.png', { frameWidth: 96, frameHeight: 96 });
        this.load.image('guest-envelope', 'assets/ship/guest-services/envelope.png');
        for (const l of ['husband-en', 'husband-ua', 'en', 'ua', 'vase', 'sunset']) this.load.image(`guest-letter-${l}`, `assets/ship/guest-services/letter-${l}.png`);
        this.load.json('guest-services', 'assets/ship/guest-services/guest.json');
        // The lighting booth's bar of lamps (tools/build_lamp_bar.py).
        this.load.image('lampbar-truss', 'assets/ship/lamp-bar/truss.png');
        this.load.spritesheet('lampbar-lamps', 'assets/ship/lamp-bar/lamps.png', { frameWidth: 22, frameHeight: 35 });
        this.load.spritesheet('lampbar-beams', 'assets/ship/lamp-bar/beams.png', { frameWidth: 34, frameHeight: 60 });
        this.load.spritesheet('lampbar-press', 'assets/ship/lamp-bar/press.png', { frameWidth: 96, frameHeight: 96 });
        this.load.json('lampbar', 'assets/ship/lamp-bar/lamp-bar.json');
        // Deck 11's giant chess pieces (tools/build_chess.py); the black pawn, the one she pushes, is `chess-pawn`.
        for (const n of ['rook-w', 'knight-w', 'queen-b', 'rook-b']) this.load.image(`chess-${n}`, `assets/ship/chess/${n}.png`);
        this.load.image('chess-pawn', 'assets/ship/chess/pawn-b.png');
        // (The white king, standing in its first frame, lying in its last.)
        this.load.spritesheet('chess-king', 'assets/ship/chess/king-fall.png', { frameWidth: 64, frameHeight: 64 });
        this.load.json('chess-king-meta', 'assets/ship/chess/king-fall.json');
        // Deck 11's hot tub: her soak in it and its bubbling water (tools/build_hot_tub.py).
        this.load.spritesheet('hot-tub-her', 'assets/ship/hot-tub/her.png', { frameWidth: 128, frameHeight: 128 });
        this.load.json('hot-tub-her-meta', 'assets/ship/hot-tub/her.json');
        // (Its frames named as the map's washed pieces, `<n>-w20` and `<n>` its full colours, so that it pulses as they do.)
        this.load.atlas('hot-tub-water', 'assets/ship/hot-tub/water.png', 'assets/ship/hot-tub/water.json');
        // The casino's jackpot machine: the pair, its lever, reels and lights, each frame `<n>-lt` washed as the pair is
        // and `<n>` in full colour, so that they pulse as the map's washed pieces do (tools/build_jackpot.py).
        // (The chip machine's reels and its player, the casino lady: `slot-reels`, `slot-lady`, src/world/chips.js.)
        for (const n of ['pair', 'lever', 'reels', 'lights', 'slot-reels', 'slot-lady']) this.load.atlas(`jackpot-${n}`, `assets/ship/jackpot/${n}.png`, `assets/ship/jackpot/${n}.json`);
        this.load.json('jackpot', 'assets/ship/jackpot/jackpot.json');
        for (const n of ['bag', 'handbag', 'duffel']) this.load.image(`lady-${n}`, `assets/ship/horn/lady-${n}.png`);
        // Deck 12's old lady, her mojito and her book (tools/build_oldlady.py).
        this.load.spritesheet('oldlady', 'assets/ship/oldlady/lady.png', { frameWidth: 132, frameHeight: 96 });
        this.load.json('oldlady-meta', 'assets/ship/oldlady/lady.json');
        this.load.image('load-mojito', 'assets/ship/oldlady/mojito.png');
        this.load.image('tray-mojito', 'assets/ship/oldlady/tray.png');
        this.load.image('mojito-empty', 'assets/ship/oldlady/mojito-empty.png');
        this.load.image('oldlady-book', 'assets/ship/oldlady/book.png');
        this.load.image('oldlady-book-lying', 'assets/ship/oldlady/book-lying.png');
        // The windsocks, limp, half filled and full (tools/build_windsock.py).
        for (const n of ['limp', 'half', 'full']) this.load.image(`windsock-${n}`, `assets/ship/windsock/${n}.png`);
        this.load.json('windsock', 'assets/ship/windsock/windsock.json');
        this.load.image('cabin-8206', 'assets/ship/cabin-8206.png');
        this.load.image('cabin-8206-bed', 'assets/ship/cabin-8206-bed.png');   // (the bed again, over her husband on the sofa)
        // (Her husband's near hand drawn again over her as they embrace at his table: `husband-raw/embrace/hand.py`.)
        for (const n of [1, 2]) this.load.image(`hug-hand-${n}`, `assets/sprites/hug-hand-${n}.png`);
        this.load.image('cabin-door-open', 'assets/ship/cabin-door-open.png');
        this.load.image('linen-room', 'assets/ship/linen-room.png');
        // The laundry chute (tools/build_laundry_chute.py): her going in at the linen room's hatch, the towel she comes
        // out of it with, and where each is.
        this.load.spritesheet('chute-in', 'assets/ship/chute/in.png', { frameWidth: 128, frameHeight: 128 });
        this.load.image('chute-towel', 'assets/ship/chute/towel.png');
        this.load.image('chute-dive', 'assets/ship/chute/dive.png');
        this.load.spritesheet('chute-towel-fall', 'assets/ship/chute/towel-fall.png', { frameWidth: 64, frameHeight: 64 });
        this.load.json('chute', 'assets/ship/chute/chute.json');
        // The linen room's laundry cart (she pushes it), the adjoining cabins' blanket fort (in front
        // of her), and what shows under the duct's grilles (tools/draw_rooms.py).
        this.load.image('fort', 'assets/ship/rooms/adjoin-fort.png');
        // The shaft from the linen room to deck 8 forward (tools/build_shaft.py), where each of its pictures stands.
        for (const what of ['strip', 'front', 'mouth', 'mouth-far', 'cover', 'cover-down', 'exit-grille', 'exit-hole', 'exit-hang']) this.load.image(`shaft-${what}`, `assets/ship/shaft/${what}.png`);
        this.load.json('shaft', 'assets/ship/shaft/shaft.json');
        // (The cover's fall off the mouth: a quarter turn in 13 squares of 42 px, `fall` in shaft.json.)
        this.load.spritesheet('shaft-cover-fall', 'assets/ship/shaft/cover-fall.png', { frameWidth: 42, frameHeight: 42 });
        // (The way out's grille swinging down on its hinge: `swing` in shaft.json.)
        this.load.spritesheet('shaft-exit-swing', 'assets/ship/shaft/exit-swing.png', { frameWidth: 48, frameHeight: 40 });
        // (Its fan, its spiders, and her in its gusts and with a spider in her hair: src/world/shaftwind.js.)
        this.load.spritesheet('shaft-fan', 'assets/ship/shaft/fan.png', { frameWidth: 28, frameHeight: 40 });
        this.load.spritesheet('shaft-spider', 'assets/ship/shaft/spider.png', { frameWidth: 14, frameHeight: 12 });
        this.load.spritesheet('her-shaft', 'assets/ship/shaft/her-shaft.png', { frameWidth: PLAYER.cell, frameHeight: PLAYER.cell });
        this.load.atlas('shaft-slide', 'assets/ship/shaft/slide.png', 'assets/ship/shaft/slide.json');
        // The linen room's pillows (near-catch 4; tools/build_linen_pillows.py): the stack in the cart and its scatter, in two
        // layers (those still in the cart, those in the air), and the four as they lie after; the frames' cells are in
        // their layout, cut by src/world/linen.js.
        for (const what of ['ride', 'free', 'near', 'far']) this.load.image(`linen-pillows-${what}`, `assets/ship/linen-pillows/${what}.png`);
        this.load.json('linen-pillows', 'assets/ship/linen-pillows/pillows.json');
        // The pool's scene (tools/build_pool.py): the drain's lever, the hatch in the tank's floor, the drain's grate, the
        // ladder's lower part, the ceiling panel in deck 10's hallway; where each stands.
        this.load.json('pool-layout', 'assets/ship/pool/pool.json');
        this.load.image('pool-lever-strip', 'assets/ship/pool/lever.png');
        for (const what of ['hatch-shut', 'hatch-back', 'hatch-lip', 'drain', 'ceiling-shut', 'ceiling-open', 'ladder-low']) {
            this.load.image(`pool-${what}`, `assets/ship/pool/${what}.png`);
        }
        // The Library's rope stand going over, near-catch 2 (tools/build_quiet.py): frames of 96 x 64; where they stand:
        // quiet.json.
        this.load.json('quiet-layout', 'assets/ship/quiet/quiet.json');
        // The Stardust's stage and near-catch 3's pieces (tools/build_stage.py): the stage's own picture, its valance
        // again, the hanging lamp, the hatch shut and open, the rival's clip (128 px frames), the flour (64 px).
        this.load.json('stage-layout', 'assets/ship/stage/stage.json');
        this.load.image('stage-back', 'assets/ship/stage/stage.png');
        this.load.image('stage-valance', 'assets/ship/stage/valance.png');
        this.load.image('stage-lamp', 'assets/ship/stage/lamp.png');
        this.load.image('stage-trap-shut', 'assets/ship/stage/trap-shut.png');
        this.load.image('stage-trap-open', 'assets/ship/stage/trap-open.png');
        // The Stardust Lounge's entrance, its portal and lit name (tools/build_marquee.py; the user, 2026-12-05).
        this.load.image('marquee', 'assets/ship/marquee.png');
        this.load.json('marquee-layout', 'assets/ship/marquee.json');
        // (The couple's dance at Bliss, her husband and she as one picture: tools/build_couple.py.)
        this.load.spritesheet('couple-dance', 'assets/ship/couple/dance.png', { frameWidth: 132, frameHeight: 100 });
        this.load.spritesheet('stage-snag', 'assets/ship/stage/snag.png', { frameWidth: 128, frameHeight: 128 });
        this.load.spritesheet('stage-puff', 'assets/ship/stage/puff.png', { frameWidth: 64, frameHeight: 64 });
        this.load.spritesheet('quiet-stand-fall', 'assets/ship/quiet/stand-fall.png', { frameWidth: 96, frameHeight: 64 });
        // The Seven Seas' pass, near-catch 1 (tools/build_pass.py): its counter, the plate of the lunch, the fruit bowl's
        // fall off the counter's end (frames of 96 x 64; where they stand: pass.json).
        this.load.json('pass-layout', 'assets/ship/pass/pass.json');
        this.load.image('pass-counter', 'assets/ship/pass/counter.png');
        this.load.image('pass-plate', 'assets/ship/pass/plate.png');
        this.load.spritesheet('pass-bowl-fall', 'assets/ship/pass/bowl-fall.png', { frameWidth: 96, frameHeight: 64 });
        // The bridge's forward end, near-catch 6 (tools/build_bridge.py): the alarm station (its button up and down, its
        // beacon lit), the escape hatch (collar, lid's frames, ladder), the officer's clips and Bumbot's climb, each a strip
        // of its pictures' whole canvases (where they stand: bridge.json).
        this.load.json('bridge-layout', 'assets/ship/bridge/bridge.json');
        this.load.image('bridge-station', 'assets/ship/bridge/station.png');
        this.load.image('bridge-station-down', 'assets/ship/bridge/station-down.png');
        this.load.image('bridge-beacon', 'assets/ship/bridge/beacon.png');
        this.load.image('bridge-collar', 'assets/ship/bridge/collar.png');
        this.load.image('bridge-ladder', 'assets/ship/bridge/ladder.png');
        this.load.spritesheet('bridge-lid', 'assets/ship/bridge/lid.png', { frameWidth: 42, frameHeight: 42 });
        for (const k of ['stalk', 'creep', 'net', 'netted']) this.load.spritesheet(`bridge-${k}`, `assets/ship/bridge/${k}.png`, { frameWidth: 128, frameHeight: 128 });
        this.load.spritesheet('bridge-climb', 'assets/ship/bridge/climb.png', { frameWidth: 128, frameHeight: 144 });
        this.load.image('chapel-room', 'assets/ship/chapel-room.png');
        this.load.image('chapel-door-open', 'assets/ship/chapel-door-open.png');
        this.load.spritesheet('her', 'assets/sprites/her.png', { frameWidth: PLAYER.cell, frameHeight: PLAYER.cell });
        // (Her sheet in the grip socks, the same cells: worn out on the balconies. And the balconies' own art, her three
        // moves there among it: tools/build_balconies.py.)
        this.load.spritesheet('her-socks', 'assets/sprites/her-socks.png', { frameWidth: PLAYER.cell, frameHeight: PLAYER.cell });
        this.load.json('balcony-layout', 'assets/ship/balconies/balconies.json');
        this.load.image('balcony-unit', 'assets/ship/balconies/unit.png');
        this.load.image('balcony-unit-ajar', 'assets/ship/balconies/unit-ajar.png');
        // (The guest's locked door on deck 10, shut and open, and his face through it from inside: src/world/lockedout.js.)
        this.load.image('guest-door-shut', 'assets/ship/balconies/guest-shut.png');
        this.load.image('guest-door-open', 'assets/ship/balconies/guest-open.png');
        this.load.spritesheet('guest-inside', 'assets/ship/guest/inside.png', { frameWidth: 23, frameHeight: 42 });
        this.load.json('guest-data', 'assets/ship/guest/guest.json');
        this.load.image('balcony-washing', 'assets/ship/balconies/washing.png');
        for (let n = 2; n <= 7; n++) this.load.image(`balcony-washing-${n}`, `assets/ship/balconies/washing-${n}.png`);    // (each line its own laundry)
        // (Deck 10's officer's cap, in the air, rolling, lying: assets/source/people/officer_10-raw/setup.py.)
        this.load.spritesheet('officer-cap', 'assets/ship/officer-cap.png', { frameWidth: 29, frameHeight: 29 });
        this.load.json('officer-cap-data', 'assets/ship/officer-cap.json');
        this.load.image('balcony-moves', 'assets/ship/balconies/moves.png');
        this.load.json('her-meta', 'assets/sprites/her.json');
        this.load.spritesheet('her-towel', 'assets/sprites/her-towel.png', { frameWidth: PLAYER.cell, frameHeight: PLAYER.cell });
        this.load.json('her-towel-meta', 'assets/sprites/her-towel.json');
        // With Bumbot in her arms (the way home, §6.1.9).
        this.load.spritesheet('her-cat', 'assets/sprites/her-cat.png', { frameWidth: PLAYER.cell, frameHeight: PLAYER.cell });
        this.load.json('her-cat-meta', 'assets/sprites/her-cat.json');
        // Her mishap gags, each one picture of her with the thing (docs/plan-three-uses.md §1.6).
        this.load.spritesheet('her-mishaps', 'assets/sprites/her-mishaps.png', { frameWidth: GAG_CELL, frameHeight: GAG_CELL });
        this.load.json('her-mishaps-meta', 'assets/sprites/her-mishaps.json');
        // The towel stack's own clips (deck 9; tools/build_towels.py): its fall, it on her, her coming up.
        // The Library's return trolley and the board of the shelf the books go back to (generated: library.js).
        this.load.image('book-trolley', 'assets/sprites/book-trolley.png');
        this.load.image('book-shelf', 'assets/sprites/book-shelf.png');
        // Cabin 8206's desk seen close: the bare desk and her four things and his four (tools/build_desk.py).
        // (Cabin 8206's desk and bed: the bare picture and where each thing goes, arranged by the user in
        // tools/arrange.html, 2026-12-02; each thing is drawn from its close-up: `world.seenClose`.)
        this.load.image('desk-bare', 'assets/ship/desk/bare.png');
        this.load.json('desk-arrangement', 'assets/ship/desk/arrangement.json');
        this.load.image('bed-bare', 'assets/ship/bed/bare.png');
        // The Arcade's claw machine (tools/build_claw.py; src/world/claw.js).
        this.load.json('claw', 'assets/ship/claw/claw.json');
        for (const n of ['cabinet', 'pane', 'joystick', 'button', 'trolley', 'claw-open', 'claw-shut', 'car', 'world-full',
            'plush-bear', 'plush-dolphin', 'plush-duck', 'plush-bunny', 'plush-frog', 'plush-octopus']) {
            this.load.image(n.startsWith('claw-') ? n : `claw-${n}`, `assets/ship/claw/${n}.png`);
        }
        this.load.json('bed-arrangement', 'assets/ship/bed/arrangement.json');
        // The photo slots' pictures (§6.1.11; E at a slot's frame opens its picture over the screen: world.js's `slot`):
        // the reading nook's, her armchair at home (the user's photo, cut out, redrawn by PixelLab, recoloured to her greys).
        for (const id of ['pic_nook', 'pic_cucina', 'pic_lifeboat', 'pic_sushi']) {
            this.load.image(`photo-${id}`, `assets/ship/photos/${id}.png`);
            this.load.image(`thumb-${id}`, `assets/ship/photos/thumb-${id}.png`);     // (on the wall: small, framed)
        }
        // Her photos from the ship (the user's own nine, redrawn by PixelLab: assets/source/photos/bumbusik/README.md): one
        // shown in its gold frame each time a flash catches her (the studio's, deck 5's photographer's), `story.flashLamps`.
        for (let n = 1; n <= 9; n++) this.load.image(`photo-bumbusik-${n}`, `assets/ship/photos/bumbusik-${n}.png`);
        // Deck 8's first balcony: its photo slot is a painting on an easel, seen in profile (assets/source/photos/balcony/).
        this.load.image('easel-profile', 'assets/ship/photos/easel-profile.png');
        this.load.image('photo-pic_balcony', 'assets/ship/photos/pic_balcony.png');     // (its painting: the sturgeon)
        this.load.image('photo-pic_plaque', 'assets/ship/photos/pic_plaque.png');
        // (Her crew cabin's: Bumbot by the fruit bowl, the user's photo blurred round him and the bowl, redrawn; its small
        // picture over her bed is the room's own, `inroom`; assets/source/photos/crewcabin/.)
        this.load.image('photo-pic_crewcabin', 'assets/ship/photos/pic_crewcabin.png');       // (deck 7's plaque wall: the user's watercolour of a reader, BO; assets/source/photos/plaque/)
        // The lighting catwalk's railing seen close: the words scratched into it (assets/source/closeups/engraving/).
        this.load.image('engraving-fsb', 'assets/ship/engraving-fsb.png');
        // A small puff of dust (the Library's bookcase sliding open; assets/source/things/dust-puff/README.md).
        this.load.spritesheet('dust-puff', 'assets/sprites/dust-puff.png', { frameWidth: 20, frameHeight: 21 });
        this.load.spritesheet('towels', 'assets/sprites/towels.png', { frameWidth: 128, frameHeight: 128 });
        this.load.json('towels-meta', 'assets/sprites/towels.json');
        // Step 4a's first gags (tools/build_gags.py): the door that bursts open (13a), the tray ridden (3),
        // the deck chair that collapses (7b), the gull on her head (20).
        this.load.spritesheet('gags', 'assets/sprites/gags.png', { frameWidth: 128, frameHeight: 128 });
        // (The court's two players, `tools/build_court.py`: their frames set by the balls' round, `Balls` in topdeck.js.)
        this.load.spritesheet('court', 'assets/sprites/court.png', { frameWidth: 96, frameHeight: 96 });
        this.load.json('court-meta', 'assets/sprites/court.json');
        this.load.json('gags-meta', 'assets/sprites/gags.json');
        for (const name of ['inside', 'open', 'glass', 'towel']) this.load.image(`cabin-shower-${name}`, `assets/ship/cabin-shower-${name}.png`);
        this.load.spritesheet('bumbot', 'assets/sprites/bumbot.png', { frameWidth: BUMBOT.cell, frameHeight: BUMBOT.cell });
        this.load.json('bumbot-meta', 'assets/sprites/bumbot.json');
        // The ship's people (tools/cast.py, tools/build_people.py): one grid of equal cells, written in parts of at most
        // 96 rows (`sheets` in its json; one sheet had reached 7,760 of 8,192 px, 2026-12-12), laid together in
        // create() into one texture `people`, each frame by its number in the whole grid (`peopleSheet`).
        this.load.json('people-meta', 'assets/sprites/people.json');
        // (Deck 10's bedmaker shaking out her sheet: one cell of 256 x 112 a frame, tools/build_bedsheet.py.)
        this.load.spritesheet('bedsheet', 'assets/ship/bedsheet/bedsheet.png', { frameWidth: 256, frameHeight: 112 });
        this.load.json('bedsheet-meta', 'assets/ship/bedsheet/bedsheet.json');
        // (The sofa stuck on the midship stairs and its two men: tools/build_sofa.py.)
        this.load.spritesheet('sofa', 'assets/ship/sofa/sofa.png', { frameWidth: 96, frameHeight: 96 });
        this.load.spritesheet('stairfan', 'assets/ship/stairfan.png', { frameWidth: 96, frameHeight: 96 });
        this.load.json('sofa-meta', 'assets/ship/sofa/sofa.json');
        // (The Sports Bar on deck 11, closed and open: tools/build_sportsbar.py.)
        for (const k of ['closed', 'open', 'open-front']) this.load.image(`sportsbar-${k}`, `assets/ship/sports-bar/${k}.png`);
        this.load.spritesheet('sportsbar-waitress', 'assets/ship/sports-bar/waitress.png', { frameWidth: 96, frameHeight: 96 });
        // (The Garden Café's buffet on deck 11: its serving wall and the lit strip over it, its two diners, Washie by the aft lifts: tools/build_cafe.py.)
        this.load.image('cafe-wall', 'assets/ship/cafe/wall.png');
        this.load.image('cafe-lit', 'assets/ship/cafe/lit.png');
        this.load.spritesheet('cafe-diners', 'assets/ship/cafe/diners.png', { frameWidth: 88, frameHeight: 80 });
        this.load.spritesheet('washie', 'assets/ship/cafe/washie.png', { frameWidth: 96, frameHeight: 96 });
        this.load.json('cafe-meta', 'assets/ship/cafe/cafe.json');
        // (The carpenter on the midship stairs up from deck 11 and the hole behind his panel: tools/build_carpenter.py.)
        this.load.spritesheet('carpenter', 'assets/ship/carpenter/carpenter.png', { frameWidth: 80, frameHeight: 96 });
        this.load.image('carpenter-opening', 'assets/ship/carpenter/opening.png');
        this.load.json('carpenter-meta', 'assets/ship/carpenter/carpenter.json');
        this.load.once('filecomplete-json-people-meta', (_key, _type, meta) => {
            meta.sheets.forEach((file, n) => this.load.image(`people-part-${n}`, `assets/sprites/${file}`));
        });
        // (The Viking's blade, frame by frame, where the tangerine rides on it: assets/source/people/viking-raw/blades.py.)
        this.load.json('viking-blades', 'assets/sprites/viking-blades.json');
        // The plan's own things (the delivery robot, the gulls: tools/build_things.py).
        this.load.atlas('things', 'assets/sprites/things.png', 'assets/sprites/things.json');
        // The flower frame round the screen while she carries delivery 1's vase (tools/build_things.py).
        this.load.image('flower-frame', 'assets/sprites/flower-frame.png');
        // Each thing to find and each key card seen close, shown when she gets it (tools/build_closeups.py).
        this.load.atlas('closeups', 'assets/sprites/closeups.png', 'assets/sprites/closeups.json');
        // Each book's first page and its title in the pages' lettering, for the row she chooses from
        // (tools/draw_pages.py); her reading clips, in the armchairs and on her bed (tools/build_reading.py).
        for (let n = 1; n <= BOOKS; n++) {
            this.load.image(`page-${n}`, `assets/ship/pages/page-${n}.png`);
            this.load.image(`book-title-${n}`, `assets/ship/pages/title-${n}.png`);
            // (its cover, her own copy's, shown when she gets it: tools/build_covers.py)
            this.load.image(`cover-${n}`, `assets/ship/covers/cover-${n}.png`);
            this.load.image(`cover-mini-${n}`, `assets/ship/covers/mini-${n}.png`);
        }
        this.load.atlas('reading', 'assets/sprites/reading.png', 'assets/sprites/reading.json');
        this.load.json('reading-meta', 'assets/sprites/reading.json');
        // The boat drill's own clips (tools/build_drill.py): the crewman turning his winch; her gag under the boat.
        this.load.spritesheet('drill', 'assets/sprites/drill.png', { frameWidth: 96, frameHeight: 96 });
        // The Stardust balcony's stage tech on his ladder at the lamp (row 93, tools/build_stagetech.py): one frame of 88 x 136
        // for every picture, 0 the ladder, 1 the lamp, 2..9 his work, 10..18 his flinch.
        this.load.spritesheet('stagetech', 'assets/ship/stagetech.png', { frameWidth: 88, frameHeight: 136 });
        // The boat walkway's tarp and its gag (row 78 made over, tools/build_tarp.py): its round (256 x 80) and her caught
        // in it (256 x 96), with their frames' numbers.
        this.load.spritesheet('tarp', 'assets/ship/tarp/round.png', { frameWidth: 256, frameHeight: 80 });
        this.load.spritesheet('tarp-gag', 'assets/ship/tarp/gag.png', { frameWidth: 256, frameHeight: 96 });
        this.load.json('tarp-meta', 'assets/ship/tarp/tarp.json');
        // The boat walkway's hammock (row H, tools/build_hammock.py): the empty hammock, her getting in and out (160 x 96).
        this.load.image('hammock', 'assets/ship/hammock/hammock.png');
        this.load.spritesheet('hammock-clips', 'assets/ship/hammock/clips.png', { frameWidth: 160, frameHeight: 96 });
        this.load.json('hammock-meta', 'assets/ship/hammock/hammock.json');
        // The couple at the Great Outdoors' last table and the sun hat (tools/build_hat_pair.py).
        this.load.spritesheet('hatpair', 'assets/ship/hatpair/pair.png', { frameWidth: 96, frameHeight: 72 });
        this.load.json('hatpair-meta', 'assets/ship/hatpair/pair.json');
        // The gym's man with the barbell (tools/build_gym.py).
        this.load.spritesheet('barbell', 'assets/ship/gym/barbell.png', { frameWidth: 112, frameHeight: 104 });
        this.load.json('barbell-meta', 'assets/ship/gym/barbell.json');
        // The salon's man under the hood dryer and his slices of cucumber (tools/build_salon.py).
        this.load.spritesheet('sneezer', 'assets/ship/salon/sneezer.png', { frameWidth: 96, frameHeight: 64 });
        this.load.spritesheet('cucumber', 'assets/ship/salon/slice.png', { frameWidth: 6, frameHeight: 6 });
        this.load.json('sneezer-meta', 'assets/ship/salon/sneezer.json');
        // Its stylist and his client, the wrong colour (the same builder: the cells' sizes are in colour.json).
        this.load.spritesheet('colour', 'assets/ship/salon/colour.png', { frameWidth: 70, frameHeight: 82 });
        this.load.spritesheet('colour-phone', 'assets/ship/salon/colour-phone.png', { frameWidth: 42, frameHeight: 41 });
        this.load.json('colour-meta', 'assets/ship/salon/colour.json');
        // The theatre's popcorn lying on the aisle's floor, frame by frame (tools/build_popcorn.py).
        this.load.spritesheet('popcorn', 'assets/ship/popcorn.png', { frameWidth: 80, frameHeight: 8 });
        // (The honeymooners' picture, tools/build_honeymoon.py: src/world/honeymoon.js.)
        this.load.json('honeymoon', 'assets/ship/honeymoon/honeymoon.json');
        this.load.spritesheet('honeymoon-couple', 'assets/ship/honeymoon/couple.png', { frameWidth: 112, frameHeight: 80 });
        this.load.spritesheet('honeymoon-her', 'assets/ship/honeymoon/her.png', { frameWidth: 96, frameHeight: 80 });
        this.load.spritesheet('honeymoon-door', 'assets/ship/honeymoon/door.png', { frameWidth: 36, frameHeight: 74 });
        // (Deck 9's cadets' paper plane, nose to the right (item 8, UI; assets/source/people/cadets-raw/): src/world/planes.js.)
        this.load.image('paper-plane', 'assets/ship/paper-plane.png');
        this.load.json('popcorn-meta', 'assets/ship/popcorn.json');
        // (Deck 6's second popcorn guest's, 12: her own popcorn, tools/build_popcorn.py.)
        this.load.spritesheet('popcorn2', 'assets/ship/popcorn2.png', { frameWidth: 80, frameHeight: 8 });
        // The view through deck 6's binoculars: the Gdańsk winter swimmers (tools/build_binoculars.py, src/world/binoculars.js).
        this.load.image('binoc-view', 'assets/ship/binoculars/view.png');
        this.load.image('binoc-clouds', 'assets/ship/binoculars/clouds.png');
        this.load.image('binoc-ripples', 'assets/ship/binoculars/ripples.png');
        this.load.spritesheet('binoc-swimmers', 'assets/ship/binoculars/swimmers.png', { frameWidth: 48, frameHeight: 48 });
        this.load.json('binoc-meta', 'assets/ship/binoculars/binoculars.json');
        this.load.json('popcorn2-meta', 'assets/ship/popcorn2.json');
        // Deck 6's sleepwalker's own pictures (rows 85 and 86, tools/build_sleeper.py): his lying down, his doors swinging,
        // the alarm clock, the two pillows by his door.
        this.load.spritesheet('sleeper-lie', 'assets/ship/sleeper/lie.png', { frameWidth: 160, frameHeight: 96 });
        this.load.spritesheet('sleeper-cdoor', 'assets/ship/sleeper/cdoor.png', { frameWidth: 29, frameHeight: 88 });
        this.load.spritesheet('sleeper-corr', 'assets/ship/sleeper/corr.png', { frameWidth: 34, frameHeight: 74 });
        this.load.spritesheet('sleeper-leaf', 'assets/ship/sleeper/leaf.png', { frameWidth: 34, frameHeight: 74 });
        this.load.image('sleeper-clock', 'assets/ship/sleeper/clock.png');
        this.load.image('sleeper-pillows', 'assets/ship/sleeper/pillows.png');
        // The party's balloons on deck 8, all generated (tools/build_balloons.py): the drift's, the bunch on its door, the two
        // against the ceiling.
        this.load.spritesheet('balloons', 'assets/ship/balloons.png', { frameWidth: 22, frameHeight: 22 });
        this.load.json('balloons-meta', 'assets/ship/balloons.json');
        this.load.image('balloon-bunch', 'assets/ship/balloon-bunch.png');
        // The Seven Seas' waiter at his tables (assets/source/people/waiter-raw/serve/cut.py).
        this.load.spritesheet('waiter-serve', 'assets/ship/waiter/serve.png', { frameWidth: 128, frameHeight: 96 });
        this.load.json('waiter-serve-meta', 'assets/ship/waiter/serve.json');
        this.load.image('waiter-plate', 'assets/ship/waiter/plate.png');
        // (Deck 9's golfer: his ball and his cup, its mouth and body apart: assets/source/people/golfer-raw/build_golf.py.)
        this.load.image('golf-ball', 'assets/ship/golf/ball.png');
        this.load.image('golf-cup-mouth', 'assets/ship/golf/cup-mouth.png');
        this.load.image('golf-cup-body', 'assets/ship/golf/cup-body.png');
        // Los Lobos' bartender with his blender, the drink, her gag under it, the glass he leaves (tools/build_blender.py).
        this.load.spritesheet('blender-him', 'assets/ship/blender/him.png', { frameWidth: 84, frameHeight: 82 });
        this.load.spritesheet('blender-juice', 'assets/ship/blender/juice.png', { frameWidth: 128, frameHeight: 128 });
        this.load.spritesheet('blender-her', 'assets/ship/blender/her.png', { frameWidth: 96, frameHeight: 96 });
        this.load.image('blender-glass', 'assets/ship/blender/glass.png');
        this.load.json('blender', 'assets/ship/blender/blender.json');
        // Magnum's pianist at his grand piano, his playing loop (tools/build_pianist.py).
        this.load.spritesheet('pianist', 'assets/ship/pianist.png', { frameWidth: 96, frameHeight: 64 });
        this.load.json('pianist-meta', 'assets/ship/pianist.json');
        // Magnum's three sitters, and the waiter's tray and glasses in his gag (tools/build_magnums.py).
        this.load.spritesheet('magnums-sitters', 'assets/ship/magnums/sitters.png', { frameWidth: 64, frameHeight: 64 });
        this.load.spritesheet('magnums-smash', 'assets/ship/magnums/smash.png', { frameWidth: 48, frameHeight: 32 });
        this.load.spritesheet('magnums-bits', 'assets/ship/magnums/bits.png', { frameWidth: 20, frameHeight: 20 });
        this.load.json('magnums-meta', 'assets/ship/magnums/magnums.json');
        // The casino's poker player's cards (tools/build_cards.py).
        this.load.spritesheet('cards', 'assets/ship/cards.png', { frameWidth: 9, frameHeight: 11 });
        this.load.json('cards-meta', 'assets/ship/cards.json');
        // The bulge under the atrium walk's carpet, deck 7 (tools/build_fitter.py).
        for (const n of ['bulge', 'ripple']) this.load.spritesheet(`fitter-${n}`, `assets/ship/fitter/${n}.png`, { frameWidth: 64, frameHeight: 32 });
        // The forward lobby's florist's urns and bouquet, deck 7 (tools/build_florist.py).
        for (const n of ['urn', 'bouquet', 'bouquet-w20']) this.load.image(`florist-${n}`, `assets/ship/florist/${n}.png`);
        this.load.spritesheet('florist-bits', 'assets/ship/florist/bits.png', { frameWidth: 52, frameHeight: 52 });
        // Entourage's drone, vending machine and what the room has for them (tools/build_entourage.py).
        for (const n of ['band', 'tv', 'ring-mint', 'ring-mint-near', 'ring-pink', 'ring-pink-near', 'machine']) this.load.image(`entourage-${n}`, `assets/ship/entourage/${n}.png`);
        this.load.spritesheet('entourage-pilot', 'assets/ship/entourage/pilot.png', { frameWidth: 64, frameHeight: 64 });
        this.load.spritesheet('entourage-drone', 'assets/ship/entourage/drone.png', { frameWidth: 36, frameHeight: 20 });
        this.load.spritesheet('entourage-cans', 'assets/ship/entourage/cans.png', { frameWidth: 13, frameHeight: 13 });
        // The Art Gallery's painting and its two handlers (tools/build_painting.py).
        this.load.image('painting', 'assets/ship/painting.png');
        this.load.spritesheet('handlers', 'assets/ship/handlers.png', { frameWidth: 128, frameHeight: 80 });
        this.load.json('handlers-meta', 'assets/ship/handlers.json');
        this.load.image('balloon-handle', 'assets/ship/balloon-handle.png');
        // Deck 11's towel war (tools/build_towelwar.py; 180 x 96 a frame).
        this.load.spritesheet('towelwar', 'assets/ship/towelwar.png', { frameWidth: 180, frameHeight: 96 });
        this.load.json('towelwar-meta', 'assets/ship/towelwar.json');
        // Deck 9's occupied balcony's card players, their loop (tools/build_balc_cards.py; 67 x 46 a frame).
        this.load.spritesheet('balc-cards', 'assets/ship/balc-cards.png', { frameWidth: 67, frameHeight: 46 });
        for (const c of ['yellow', 'green']) this.load.image(`balloon-float-${c}`, `assets/ship/balloon-float-${c}.png`);
        this.load.json('drill-meta', 'assets/sprites/drill.json');
        // Her pull-up over the lifeboat's roof hatch, facing us (tools/build_hatch.py).
        this.load.spritesheet('mantle-front', 'assets/sprites/mantle-front.png', { frameWidth: 96, frameHeight: 96 });
        this.load.json('mantle-front-meta', 'assets/sprites/mantle-front.json');
        // The welcome screen's menu (tools/build_menu.py): its lettering and its plate.
        this.load.atlas('menu', 'assets/sprites/menu.png', 'assets/sprites/menu.json');
        // The sky's art (tools/build_sky.py): the intro's clouds and sun, where they stand, the god
        // rays and the bloom; the far clouds' strip of the game's background.
        this.load.atlas('skyart', 'assets/sprites/sky.png', 'assets/sprites/sky.json');
        this.load.json('sky-layout', 'assets/sprites/sky-layout.json');
        this.load.image('sky-rays', 'assets/sprites/sky-rays.png');
        this.load.image('sky-glow', 'assets/sprites/sky-glow.png');
        this.load.image('sky-strip', 'assets/sprites/sky-strip.png');
        this.load.image('sky-dusk-rays', 'assets/sprites/sky-dusk-rays.png');
        this.load.image('sky-dusk-glow', 'assets/sprites/sky-dusk-glow.png');
        this.load.image('sky-dusk-strip', 'assets/sprites/sky-dusk-strip.png');
        // The popups' art (tools/build_popups.py: frames, icons, lettering) and where every picture's
        // head is (tools/build_heads.py), for src/popup.js.
        this.load.atlas('popups', 'assets/sprites/popups.png', 'assets/sprites/popups.json');
        this.load.json('popup-layout', 'assets/sprites/popup-layout.json');
        // The HUD's pictures (tools/build_hud.py), for src/hud.js.
        this.load.atlas('hud', 'assets/sprites/hud.png', 'assets/sprites/hud.json');
        this.load.json('heads', 'assets/sprites/heads.json');
    }

    // A copy of some of her frames (by index in her sheet) with everything from row `chin` of each
    // cell down turned into a plain silhouette: the shape filled with one colour, its edge darker.
    veilFrames(key, indices, chin) {
        const cell = PLAYER.cell;
        const src = this.textures.get('her').getSourceImage();
        const tex = this.textures.createCanvas(key, cell * indices.length, cell);
        const ctx = tex.getContext();
        // (Each frame from where it is on her sheet: it is packed in rows since step 9, so frame n is
        // not at n cells along; read as one strip, the shower's frames came out empty and she was
        // hidden behind the glass.)
        indices.forEach((n, i) => {
            const f = this.textures.getFrame('her', n);
            ctx.drawImage(src, f.cutX, f.cutY, cell, cell, i * cell, 0, cell, cell);
        });
        const img = ctx.getImageData(0, 0, tex.width, cell);
        const d = img.data, w = tex.width;
        const solid = (x, y) => x >= 0 && x < w && y < cell && d[(y * w + x) * 4 + 3] > 0;
        const fill = [0xe8, 0xab, 0x9d], edge = [0xc7, 0x8a, 0x81];
        const out = new Uint8ClampedArray(d);
        for (let y = chin; y < cell; y++) {
            for (let x = 0; x < w; x++) {
                const k = (y * w + x) * 4;
                if (!d[k + 3]) continue;
                const rim = !solid(x - 1, y) || !solid(x + 1, y) || !solid(x, y + 1) || (x % cell === 0);
                out.set(rim ? edge : fill, k);
                out[k + 3] = 255;
            }
        }
        img.data.set(out);
        ctx.putImageData(img, 0, 0);
        indices.forEach((_, i) => tex.add(i, 0, i * cell, 0, cell, cell));
        tex.refresh();
        return key;
    }

    create() {
        makeTextures(this);
        peopleSheet(this);
        // Her looping animations; single poses (stand, rise, apex, fall, front, back, climb-out)
        // are set as frames.
        const meta = this.cache.json.get('her-meta');
        // (The balcony moves' cells, by the builder's own layout.)
        const bm = this.cache.json.get('balcony-layout').moves, bt = this.textures.get('balcony-moves');
        for (let n = 0; n < bm.count; n++) bt.add(n, 0, (n % bm.row) * bm.cell[0], Math.floor(n / bm.row) * bm.cell[1], bm.cell[0], bm.cell[1]);
        const frames = (name, order = meta.anims[name].map((_, i) => i)) =>
            order.map(i => ({ key: 'her', frame: meta.anims[name][i] }));
        for (const [name, fps] of [['run', 14], ['climb', 10]]) {
            this.anims.create({ key: `her-${name}`, frames: frames(name), frameRate: fps, repeat: -1 });
        }
        // Her idles play once each. The foot tap repeats its two taps (frames 2-5) a few times
        // between putting her hands on her hips and taking them off.
        const tap = [0, 1, 2, 3, 4, 5, 2, 3, 4, 5, 2, 3, 4, 5, 6, 7];
        this.anims.create({ key: 'her-idle-tap', frames: frames('idle-tap', tap), frameRate: 7 });
        // The look back holds on its turned frames (2-4) for about a second, or it is missed.
        const look = [0, 1, 2, 3, 3, 3, 4, 4, 4, 5, 6, 7];
        this.anims.create({ key: 'her-idle-look', frames: frames('idle-look', look), frameRate: 7 });
        // With a tray in her hands (§6.1.2): her walk with her forearms out, if it is drawn yet.
        if (meta.anims['carry-run']) {
            this.anims.create({ key: 'her-carry-run', frames: frames('carry-run'), frameRate: 11, repeat: -1 });
        }
        // A start at a bump; her quirks (§6.1.11), each a clip of its own.
        if (meta.anims.hit) this.anims.create({ key: 'her-hit', frames: frames('hit', [0, 1, 1, 2, 3]), frameRate: 10 });
        // Her falls: down (their first four frames), then dazed where she lies, butterflies circling
        // over her head (clips of their own, drawn with them).
        for (const name of ['slipfall', 'tripfall']) {
            if (meta.anims[name]) this.anims.create({ key: `her-${name}`, frames: frames(name, [0, 1, 2, 3]), frameRate: 10 });
        }
        // (Their first frame is the pose they start from, without the butterflies: left out.)
        for (const name of ['dazed-sit', 'dazed-lie', 'dazed-sit-plain']) {
            if (meta.anims[name]) this.anims.create({ key: `her-${name}`, frames: frames(name, [1, 2, 3, 4, 5]), frameRate: 6, repeat: -1 });
        }
        if (meta.anims.slipback) this.anims.create({ key: 'her-slipback', frames: frames('slipback'), frameRate: 9 });
        // Holding on to the funnel stairway's rail in a gust (assets/source/her/stair-cling/): she crouches
        // into it, holds on with her hair fluttering, and stands back up by the crouch backwards.
        for (const way of ['up', 'down']) {
            const name = `cling-${way}`;
            if (!meta.anims[name]) continue;
            this.anims.create({ key: `her-${name}-in`, frames: frames(name, [1, 2, 3, 4, 5, 6, 7, 8]), frameRate: 16 });
            this.anims.create({ key: `her-${name}-hold`, frames: frames(name, [5, 6, 7, 8, 7, 6]), frameRate: 8, repeat: -1 });
            this.anims.create({ key: `her-${name}-out`, frames: frames(name, [6, 4, 3, 2, 1, 0]), frameRate: 14 });
        }
        if (meta.anims.stumble) this.anims.create({ key: 'her-stumble', frames: frames('stumble'), frameRate: 9 });
        // (Her gag when a cadet's paper plane strikes her head, deck 9's item 8, SZ: a beat held at her look up and at her look
        // at it.)
        if (meta.anims['plane-hair']) this.anims.create({ key: 'her-plane-hair', frames: frames('plane-hair', [0, 1, 2, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11]), frameRate: 10 });
        // Her reactions to a hit with a tangerine on her (docs/plan-three-uses.md §1.6), once each.
        for (const [name, fps] of [['reel', 9], ['rubnose', 9], ['splutter', 9], ['arch', 9], ['yelp', 10], ['duck', 9], ['apology', 7]]) {
            if (meta.anims[name]) this.anims.create({ key: `her-${name}`, frames: frames(name), frameRate: fps });
        }
        // Her dance at Bliss: the routine of 10 s, a cycle of each move a second at 12 frames a second (two beats of the DJ's
        // groove, `sfx.discoGroove`), the cheer's 8 frames spread over the last second (the user, 2026-12-02; approved).
        const DANCE = [['disco', 2], ['hiphop', 2], ['spin', 1], ['robot', 2], ['salsa', 1], ['bounce', 1], ['cheer', 1]];
        if (meta.anims['dance-disco']) {
            const all = DANCE.flatMap(([m, n]) => {
                const k = meta.anims[`dance-${m}`].length;
                const one = frames(`dance-${m}`, Array.from({ length: 12 }, (_, i) => Math.round(i * (k - 1) / 11)));
                return Array.from({ length: n }, () => one).flat();
            });
            this.anims.create({ key: 'her-dance', frames: all, frameRate: 12 });
        }
        for (const [name, fps] of [['shiver', 12], ['pose', 6], ['bow', 8]]) {
            if (meta.anims[name]) this.anims.create({ key: `her-${name}`, frames: frames(name), frameRate: fps, repeat: -1 });
        }
        // Her verbs' own clips (§6.1.2): on hands and knees, pushing a cart; the honeymooners' camera
        // raised to her eye and held.
        if (meta.anims.crawl) this.anims.create({ key: 'her-crawl', frames: frames('crawl'), frameRate: VERBS.crawlFps, repeat: -1 });
        // (11 a second at VERBS.pushSpeed: her planted foot slides back about 3.6 px a frame, as the floor.)
        if (meta.anims.push) this.anims.create({ key: 'her-push', frames: frames('push'), frameRate: 11, repeat: -1 });
        if (meta.anims.camera) this.anims.create({ key: 'her-camera', frames: frames('camera', [0, 1, 2, 3]), frameRate: 9 });
        // Region 6: clinging to a wall, slipping on wet tiles, licking a cone, the canister held up,
        // sitting down at the table and eating there.
        if (meta.anims.wallslide) this.anims.create({ key: 'her-wallslide', frames: frames('wallslide'), frameRate: 7, repeat: -1 });
        if (meta.anims.slip) this.anims.create({ key: 'her-slip', frames: frames('slip'), frameRate: 11, repeat: -1 });
        if (meta.anims.lick) this.anims.create({ key: 'her-lick', frames: frames('lick'), frameRate: 5, repeat: -1 });
        if (meta.anims.pour) this.anims.create({ key: 'her-pour', frames: frames('pour'), frameRate: 4 });
        // Region 9: her fingers on the Spinnaker's piano; her knock at the captain's door, her back to us.
        if (meta.anims.keys) this.anims.create({ key: 'her-keys', frames: frames('keys'), frameRate: 9 });
        if (meta.anims.knock) this.anims.create({ key: 'her-knock', frames: frames('knock'), frameRate: 9 });
        // At her cabin's mirror: a hand over her hair (the intro plays her `badge` clip frame by frame).
        // At deck 10's linen cart, her back to us: folding a towel animal (src/world/towelart.js).
        if (meta.anims['towel-fold']) this.anims.create({ key: 'her-towel-fold', frames: frames('towel-fold'), frameRate: TOWELS.foldFps });
        if (meta.anims.hair) this.anims.create({ key: 'her-hair', frames: frames('hair'), frameRate: 11 });
        // Facing us, a shrug: a way she cannot go, a near-catch missed (SHRUG).
        if (meta.anims.shrug) this.anims.create({ key: 'her-shrug', frames: frames('shrug'), frameRate: SHRUG.fps });
        // Her toe to a pool's water without the winter swimmers' badge (the ship scene's `coldProbe`).
        if (meta.anims.probe) this.anims.create({ key: 'her-probe', frames: frames('probe'), frameRate: PROBE.fps });
        // At her husband's table: down into the patio chair with her cone, licking it, getting up after the book.
        if (meta.anims['sit-cone']) {
            this.anims.create({ key: 'her-sit-cone', frames: frames('sit-cone'), frameRate: 8 });
            this.anims.create({ key: 'her-lick-cone', frames: frames('lick-cone'), frameRate: 5, repeat: -1 });
            this.anims.create({ key: 'her-sat', frames: frames('sat') });
            this.anims.create({ key: 'her-sit-up', frames: frames('sit-up'), frameRate: 10 });
        }
        // Her arms up round his neck as they kiss (back to us), and down again (played backwards).
        if (meta.anims.embrace) this.anims.create({ key: 'her-embrace', frames: frames('embrace'), frameRate: 8 });
        // Region 8: the horn's cord pulled, held at its lowest; a shot at the hoop; hanging from the
        // open parasol's handle.
        if (meta.anims.pull) this.anims.create({ key: 'her-pull', frames: frames('pull', [0, 1, 2, 3, 4]), frameRate: 10 });
        if (meta.anims.throw) this.anims.create({ key: 'her-throw', frames: frames('throw'), frameRate: 12 });
        // F: her underarm toss (docs/plan-three-uses.md §1.2); THROW.releaseMs is its fifth frame.
        if (meta.anims.toss) this.anims.create({ key: 'her-toss', frames: frames('toss'), frameRate: THROW.fps });
        if (meta.anims.airtoss) this.anims.create({ key: 'her-airtoss', frames: frames('airtoss'), frameRate: THROW.airFps });
        if (meta.anims.glide) this.anims.create({ key: 'her-glide', frames: frames('glide'), frameRate: 2, repeat: -1 });
        // Reading in the library's chair: she sits down, and stays sat with the book.
        if (meta.anims.read) this.anims.create({ key: 'her-read', frames: frames('read'), frameRate: 8 });
        if (meta.anims['sit-bed']) this.anims.create({ key: 'her-sit-bed', frames: frames('sit-bed'), frameRate: 10 });
        // Her pick-up and shot at the court's hoop (its secret; assets/source/her/court-shot/).
        if (meta.anims['court-shot']) this.anims.create({ key: 'her-court-shot', frames: frames('court-shot'), frameRate: 10 });
        // Her bend to the telescope's eyepiece (its secret; assets/source/her/scope-look/), and up again.
        if (meta.anims['scope-look']) {
            this.anims.create({ key: 'her-scope-look', frames: frames('scope-look'), frameRate: 10 });
            this.anims.create({ key: 'her-scope-up', frames: frames('scope-look').reverse(), frameRate: 12 });
        }
        // Bending down to pick Bumbot up (a near-catch), and straightening up again.
        this.anims.create({ key: 'her-reach', frames: frames('reach'), frameRate: 10 });
        this.anims.create({ key: 'her-straighten', frames: frames('reach').reverse(), frameRate: 12 });
        // Near-catch 3 (src/world/stage.js): starting back as the rival bursts out of the wing; looking up after Bumbot.
        if (meta.anims['start-back']) this.anims.create({ key: 'her-start-back', frames: frames('start-back'), frameRate: STAGE.backFps });
        if (meta.anims['look-up']) this.anims.create({ key: 'her-look-up', frames: frames('look-up'), frameRate: STAGE.lookFps });
        if (this.textures.exists('stage-puff')) this.anims.create({ key: 'stage-puff', frames: this.anims.generateFrameNumbers('stage-puff'), frameRate: STAGE.puffFps });
        // Near-catch 2 (src/world/quiet.js): creeping up on tiptoe, reaching for him at his height, straightening.
        if (meta.anims['creep-tiptoe']) this.anims.create({ key: 'her-creep-tiptoe', frames: frames('creep-tiptoe'), frameRate: QUIET.tipFps, repeat: -1 });
        if (meta.anims['creep-reach']) {
            this.anims.create({ key: 'her-creep-reach', frames: frames('creep-reach'), frameRate: QUIET.reachFps });
            this.anims.create({ key: 'her-creep-back', frames: frames('creep-reach').slice(0, QUIET.backFrames).reverse(), frameRate: QUIET.backFps });
        }
        // Waving from the life ring, overboard: the frames with her hand up, back and forth.
        this.anims.create({ key: 'her-wave', frames: frames('wave', [1, 2, 3, 4, 5, 4, 3, 2]), frameRate: 9, repeat: -1 });
        // At the bow: arms spread wide into the wind, held (the bow view).
        this.anims.create({ key: 'her-arms-wide', frames: frames('arms-wide', [1, 2, 3, 4, 5]), frameRate: 8 });
        // Bouncing on the cabin's bed for joy, foot to foot, arms waving up and down (facing us): the
        // game steps through its frames itself, in time with her hops.
        this.anims.create({ key: 'her-bed-joy', frames: frames('bed-joy'), frameRate: 9, repeat: -1 });
        // Breaststroke in a pool.
        this.anims.create({ key: 'her-swim', frames: frames('swim'), frameRate: SWIM.fps, repeat: -1 });
        // (At rest in the water: up onto her knees on the pool's floor, her head out; her bob there; her call.)
        if (meta.anims['swim-peek']) {
            this.anims.create({ key: 'her-swim-peek', frames: frames('swim-peek'), frameRate: 12 });
            this.anims.create({ key: 'her-swim-tread', frames: frames('swim-tread'), frameRate: 6, repeat: -1 });
            this.anims.create({ key: 'her-swim-cry', frames: frames('swim-cry').slice(0, 8), frameRate: 9 });
        }
        // (At the pool's rim under Bumbot: her head up and an arm up out of the water after him, then held, straining.)
        if (meta.anims['swim-reach']) {
            this.anims.create({ key: 'her-swim-reach', frames: frames('swim-reach').slice(0, 5), frameRate: 9 });
            this.anims.create({ key: 'her-swim-strain', frames: frames('swim-reach').slice(4), frameRate: 6, repeat: -1 });
        }
        // Washing her hair in cabin 8206's shower, behind its frosted door: from her chin down only
        // the shape of her, in one soft body colour with a slightly darker edge, never her clothes
        // (the user, 2026-11-08), under the door's thick frosting.
        const veil = this.veilFrames('her-shower-veil', meta.anims.shower, 40);
        this.anims.create({ key: 'her-shower', frames: [0, 1, 2, 3, 4, 5, 4, 3, 2, 1].map(i => ({ key: veil, frame: i })), frameRate: 7, repeat: -1 });
        // After the shower, a towel round her head (cabin 8206): the same clips, under 'her-towel-'.
        const towel = this.cache.json.get('her-towel-meta');
        const towelFrames = (name, order = towel.anims[name].map((_, i) => i)) =>
            order.map(i => ({ key: 'her-towel', frame: towel.anims[name][i] }));
        this.anims.create({ key: 'her-towel-run', frames: towelFrames('run'), frameRate: 14, repeat: -1 });
        this.anims.create({ key: 'her-towel-idle-tap', frames: towelFrames('idle-tap', tap), frameRate: 7 });
        this.anims.create({ key: 'her-towel-idle-look', frames: towelFrames('idle-look', look), frameRate: 7 });
        this.anims.create({ key: 'her-towel-bed-joy', frames: towelFrames('bed-joy'), frameRate: 9, repeat: -1 });
        // With Bumbot in her arms: her walk, and her head bent to him now and then as she stands.
        const held = this.cache.json.get('her-cat-meta');
        const heldFrames = (name, order = held.anims[name].map((_, i) => i)) =>
            order.map(i => ({ key: 'her-cat', frame: held.anims[name][i] }));
        this.anims.create({ key: 'her-cat-run', frames: heldFrames('run'), frameRate: 11, repeat: -1 });
        this.anims.create({ key: 'her-cat-stroke', frames: heldFrames('stroke', [0, 1, 2, 3, 4, 4, 4, 3, 4, 4, 3, 2, 1, 0]), frameRate: 6 });
        // Her gags with a thing (§1.6): sitting down onto it, the ride, the end of it; the papers' (`gag-<clip>`).
        const gag = this.cache.json.get('her-mishaps-meta');
        for (const [name, fps, repeat] of [['vacuum-sit', 11, 0], ['vacuum-ride', 10, -1],
                                           ['suitcase-sit', 11, 0], ['suitcase-ride', 8.8, -1], ['suitcase-tip', 11, 0], ['suitcase-dazed', 11, -1],
                                           ['redcase-sit', 11, 0], ['redcase-ride', 8.8, -1], ['redcase-tip', 11, 0], ['redcase-dazed', 11, -1],
                                           ['paper-behind', 10, 0], ['paper-front', 10, 0],
                                           ['cart-land-drape', 10, 0], ['cart-kick', 4, -1], ['cart-land-sit', 10, 0], ['cart-push', 10, 0], ['cart-bounce', 10, 0],
                                           ['tray-sit', 10, 0], ['trolley-trip', 10, 0],
                                           ['dog-lick', 8, 1], ['pillow-sit', 10, 0],
                                           ['shock', 12, 0], ['shock-dazed', 8, -1], ['blast', 10, 0], ['cough', 9, 0], ['card-grope', 11, 0]]) {
            if (!gag.anims[name]) continue;
            // (The papers' first three frames quicker: the paper's push carried into the fall.)
            const fast = name.startsWith('paper-') ? 3 : 0;
            // (Her coughing fit a little longer, the user, 2026-12-02, D4: its last cough, frames 8 to 13, once more,
            // from the upright pose it ends in.)
            const order = name === 'cough' ? [...gag.anims[name].keys(), 8, 9, 10, 11, 12, 13] : [...gag.anims[name].keys()];
            this.anims.create({ key: `gag-${name}`, frames: order.map((k, i) => ({ key: 'her-mishaps', frame: gag.anims[name][k], duration: i < fast ? 60 : undefined })), frameRate: fps, repeat });
        }
        // The towel stack's (`TowelStack` in src/world/movers.js): frame 0 of each is the start, left out.
        const tw = this.cache.json.get('towels-meta');
        for (const [name, fps] of [['fall', 12], ['bury', 11], ['emerge', 9]])
            this.anims.create({ key: `towels-${name}`, frames: tw.anims[name].slice(1).map(f => ({ key: 'towels', frame: f })), frameRate: fps });
        // The fall on her running (one from each phase of her run): all nine, frame 0 her own run frame; she
        // runs on in the first at her run's own 14 a second (10 px a frame: her 140 px/s), then 11.
        for (const n of [0, 2, 4, 6])
            this.anims.create({ key: `towels-run${n}`, frames: tw.anims[`run${n}`].map((f, i) => ({ key: 'towels', frame: f, duration: i < 4 ? 71 : 91 })) });
        // Step 4a's first gags (`gags` sheet): frame 0 of a clip is the world's own picture (the shut
        // door; her own run, slip or standing frame with the thing), left out where the world shows it.
        const gg = this.cache.json.get('gags-meta');
        const gf = (name, from = 0, to = gg.anims[name].length, ms) => gg.anims[name].slice(from, to).map((f, i) => ({ key: 'gags', frame: f, duration: ms?.(i) }));
        this.anims.create({ key: 'gags-door-burst', frames: gf('door-burst', 1), frameRate: 13 });
        this.anims.create({ key: 'gags-door-squash', frames: gf('door-squash', 1), frameRate: 13 });
        this.anims.create({ key: 'gags-door-slide', frames: gf('door-slide', 1), frameRate: 8 });
        // (A "Do Not Disturb" door: open on the guest, held there, then shut.)
        this.anims.create({ key: 'gags-dnd-open', frames: gf('door-burst-full', 1, 6), frameRate: 13 });
        this.anims.create({ key: 'gags-dnd-shut', frames: gf('door-burst-full', 6), frameRate: 13 });
        // (The hop onto the tray at her run's own 14 a second, then the ride; its last four wheel on.)
        for (const k of ['tray-ride', 'tray-ride3', 'tray-ride1', 'tray-ride5']) {
            this.anims.create({ key: `gags-${k}`, frames: gf(k, 0, 9, i => (i < 3 ? 71 : 95)) });
            this.anims.create({ key: `gags-${k}-wheel`, frames: gf(k, 5, 9), frameRate: 9, repeat: -1 });
        }
        this.anims.create({ key: 'gags-chair', frames: gf('chair-collapse', 1), frameRate: 10 });
        // (15: her drop under the drill's boat, from her run (its frame 0, left out), then her crawl on all fours.)
        const dm = this.cache.json.get('drill-meta');
        // (Quick, the user, 2026-11-21: "now there is a delay": from its third frame, at 20 a second.)
        this.anims.create({ key: 'drill-drop', frames: dm.drop.slice(2).map(f => ({ key: 'drill', frame: f })), frameRate: 20 });
        this.anims.create({ key: 'drill-crawl', frames: dm.crawl.map(f => ({ key: 'drill', frame: f })), frameRate: 10, repeat: -1 });
        // (7a: the trip and the dive quick, 240 ms from the hit to her landing on the chair (the user: "reduce the delay"); the rest at 10 a second.)
        this.anims.create({ key: 'gags-sledge', frames: gf('chair-sledge', 1, undefined, i => [40, 40, 50, 50, 60][i] ?? 100), frameRate: 10 });
        this.anims.create({ key: 'gags-jog-bowled', frames: gf('jog-bowled', 1), frameRate: 14 });
        for (const n of [1, 3, 5, 7, '-stand']) this.anims.create({ key: `gags-jog-spin${n}`, frames: gf(`jog-spin${n}`, 1), frameRate: 14 });
        this.anims.create({ key: 'gags-jog-shoved', frames: gf('jog-shoved', 1), frameRate: 14 });
        // (14a, 14b: stiff as a plank onto her back or her face, from her stand or a quarter of her run; then lying
        // there, the butterflies circling, at her dazed clips' pace.)
        for (const w of ['back', 'front']) {
            for (const n of [1, 3, 5, 7, '-stand']) this.anims.create({ key: `gags-ball-${w}${n}`, frames: gf(`ball-${w}${n}`, 1), frameRate: 14 });
            this.anims.create({ key: `gags-ball-${w}-lie`, frames: gf(`ball-${w}-lie`), frameRate: 6, repeat: -1 });
        }
        this.anims.create({ key: 'gags-gull-flail', frames: gf('gull-flail', 1), frameRate: 10 });
        this.anims.create({ key: 'gags-gull-run', frames: gf('gull-run', 1), frameRate: 12, repeat: -1 });
        // (16, a sprinkler: drenched where she stands, or stopping short from her run at its own 14 a
        // second; then a sneeze, and she squelches off.)
        this.anims.create({ key: 'gags-sprinkler-stand', frames: gf('sprinkler-stand', 1), frameRate: 10 });
        for (const n of [1, 3, 5, 7]) this.anims.create({ key: `gags-sprinkler-run${n}`, frames: gf(`sprinkler-run${n}`, 1, 9, i => (i < 3 ? 71 : 95)) });
        this.anims.create({ key: 'gags-sprinkler-sneeze', frames: gf('sprinkler-sneeze', 1), frameRate: 10 });
        this.anims.create({ key: 'gags-sprinkler-walk', frames: gf('sprinkler-walk', 1), frameRate: 8, repeat: -1 });
        // (17, the sauna's steam: her hair a huge puff, she fans herself, then swoons and sits.)
        this.anims.create({ key: 'gags-steam-fan', frames: gf('steam-fan', 1), frameRate: 10 });
        this.anims.create({ key: 'gags-steam-swoon', frames: gf('steam-swoon', 1), frameRate: 9 });
        this.anims.create({ key: 'gags-flare-blink', frames: gf('flare-blink', 1), frameRate: 8 });
        this.anims.create({ key: 'gags-flare-cough', frames: gf('flare-cough', 1), frameRate: 9 });
        // (23, a "Do Not Disturb" door opened on its guest: a startled hop, her hands over her eyes, blushing; then off
        // on tiptoe, two tiny steps a round, quick: the user, 2026-11-19, "make her move faster", and again: 26 ms a frame. Frame 0 of the cover
        // is her standing, shown already; of the tiptoe, the cover's last.)
        if (gg.anims['dnd-cover']) {
            this.anims.create({ key: 'gags-dnd-cover', frames: gf('dnd-cover', 1), frameRate: 1000 / 90 });
            this.anims.create({ key: 'gags-dnd-tiptoe', frames: gf('dnd-tiptoe', 1), frameRate: 1000 / 26, repeat: -1 });
        }
        // Bumbot, made again (plan-the-rest §7a, 2026-11-24; tools/build_sprites.py's `BUMBOT`): every clip from the one
        // picture the user chose. What he does at a spot loops with a pause between rounds; the run is his escape.
        const cat = this.cache.json.get('bumbot-meta');
        const catFrames = (name, order = cat.anims[name].map((_, i) => i)) =>
            order.map(i => ({ key: 'bumbot', frame: cat.anims[name][i] }));
        const span = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
        const clip = (key, name, fps, { order, repeat = 0, delay = 0 } = {}) =>
            this.anims.create({ key: `bumbot-${key}`, frames: catFrames(name, order), frameRate: fps, repeat, repeatDelay: delay });
        // On his feet.
        clip('idle', 'idle', 8, { repeat: -1, delay: 1600 });
        clip('walk', 'walk', 10, { repeat: -1 });
        clip('run', 'run', BUMBOT.runFps, { repeat: -1 });
        clip('look-back', 'look-back', 10);
        clip('turn', 'turn', 12);
        clip('stretch', 'stretch', 8);
        clip('shake', 'shake', 12);
        // (Eating: his head is down from the fourth frame on; the bites loop.)
        clip('eat', 'eat', 8, { order: span(3, 16), repeat: -1 });
        clip('crawl', 'crawl', 12, { order: span(7, 16), repeat: -1 });
        // His jump, three ways. `jump`: from the crouch to the crouch he lands in, each frame set on its own lowest
        // pixel (the pool's scene places him by his paws and paces it, at 12 a second: src/world/lido.js). `leap`: up and
        // through the air, held on its last frame, for a leap the game moves him through. `startle`: straight up on
        // the spot with the clip's own rise, to his front paws coming down (a near-catch: ShipScene's `nearCatch`).
        clip('jump', 'leap', 12, { order: span(1, 12) });
        clip('leap', 'leap', 22, { order: span(3, 9) });
        clip('startle', 'jump', BUMBOT.startleFps, { order: span(3, 10) });
        clip('land', 'jump', 16, { order: span(10, 16) });
        // Sitting.
        clip('sit', 'sit', 10);
        clip('sat', 'sat', 8, { repeat: -1, delay: 2200 });
        clip('stand-up', 'stand-up', 12);
        clip('wash', 'wash', 9, { repeat: -1, delay: 500 });
        clip('bat', 'bat', 11, { repeat: -1, delay: 350 });
        // (At the first pool's rim, a paw down at the water: its frames reach under his floor, `BUMBOT.under` px.)
        clip('fish', 'fish', 10, { repeat: -1, delay: 900 });
        // Lying.
        clip('loaf', 'loaf', 10);
        clip('loaf-rest', 'loaf-rest', 6, { repeat: -1, delay: 1800 });
        clip('loaf-up', 'loaf-up', 12);
        clip('lie-down', 'lie-down', 10);
        clip('asleep', 'asleep', 5, { repeat: -1 });
        clip('wake', 'wake', 12);
        // (On the stage's fly rope: the catch, then holding on. Its frames reach under his floor too.)
        clip('rope', 'rope', 14);
        // (The welcome screen and the intro are the ship scene's own: src/intro.js.)
        this.scene.start('ship');
    }
}
