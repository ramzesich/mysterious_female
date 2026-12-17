// The game's two languages (the user, 2026-11-14): English, the default, and Ukrainian. Every text
// the game says to the player has both: the title, the win screen, a lock's popup, her own
// exclamations. `t(key, ...)` gives the text in the language chosen.
//
// What is not here, and stays as it is in both: the ship's own signs and plates (La Cucina, LINEN,
// DECK 5: they are part of the picture of an English-speaking ship), her «Кісюнічка!!!» (§3.2: the
// exact text), and everything said without words (the pictogram bubbles, ♥, ♪, !).
//
// The choice is kept in the browser (`bumbusik-lang`); `?lang=ua` or `?lang=en` sets it for one
// session without keeping it. Ukrainian is `ua` (the user, 2026-11-17: "uk is short for United
// Kingdom"); a choice kept as `uk` before is read as `ua`. The welcome screen's LANGUAGE button (src/intro.js) calls
// `nextLanguage()`.

const KEY = 'bumbusik-lang';

export const LANGUAGES = ['en', 'ua'];

const TEXTS = {
    en: {
        'language.name': 'English',
        // The welcome screen (docs/intro.md): the game's name and its two buttons. They are set in
        // capitals in the menu's own lettering, which has the letters these need and not every
        // other (tools/build_menu.py; the `lang` playtest says when one is missing).
        'title': 'Bumbusik',
        'menu.play': 'PLAY',
        'menu.language': 'LANGUAGE',
        // The first hint (the user asked for each line): how to move and jump, once as the intro hands her over
        // (2026-11-20; with the controller in use, its own buttons), and under it what E is for (2026-11-14; at her door
        // on its own until 2026-12-06). Directions are arrows for the keyboard and the
        // controller alike (the user, 2026-11-28: "concise and clear"; its D-pad and left stick both give them).
        'hint.move': '← and → to move, Space to jump',
        'hint.move.pad': '← and → to move, A to jump',
        'hint.interact': 'E to interact',
        'hint.interact.pad': 'X to interact',
        'hint.dash': 'D to dash',
        'hint.dash.pad': 'B to dash',
        // (Under it, what it takes: the user's words, 2026-12-17.)
        'hint.dash.cost': 'Costs a tangerine',
        'hint.dash.cost.pad': 'Costs a tangerine',
        // Her D with a load in her hands: no dash, so not her cry but this (the user, 2026-11-28).
        'cry.excuse': 'Excuse me!!!',
        // (Crawling, as Bumbot is gone into the linen room's vent: near-catch 4, 2026-11-24.)
        'hint.crawl': '↓ to crawl',
        'hint.round': 'Space at a partition to climb round it',
        'hint.round.pad': 'A at a partition to climb round it',
        'hint.climb': '↑ or ↓ with Space to climb up or down',
        'hint.climb.pad': '↑ or ↓ with A to climb up or down',
        'hint.crawl.pad': '↓ to crawl',
        // The throw, the first time a tangerine is hers (the user, 2026-11-28).
        'hint.throw': 'F to throw a tangerine, ↑ + F to lob',
        'hint.throw.pad': 'RT to throw a tangerine, ↑ + RT to lob',
        // Choosing a book to read, in an armchair or on her bed (the first time the row shows).
        'hint.read': '← and → to choose, ↓ to see the cover, E to read, Esc to get up',
        'hint.read.pad': '← and → to choose, ↓ to see the cover, X to read, B to get up',
        // Giving books back at the Library's trolley with more than one on her (the first time the row shows there).
        'hint.return': '← and → to choose, E to give it back, Esc to keep the rest',
        'hint.return.pad': '← and → to choose, X to give it back, B to keep the rest',
        // Under every hint on its plate in the middle of the screen: how to go on (the user, 2026-12-06).
        'hint.continue': 'Esc to continue',
        'hint.continue.pad': 'B to continue',
        // Stamped beside a given-back book's title in the row (the menu's plate lettering: capitals).
        'book.returned': 'RETURNED',
        // The win screen (§6.4).
        'win.tangerines': 'Tangerines found',
        'win.cat': "Bumbot's items found",
        'win.her': "Bumbusik's items found",
        'win.him': "Husband's items found",
        'win.photos': 'Pictures found',
        'win.books': 'Books returned',
        'win.secrets': 'Secrets found',
        'win.of': (n, of) => `${n} of ${of}`,
        'win.go': 'Press E: the ship is still yours to explore',
        'win.go.pad': 'Press X: the ship is still yours to explore',
        // The pause screen (docs/plan-pause.md; the user, 2026-12-10).
        'pause.title': 'PAUSE',
        'pause.load': 'Load from last checkpoint',
        'pause.restart': 'Restart the game',
        'pause.language': 'Language: English',
        'pause.load.ask': 'Are you sure you want to reload from the last checkpoint?',
        'pause.load.ask2': 'You will keep everything you found until now',
        'pause.restart.ask': 'Are you sure you want to restart the game?',
        'pause.restart.ask2': 'This will delete your progress!',
        'pause.go': 'Press Esc to resume',
        'pause.go.pad': 'Press B to resume',
        'pause.confirm': 'Press Enter to confirm, Esc to cancel',
        'pause.confirm.pad': 'Press A to confirm, B to cancel',
        // A lock she has no card for (§6.1.5).
        'lock.card': name => `🔒 ${name} card`,
        'card.deck': 'Deck', 'card.ent': 'Entertainment', 'card.hk': 'Housekeeping', 'card.off': "Officer's",
        // Her frights, one for each hazard (§5.6).
        'fright.vacuum': 'Eeek!', 'fright.bumped': 'Oops!', 'fright.bonked': 'Ouch!', 'fright.slipped': 'Whoa!', 'fright.tripped': 'Whoops!',
        'fright.drenched': 'Brrr!', 'fright.buried': 'Mmmph!', 'fright.startled': 'Oh, sorry!', 'fright.splashed': 'Aaah!',
        'fright.swooped': 'Shoo!', 'fright.fogged': 'Pfff!', 'fright.singed': 'Hot!', 'fright.zapped': 'Zzzt!', 'fright.blasted': 'Whoa!', 'fright.dusted': 'Cough!', 'fright.bonk': 'Ouch!',
        'fright.ride': 'Weeeee!',      // carried off on the vacuum (docs/plan-three-uses.md §1.6, 5b)
        'fright.bumpy': 'Ow-ow-ow!',   // bumped down the funnel's stairway on her bottom (21)
        'fright.whoa': 'Whoa-whoa-whoa!',   // her parasol blown inside out, she drops (22)
        // What she and the others say in a word.
        'say.thanks': 'Thank you!', 'say.occupied': 'Occupied!', 'say.oops': 'Oops!', 'call.kitty': 'Pss-pss-pss', 'say.ohno': 'Oh no, no, no!', 'say.whoa': 'Whoa!', 'say.hey': 'Hey!', 'say.meow': 'Meow!', 'say.brrr': 'Brrrr!',
        'say.knock': 'knock', 'say.ah1': 'Ah...', 'say.ah2': 'Ah... ah...', 'say.achoo': 'ACHOO!',
        // Washie by the aft lifts on deck 11, the user's and the player's own joke: his words as he sang them, the same in both languages; the last over her idles after.
        'washie.a': 'Washie, washie!', 'washie.b': 'Happy, happy!', 'washie.all': 'Washie, washie, happy, happy!', 'washie.hum': '♪ washie, washie…',
    },
    ua: {
        'language.name': 'Українська',
        'title': 'Бумбусік',
        'menu.play': 'ГРАТИ',
        'menu.language': 'МОВА',
        'hint.move': '← і → — рухатися, пробіл — стрибати',
        'hint.move.pad': '← і → — рухатися, A — стрибати',
        'hint.interact': 'E — взаємодіяти',
        'hint.interact.pad': 'X — взаємодіяти',
        'hint.dash': 'D — ривок',
        'hint.dash.pad': 'B — ривок',
        'hint.dash.cost': 'Коштує одну мандаринку',
        'hint.dash.cost.pad': 'Коштує одну мандаринку',
        'cry.excuse': 'Щоб вас дощ намочив!!!',
        'hint.crawl': '↓ — повзти',
        'hint.round': 'Пробіл біля перегородки — перелізти',
        'hint.round.pad': 'A біля перегородки — перелізти',
        'hint.climb': '↑ чи ↓ з пробілом — лізти вгору чи вниз',
        'hint.climb.pad': '↑ чи ↓ з A — лізти вгору чи вниз',
        'hint.crawl.pad': '↓ — повзти',
        'hint.throw': 'F — кинути мандаринку, ↑ + F — підкинути',
        'hint.throw.pad': 'RT — кинути мандаринку, ↑ + RT — підкинути',
        'hint.read': '← і → — вибрати, ↓ — обкладинка, E — читати, Esc — встати',
        'hint.read.pad': '← і → — вибрати, ↓ — обкладинка, X — читати, B — встати',
        'hint.return': '← і → — вибрати, E — повернути, Esc — залишити решту',
        'hint.return.pad': '← і → — вибрати, X — повернути, B — залишити решту',
        'hint.continue': 'Esc — продовжити',
        'hint.continue.pad': 'B — продовжити',
        'book.returned': 'ПОВЕРНЕНО',
        'win.tangerines': 'Мандаринок знайдено',
        'win.cat': 'Речей Бумбота знайдено',
        'win.her': 'Речей Бумбусіка знайдено',
        'win.him': 'Речей чоловіка знайдено',
        'win.photos': 'Світлин знайдено',
        'win.books': 'Книжок повернуто',
        'win.secrets': 'Секретів знайдено',
        'win.of': (n, of) => `${n} з ${of}`,
        'win.go': 'Натисни E: корабель і далі твій, гуляй скільки хочеш',
        'win.go.pad': 'Натисни X: корабель і далі твій, гуляй скільки хочеш',
        'pause.title': 'ПАУЗА',
        'pause.load': 'Завантажити з останнього чекпойнта',
        'pause.restart': 'Почати гру заново',
        'pause.language': 'Мова: українська',
        'pause.load.ask': 'Точно завантажити гру з останнього чекпойнта?',
        'pause.load.ask2': 'Усе знайдене досі залишиться',
        'pause.restart.ask': 'Точно почати гру заново?',
        'pause.restart.ask2': 'Увесь прогрес буде видалено!',
        'pause.go': 'Натисни Esc, щоб продовжити',
        'pause.go.pad': 'Натисни B, щоб продовжити',
        'pause.confirm': 'Enter — так, Esc — скасувати',
        'pause.confirm.pad': 'A — так, B — скасувати',
        'lock.card': name => `🔒 ${name} картка`,
        'card.deck': 'Палубна', 'card.ent': 'Розважальна', 'card.hk': 'Господарська', 'card.off': 'Офіцерська',
        'fright.vacuum': 'Іііі!', 'fright.bumped': 'Ой!', 'fright.bonked': 'Ай!', 'fright.slipped': 'Ой-йой!', 'fright.tripped': 'Ой-ой!',
        'fright.drenched': 'Бррр!', 'fright.buried': 'Мммф!', 'fright.startled': 'Ой, вибачте!', 'fright.splashed': 'Ааа!',
        'fright.swooped': 'Киш!', 'fright.fogged': 'Пхх!', 'fright.singed': 'Гаряче!', 'fright.zapped': 'Ой!', 'fright.blasted': 'Ого!', 'fright.dusted': 'Кхе-кхе!', 'fright.bonk': 'Дідько! Боляче!',
        'fright.ride': 'Уіііііііі!',
        'fright.bumpy': 'Ай-ай-ай!',
        'fright.whoa': 'Ой-ой-ой!',
        'say.thanks': 'Дякую!', 'say.occupied': 'Зайнято!', 'say.oops': 'Ой!', 'call.kitty': 'Киць-киць-киць', 'say.ohno': 'Ой-ой-ой!', 'say.whoa': 'Ой-йой!', 'say.hey': 'Гей!', 'say.meow': 'Мяу!', 'say.brrr': 'Брррр!',
        'say.knock': 'тук', 'say.ah1': 'А...', 'say.ah2': 'А... а...', 'say.achoo': 'АПЧХИ!',
        'washie.a': 'Washie, washie!', 'washie.b': 'Happy, happy!', 'washie.all': 'Washie, washie, happy, happy!', 'washie.hum': '♪ washie, washie…',
    },
};

function chosen() {
    const asked = new URLSearchParams(location.search).get('lang');
    if (LANGUAGES.includes(asked)) return asked;
    try {
        const kept = localStorage.getItem(KEY)?.replace(/^uk$/, 'ua');
        if (LANGUAGES.includes(kept)) return kept;
    } catch { /* no storage: the default */ }
    return LANGUAGES[0];
}

let lang = chosen();

export function language() {
    return lang;
}

// Chosen by the player: kept for the next time.
export function setLanguage(to) {
    if (!LANGUAGES.includes(to)) return lang;
    lang = to;
    try { localStorage.setItem(KEY, to); } catch { /* not kept, then */ }
    return lang;
}

export function nextLanguage() {
    return setLanguage(LANGUAGES[(LANGUAGES.indexOf(lang) + 1) % LANGUAGES.length]);
}

// The text for `key` in the language chosen (English where the other has none, the key itself
// where neither has). A text that takes numbers or names is a function of them.
export function t(key, ...args) {
    const text = TEXTS[lang][key] ?? TEXTS.en[key];
    if (text === undefined) return key;
    return typeof text === 'function' ? text(...args) : text;
}

// Does `key` have a text? (A fright with none shows "!".)
export function has(key) {
    return key in TEXTS.en;
}

// Every key, for the playtest: both languages must have the same.
export const KEYS = Object.fromEntries(LANGUAGES.map(l => [l, Object.keys(TEXTS[l])]));
