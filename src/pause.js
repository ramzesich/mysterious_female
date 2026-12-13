// The pause screen (docs/plan-pause.md; the user's design, 2026-12-10). Esc, or the controller's Menu, while she plays
// (scenes too; not while something Esc closes is open: the ship scene's `canPause`): the ship scene is paused and the
// game's time held, so that every clock read from it (scenes, timers, `time.now` everywhere) goes on after it as if no
// time had passed; its sound held too. Over it: PAUSE in the name's lettering, three options in the rows' lettering
// (nothing chosen until ↑ or ↓), only once the finale is over a second line and the found things' rows as the win screen
// counts them (those above nothing; until then no counts at all: the user, 2026-12-13), and the line that says how to go back. Loading from the last checkpoint and restarting
// ask first; the language switches at once.
import { VIEW, WIN, PAUSE, TITLE_BANDS, SAVE_KEY } from './config.js';
import { pixelText } from './pixeltext.js';
import { t, nextLanguage } from './lang.js';
import { Controls } from './controls.js';

// --- The game's time held while paused ---------------------------------------------------------------------------------
// Every step of the game (drawn or not: the playtests' stepped clock calls them itself) is given the loop's time less
// all the time spent paused; while paused, the moment it was paused.
let offset = 0, heldAt = null, lastRaw = 0;

export function installClock(game) {
    if (game.__pauseClock) return;
    game.__pauseClock = true;
    for (const name of ['step', 'headlessStep']) {
        const step = game[name].bind(game);
        game[name] = (time, delta) => {
            lastRaw = time;
            return step(heldAt != null ? heldAt - offset : time - offset, delta);
        };
    }
    // (The loop calls the step it was started with, bound before this: it is given the wrapped one.)
    if (game.loop.callback) game.loop.callback = game.config.renderType === Phaser.HEADLESS ? game.headlessStep : game.step;
}

export function holdClock(on) {
    if (on && heldAt == null) heldAt = lastRaw;
    else if (!on && heldAt != null) {
        offset += lastRaw - heldAt;
        heldAt = null;
    }
}

// --- Restart: the save kept as a backup, a new one begun, the welcome screen -------------------------------------------
function restartGame() {
    try {
        const kept = localStorage.getItem(SAVE_KEY);
        if (kept) localStorage.setItem(`${SAVE_KEY}-backup-${new Date().toISOString().replace(/[:.]/g, '-')}`, kept);
        localStorage.removeItem(SAVE_KEY);
    } catch { /* no storage: nothing was kept */ }
    // (Back to the welcome screen: the flags that start the game somewhere, or skip the screen, are left off.)
    const q = new URLSearchParams(location.search);
    for (const k of ['play', 'at', 'intro', 'did', 'reset', 'keeps', 'books', 'stay']) q.delete(k);
    const rest = q.toString();
    location.assign(location.pathname + (rest ? `?${rest}` : ''));
}

const OPTIONS = ['pause.load', 'pause.restart', 'pause.language'];
const NAME = '#fdcbb0', GOLD = '#f9c22b', WHITE = '#ffffff';

export class PauseScene extends Phaser.Scene {
    constructor() {
        super('pause');
    }

    create({ ship }) {
        this.ship = ship;
        this.controls = new Controls(this);
        Object.assign(this.controls, { device: ship.controls.device, padIndex: ship.controls.padIndex });
        this.controls.update();             // (what is held now, the key that paused, is not a press here)
        this.sel = null;                    // nothing chosen until ↑ or ↓ (the user)
        this.asking = null;                 // the option whose question is shown
        this.items = [];
        this.draw();
    }

    // The whole screen, drawn again on every change (a choice, a question, the language, the device).
    draw() {
        this.items.forEach(o => o.destroy());
        const s = this, P = PAUSE, cx = VIEW.width / 2, story = this.ship.world.story;
        const items = this.items = [];
        const add = o => (items.push(o), o);
        const words = (key, text, colour) => story.winWords(`pause-${key}`, text, colour);
        this.device = this.controls.device;
        add(s.add.rectangle(0, 0, VIEW.width, VIEW.height, 0x0d0b14, WIN.dim).setOrigin(0));
        add(s.add.image(cx, P.titleY, pixelText(s, 'pause-title', 'T', t('pause.title'), { bands: TITLE_BANDS, thick: 2 })).setScale(2));
        OPTIONS.forEach((key, i) => {
            const on = i === this.sel, y = P.optionY + i * P.optionStep;
            const w = words(`option-${i}`, t(key), on ? GOLD : NAME);
            add(s.add.image(cx - P.half, y, w.key).setOrigin(0, 0.5).setScale(2));
            if (on) add(s.add.image(cx - P.half - 22, y + 1, 'tangerine').setScale(3));
        });
        // The rows, once the finale is over: only those above nothing, as the win screen says them.
        const done = this.ship.world.save.flags.includes('home');
        const rows = done ? story.foundRows().filter(([, n]) => n > 0) : [];
        this.rows = rows.map(([key, n, of]) => [key, of != null ? t('win.of', n, of) : String(n)]);
        const rules = rows.length ? P.rules : P.rules.slice(0, 1);
        for (const y of rules) add(s.add.rectangle(cx - P.half, y, 2 * P.half, 2, P.rule).setOrigin(0));
        if (this.asking != null) {
            const key = OPTIONS[this.asking];
            [`${key}.ask`, `${key}.ask2`].forEach((k, i) => {
                const w = words(`ask-${i}`, t(k), i ? NAME : WHITE);
                add(s.add.image(cx - w.w, P.askY + i * P.askStep, w.key).setOrigin(0).setScale(2));
            });
        } else {
            this.rows.forEach(([key, count], i) => {
                const y = P.tableY + i * P.step;
                const name = words(`row-${i}`, t(key), NAME);
                const n = words(`row-${i}-n`, count, WHITE);
                add(s.add.image(cx - P.half, y, name.key).setOrigin(0).setScale(2));
                add(s.add.image(cx + P.half - 2 * n.w, y, n.key).setOrigin(0).setScale(2));
            });
        }
        // (The line at the foot, as the win screen's.)
        const pad = this.device === 'pad' ? '.pad' : '';
        const go = add(s.add.text(cx, VIEW.height - 34, t((this.asking != null ? 'pause.confirm' : 'pause.go') + pad),
            { fontFamily: 'Verdana, sans-serif', fontSize: '15px', color: '#ffffff', stroke: '#1d2b53', strokeThickness: 4 }).setOrigin(0.5));
        s.tweens.add({ targets: go, alpha: { from: 0.4, to: 1 }, duration: 700, yoyo: true, repeat: -1 });
        this.goText = go.text;
    }

    update() {
        const i = this.controls.update();
        if (this.controls.device !== this.device) this.draw();
        if (this.asking != null) {
            if (i.okPressed) this.act(this.asking);
            else if (i.escapePressed) {
                this.asking = null;
                this.draw();
            }
            return;
        }
        if (i.escapePressed) {
            this.ship.leavePause();
            return;
        }
        if (i.upPressed || i.downPressed) {
            const last = OPTIONS.length - 1;
            this.sel = this.sel == null ? (i.downPressed ? 0 : last) : Math.max(0, Math.min(last, this.sel + (i.downPressed ? 1 : -1)));
            this.draw();
        } else if (i.okPressed && this.sel != null) {
            if (OPTIONS[this.sel] === 'pause.language') {
                nextLanguage();
                this.draw();
            } else {
                this.asking = this.sel;
                this.draw();
            }
        }
    }

    act(n) {
        if (OPTIONS[n] === 'pause.restart') restartGame();
        else this.ship.leavePause('load');
    }

    // For the playtests: what the screen shows.
    state() {
        return { sel: this.sel, asking: this.asking == null ? null : OPTIONS[this.asking], rows: this.rows, go: this.goText,
                 rules: this.items.filter(o => o.type === 'Rectangle' && o.height === 2).length };
    }
}
