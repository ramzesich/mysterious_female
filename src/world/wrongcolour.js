// The stylist and his client at the salon's forward mirror (deck 11, 57 m; the user, 2026-12-15: "giving the hair dresser and the lady their own sequence", "1", 11DR):
// the wrong colour. He pours a colour over her hair, rubs it in under the towel, whips the towel off: green. He freezes, takes the next bottle out of his apron and reads
// its label; blue; pink; her own red at last. He mops his brow, stands proud; she looks up, shakes her head, and it begins again. She sees none of it: she scrolls on her
// phone all the while, but as she looks up ("a phone which she scrolls endlessly"). The background: Bumbusik passes in front, and neither her dash nor a tangerine
// reaches them (the user: "1", "1"). Two layers, two clocks: the round's list in assets/ship/salon/colour.json (tools/build_salon.py, from
// assets/source/people/wrongcolour-raw/scene.py), and her phone's.

export class WrongColour {
    constructor(world, def) {
        const s = world.scene, M = this.meta = s.cache.json.get('colour-meta'), depth = s.DEPTH.decor + 0.12;
        this.def = def;                 // { id, x: the pictures' left edge, y }
        const at = (key, d, [x, y]) => s.add.sprite(def.x + x, def.y - M.floor + y, key, 0).setOrigin(0, 0).setDepth(d);
        this.pair = at('colour', depth, M.pair);
        this.phone = at('colour-phone', depth + 0.0001, M.phone);
        world.add([this.pair, this.phone]);
        this.t = this.scroll = this.step = 0;
        this.show();
    }

    show() {
        const M = this.meta;
        this.pair.setFrame(M.steps[this.step][0]);
        this.phone.setFrame(Math.floor(this.scroll / M.thumbMs) % M.flicks);
    }

    update(dt) {
        const M = this.meta;
        this.t += dt * 1000;
        while (this.t >= M.steps[this.step][1]) {
            this.t -= M.steps[this.step][1];
            this.step = (this.step + 1) % M.steps.length;
        }
        // (As she looks up the flick runs out, and her finger rests till she looks down again.)
        const rests = this.step >= M.up[0] && this.step < M.up[1] && Math.floor(this.scroll / M.thumbMs) % M.flicks >= M.rest;
        if (!rests) this.scroll = (this.scroll + dt * 1000) % (M.flicks * M.thumbMs);
        this.show();
    }

    // (For the tests.)
    state() {
        return { step: this.step, frame: Number(this.pair.frame.name), phone: Number(this.phone.frame.name), hair: this.meta.hair[this.step], up: this.step >= this.meta.up[0] && this.step < this.meta.up[1] };
    }
}
