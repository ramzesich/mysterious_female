// The Medical Center (deck 3; plan-the-rest §7j, the user, 2026-12-07): a room with nobody in it. Three plain moments by E, with
// empty hands, again at every E; not secrets, no chime, no count. Any key after each one's main part ends it.
import { MEDICAL } from '../config.js';
import { sfx } from '../sfx.js';

export const medical = {
    // E at the desk: she steps beside the bell, brings her hand down on it (her `bell-tap`, the bell's button down while
    // her palm is on it), waits, looks round; nobody comes: she turns to us and shrugs, free as it plays.
    deskBell(thing) {
        const s = this.scene, w = this.world, her = s.player, M = MEDICAL.bell;
        const frames = s.cache.json.get('her-meta').anims['bell-tap'];
        if (w.carry || s.holding || s.towel || !frames) return false;
        const bell = thing.items[0], side = her.x < bell.x ? -1 : 1;
        this.momentAt = s.time.now;
        w.cut(async () => {
            await this.stepTo(bell.x + side * M.stand, side > 0);
            for (const [k, ms] of M.frames) {
                her.anims.stop();
                her.setTexture('her', frames[k]);
                bell.setFrame(k === M.hit ? 'desk-bell-down' : 'desk-bell');
                if (k === M.hit) sfx.at(bell.x, bell.y).deskBell();
                await w.wait(ms);
            }
            s.pose('stand');
            if (await this.waitOrKey(M.wait)) return;
            // (Her look round at its own pace, not her run's leftover one: her shrug's rule.)
            const pace = her.anims.timeScale;
            her.anims.timeScale = 1;
            her.anims.play('her-idle-look');
            const cut = await this.waitOrKey(her.anims.currentAnim.duration);
            her.anims.timeScale = pace;
            s.pose('stand');
            if (cut) return;
            s.mode = 'play';
            s.shrug();
        });
        return true;
    },

    // E at the eye chart: she turns her back to us and looks at it, scratches the back of her head and stays so a moment,
    // then turns to us and shrugs (the user, 2026-12-07: covering an eye, the plan's, did not read from behind).
    eyeChart(thing) {
        const s = this.scene, w = this.world, her = s.player, M = MEDICAL.chart;
        const frames = s.cache.json.get('her-meta').anims['head-scratch'];
        if (w.carry || s.holding || s.towel || !frames) return false;
        const left = her.flipX;
        this.momentAt = s.time.now;
        w.cut(async () => {
            await this.stepTo(thing.x, false);
            s.pose('back');
            let key = await this.waitOrKey(M.look);
            for (const [k, ms] of M.frames) {
                if (key) break;
                her.anims.stop();
                her.setTexture('her', frames[k]);
                key = await this.waitOrKey(ms);
            }
            if (!key) {
                s.pose('back');
                key = await this.waitOrKey(M.after);
            }
            s.pose('stand');
            her.setFlipX(left);
            if (key) return;
            s.mode = 'play';
            s.shrug();
        });
        return true;
    },

    // A few steps to a spot, facing the way given once there.
    async stepTo(x, left) {
        const s = this.scene, her = s.player;
        her.body.setVelocity(0, 0);
        if (Math.abs(her.x - x) > 1) {
            s.pose('run', 0.6);
            her.setFlipX(x < her.x);
            await this.world.tween({ targets: her, x, duration: Math.abs(x - her.x) * 9 + 40 });
            s.pose('stand');
        }
        her.x = x;
        her.setFlipX(left);
    },

    // So long, or until a key is pressed afresh: whether one was. (Not one still held from her walk here, and not the E
    // that began it, `momentAt`.)
    waitOrKey(ms) {
        const s = this.scene, KEYS = ['left', 'right', 'up', 'down', 'jump', 'dash', 'throw', 'activate', 'escape'];
        return new Promise(done => {
            let t = 0;
            const step = (time, delta) => {
                const key = s.time.now > this.momentAt + 50 && KEYS.some(k => s.controls.state[`${k}Pressed`]);
                t += delta;
                if (!key && t < ms) return;
                s.events.off('update', step);
                done(key);
            };
            s.events.on('update', step);
        });
    },
};
