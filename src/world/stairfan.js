// The fan on the aft stairs (the user, 2026-12-14, 10BH: he stood beside them with his beer, "What's this guy's purpose here?"; 2026-12-15, 11BY): he sits on
// them waiting for the Sports Bar to open, chin on his fist, his mug empty, and is what keeps her from going up: no rope and no sign, as the stuck sofa. On
// the flight from deck 10 until she comes to deck 11, then on the one up to deck 12 until she has been there; in the Sports Bar after. A rest, a sigh with
// the mug swinging, over and over, one clock (`STAIRFAN` in src/config.js). Out of her reach: no dash, no tangerine. Drawn just behind where she is on a flight
// (`playerBehind`: she comes up out of the floor in front of him), the glass railing in front of him, with the sofa's light wash. His picture: tools/build_stairfan.py.

import { STAIRFAN as C } from '../config.js';

const ROUND = [...Array(C.rest).fill(0), ...Array(12).keys()];

export class StairFan {
    constructor(world, def) {
        const s = world.scene;
        this.world = world;
        this.scene = s;
        this.def = def;                 // { x, y: the stairs' foot on its floor; way: the flight's, from its foot up; block; after: the block that must be gone first }
        // (His feet on the third step, his bottom on the fourth: the steps are 9 px up and 11 along, his toes over the edge. Drawn facing aft.)
        this.pic = s.add.image(def.x + (def.way > 0 ? C.at[0] : -C.at[0] - 96), def.y - C.at[1], 'stairfan', 0).setOrigin(0).setFlipX(def.way > 0)
            .setDepth(s.DEPTH.playerBehind - 0.02);
        this.pic.hlLevel = { x: def.x, y: def.y, route: 'inside', washOwn: C.wash };
        world.add([this.pic]);
        this.at = -1;
    }

    get on() {
        const p = this.scene.progress;
        return !p.blockLifted(this.def.block) && (!this.def.after || p.blockLifted(this.def.after));
    }

    update(dt, time) {
        const on = this.on, s = this.scene;
        if (on !== this.pic.visible) this.pic.setVisible(on);
        if (!on) return;
        s.highlight?.restPicture(this.pic, 1, this.def.x, this.def.y);
        const n = Math.floor(time / C.frameMs) % ROUND.length;
        if (n === this.at) return;
        this.at = n;
        this.pic.setFrame(ROUND[n]);
    }

    state() { return { on: this.on, n: this.at, frame: Number(this.pic.frame.name), visible: this.pic.visible }; }
}
