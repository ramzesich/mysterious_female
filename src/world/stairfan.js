// The fan on the aft stairs, deck 10 up to the Sports Bar's deck (the user, 2026-12-14, 10BH: he stood beside them with his beer, "What's
// this guy's purpose here?"): he sits on them behind the "BIG GAME" rope, beer in hand, and is what keeps her from going up: a long
// drink, a rest, two cheers, over and over, one clock (`STAIRFAN` in src/config.js). Gone with the rope (`BLOCKS`, `fans`); in the
// Sports Bar after. Out of her reach, as the men at the stuck sofa: no dash, no tangerine. Drawn where she is on a flight
// (`playerBehind`), the glass railing in front of him, with the sofa's light wash. His picture: tools/build_stairfan.py.

import { STAIRFAN as C } from '../config.js';
import { sfx } from '../sfx.js';

const run = n => [...Array(n).keys()];
const ROUND = [...Array(8).fill(0), 1, 2, 3, 4, 5, 6, 7, 6, 7, 8, 9, 10, 11, ...Array(8).fill(0), ...run(12).map(i => 12 + i), ...run(12).map(i => 12 + i)];
// (A gulp with the mug at his mouth, his shout as it goes up.)
const SIPS = [13, 16], SHOUTS = [31, 43];

export class StairFan {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x, y: the stairs' foot on its floor; block }
        // (His feet on the third step, his bottom on the fourth: the steps are 8 px up and 176 / 18 along.)
        this.pic = s.add.image(def.x + C.at[0], def.y - C.at[1], 'stairfan', 0).setOrigin(0).setDepth(s.DEPTH.playerBehind + 0.02);
        this.pic.hlLevel = { x: def.x, y: def.y, route: 'inside', washOwn: C.wash };
        world.add([this.pic]);
        this.at = -1;
    }

    get on() { return !this.scene.progress.blockLifted(this.def.block); }

    update(dt, time) {
        const on = this.on, s = this.scene;
        if (on !== this.pic.visible) this.pic.setVisible(on);
        if (!on) return;
        s.highlight?.restPicture(this.pic, 1, this.def.x, this.def.y);
        const n = Math.floor(time / C.frameMs) % ROUND.length;
        if (n === this.at) return;
        this.at = n;
        this.pic.setFrame(ROUND[n]);
        if (Math.abs(s.player.x - this.def.x) > C.near) return;
        if (SIPS.includes(n)) sfx.at(this.def.x + 30, this.def.y).sip();
        if (SHOUTS.includes(n)) sfx.at(this.def.x + 30, this.def.y).fanCheer();
    }

    state() { return { on: this.on, n: this.at, frame: Number(this.pic.frame.name), visible: this.pic.visible }; }
}
