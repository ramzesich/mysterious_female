// The couple at the Great Outdoors' last table (deck 11, 241 m; the user, 2026-12-15: "3", 11DH): he sleeps; she takes her sun hat off, leans across the table and sets
// it on his head, sits down laughing, freezes as his head comes up, and once he sleeps on takes it back. The background: Bumbusik passes in front, and "Neither the
// dash nor the tangerines affect them". One clock: the round's list in assets/ship/hatpair/pair.json (tools/build_hat_pair.py), his breathing on a round of its own.
// Her chair is the map's own piece, moved with her.

export class HatPair {
    constructor(world, def) {
        const s = world.scene, M = this.meta = s.cache.json.get('hatpair-meta'), depth = s.DEPTH.decor + 0.12;
        this.world = world;
        this.scene = s;
        this.def = def;
        const at = d => s.add.sprite(def.x + M.dx, def.y - M.h, 'hatpair', 0).setOrigin(0, 0).setDepth(d);
        this.body = at(depth);
        this.over = at(depth + 0.0001);
        world.add([this.body, this.over]);
        this.chair = s.worldLayer.list.find(o => String(o.frame?.name).startsWith('patio-chair') && Math.abs(o.x - (def.x - 20)) < 3 && Math.abs(o.y - def.y) < 3);
        this.chairX = this.chair?.x;
        this.t = 0;
        this.breath = 0;
        this.step = 0;
        this.show();
    }

    show() {
        const M = this.meta, [frame, dx] = M.steps[this.step];
        this.body.setFrame(Math.floor(this.breath / M.breathMs) % M.breath);
        this.over.setFrame(frame);
        if (this.chair) this.chair.x = this.chairX + dx;
    }

    update(dt) {
        const M = this.meta;
        this.breath = (this.breath + dt * 1000) % (M.breath * M.breathMs);
        this.t += dt * 1000;
        while (this.t >= M.steps[this.step][2]) {
            this.t -= M.steps[this.step][2];
            this.step = (this.step + 1) % M.steps.length;
        }
        this.show();
    }

    // (For the tests.)
    state() {
        return { step: this.step, frame: Number(this.over.frame.name), body: Number(this.body.frame.name), chair: this.chair ? this.chair.x - this.chairX : null };
    }
}
