// The Sports Bar on deck 11 (the user, 2026-12-15, 11BY and 11CD): the whole room one picture in two states, closed until she has been on deck
// 12 (its screens and lights off, the shutter down, the stools and chairs up; the fans wait for it outside, and on the stairs; the waitress gets it ready,
// src/world/barwaitress.js) and open after (the match on, the fans in, the waitress behind the counter by the beer tap, wiping a mug, looking over at the
// screen: "shouldn't she stand behind the bar? (And thus not be affected by us and not affect us)"). It changes while she is a deck above. The pictures:
// tools/build_sportsbar.py.

import { BARWAITRESS } from '../config.js';

const C = BARWAITRESS.behind, ROUND = [...Array(C.rest).fill(0), ...Array(16).keys()];

export class SportsBar {
    constructor(world, def) {
        const s = this.scene = world.scene, at = s.DEPTH.decor + 0.005;
        this.world = world;
        this.def = def;                 // { x, y: its forward end on its floor; opens }
        // (Behind everyone and the doors, on the wall: the stage's depth. Open, she is between the room and its counter's front.)
        const pic = (k, over) => s.add.image(def.x, def.y, `sportsbar-${k}`).setOrigin(0, 1).setDepth(at + over);
        this.pics = { closed: pic('closed', 0), open: pic('open', 0) };
        this.front = pic('open-front', 0.002);
        this.her = s.add.image(def.x + C.at, def.y + 10 - C.up, 'sportsbar-waitress', 0).setOrigin(0.5, 1).setDepth(at + 0.001);
        world.add([...Object.values(this.pics), this.front, this.her]);
        this.update(0, 0);
    }

    get open() { return this.world.cond(this.def.opens); }

    update(dt, time) {
        const open = this.open;
        this.pics.closed.setVisible(!open);
        for (const o of [this.pics.open, this.front, this.her]) o.setVisible(open);
        if (open) this.her.setFrame(ROUND[Math.floor(time / C.frameMs) % ROUND.length]);
    }

    state() {
        return { open: this.open, shown: Object.keys(this.pics).filter(k => this.pics[k].visible), waitress: this.her.visible && Number(this.her.frame.name) };
    }
}
