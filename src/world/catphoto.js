// The Photo Gallery's cat photo (deck 6, 157.4 m, `sec_cat_photo`; the secrets' refinement 21, the user, 2026-12-06):
// one of the gallery's photos is Bumbot sitting on a ship's deck. Standing under it a second, or ↑ there (the world's
// quirk, src/world/world.js `updateQuirks`): she looks at it, her back to us; in the photo he yawns and lazily walks out
// of the picture to the right; the chime; she turns to us and shrugs. The photo stays empty until her next respawn
// (`respawned`) or a reload (nothing of it is kept but the secret); under the empty photo nothing happens. No pulse.
// Its pictures are whole framed photos, one a frame (tools/build_cat_photo.py: his own game art shrunk); the round is
// played by one clock from its start (`update`).
import { CAT_PHOTO } from '../config.js';

export class CatPhoto {
    constructor(world, thing) {
        const s = world.scene, D = s.DEPTH;
        this.world = world;
        this.scene = s;
        this.thing = thing;         // the world's quirk: { id, x, y (the floor), dy (px up, the photo's foot), reach }
        this.meta = s.cache.json.get('cat-photo');
        this.ok = !!this.meta && s.textures.exists('cat-photo');
        this.state = 'sat';         // 'sat', 'look' (she turns to it), 'round' (he yawns and goes), 'gone'
        if (!this.ok) return;
        this.roundMs = this.meta.round.reduce((n, [, ms]) => n + ms, 0);
        // (Behind her as the gallery's photos are, at the depth the placeholder had as a prop with `back`.)
        this.img = s.add.image(thing.x, thing.y - thing.dy, 'cat-photo', this.meta.sit).setOrigin(0.5, 1).setDepth(D.decor + 0.11);
        world.add([this.img]);
    }

    get ready() { return this.ok && this.state === 'sat'; }

    // Set off by the quirk (standing still, or ↑): her look, his round, the chime, her shrug.
    look() {
        const w = this.world, s = this.scene;
        if (!this.ready || w.carry || s.holding) return false;
        this.state = 'look';
        w.cut(async () => {
            s.pose('back');
            await w.wait(CAT_PHOTO.lookMs);
            this.state = 'round';
            this.from = s.time.now;
            await w.wait(this.roundMs + CAT_PHOTO.afterMs);
            this.state = 'gone';
            this.img.setFrame(this.meta.empty);
            s.pose('stand');
            w.secretFound(this.thing.id);
            s.mode = 'play';
            s.shrug();
        });
        return true;
    }

    update(dt, time) {
        if (!this.ok || this.state !== 'round') return;
        const k = time - this.from;
        let at = 0, frame = this.meta.empty;
        for (const [f, ms] of this.meta.round) {
            if (k < at + ms) { frame = f; break; }
            at += ms;
        }
        if (this.img.frame.name !== frame) this.img.setFrame(frame);
    }

    // Back at her checkpoint after a scare: he sits in the photo again (the user, 2026-12-06).
    respawned() {
        if (!this.ok || this.state !== 'gone') return;
        this.state = 'sat';
        this.img.setFrame(this.meta.sit);
        this.thing.again = 0;
    }
}
