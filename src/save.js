import { SAVE_KEY, devFresh } from './config.js';

// Progress lives in the browser (localStorage) and is written at every checkpoint (§5.5).

function emptySave() {
    // `regions` she has opened (§6.1.3), her `cards`, the `flags` of what has happened (Bumbot's
    // beats, the horn, the wedding...), the one-way doors and trunks `opened` both ways.
    // Her `verbs` (the dash, crawling, the grip socks, the parasol: §6.1.2), the library's `books`
    // (number -> "held", "returned"; `bookOrder` the order she got them in, for the row she chooses from; `read` the ones she
    // has read), her pocket `items`, the quirks
    // and secrets she has `seen`; the tangerines lying `loose` where they stopped (src/world/tangerine.js);
    // the things she has found (`keeps`, "keep:<whose>:<name>", docs/plan-three-uses.md §4.1); the tangerines knocked off
    // their place before she had them (`spilled`: in `collected` so that they are not put back, not counted as found until
    // she picks them up, src/world/hazards.js's `fruitOff`); the tangerines `given` her, over and over, for what she does (how
    // many: one for each towel animal, src/world/towelart.js; counted as found); the `turns` of what goes round and round (Guest Services'
    // `letter`s, her `song`s at the Spinnaker's piano): the last one of each, by its name (the user, 2026-12-18).
    return { activated: [], collected: [], broken: [], opened: [], cards: [], regions: [], flags: [], verbs: [], books: {}, bookOrder: [], read: [],
             items: [], seen: [], tangerines: 0, loose: [], keeps: [], spilled: [], given: 0, turns: {}, lastCheckpoint: null };
}

export function loadSave() {
    // (While the game is made, every load is a new game: `DEV_FRESH` in src/config.js.)
    if (devFresh()) return emptySave();
    if (new URLSearchParams(location.search).has('reset')) {
        localStorage.removeItem(SAVE_KEY);
    }
    try {
        const data = JSON.parse(localStorage.getItem(SAVE_KEY));
        return data ? { ...emptySave(), ...data } : emptySave();
    } catch {
        return emptySave();
    }
}

export function writeSave(save) {
    if (devFresh()) return;
    localStorage.setItem(SAVE_KEY, JSON.stringify(save));
}

/** What goes round and round: the one of `list` after the last she had (`turns` in the save), told apart by its `name` field. */
export function nextTurn(save, kind, list, name) {
    return list[(list.findIndex(q => q[name] === save.turns[kind]) + 1) % list.length];
}

/** She has had it: the next time, on this load or another, the one after it. */
export function tookTurn(save, kind, name) {
    save.turns[kind] = name;
    writeSave(save);
}
