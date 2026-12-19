// Whole starts, for a play-test from some way into the game (the user, 2026-12-19): `?start=<name>` is written out into the flags the game knows already
// (README: `at`, `cards`, `regions`, `did`, `tangerines`), before anything reads them. Whatever else the link says stays, and wins.
// `deck11`: her first step on deck 11, up the forward stairs out of region 5, with what the way there has given her (read from the `golden` playtest at that moment: three cards, the dash,
// the crawl, the swimmers' badge, near-catches 1 to 4) and a dozen tangerines of the thirty or so that lie on decks 3 to 9.
const STARTS = {
    deck11: {
        play: '', at: 'wedding11', cards: 'deck,ent,hk', regions: '1,2,3,4,5,6', tangerines: '12',
        did: 'bb1,lunch,morsow,glimpse1,bb2,bb3,stage_clear,pills,hint_crawl,hint_throw,cart_free,steward,steward_gone,bb4,cart_linen,duct',
    },
};

const url = new URL(location.href), own = STARTS[url.searchParams.get('start')];
if (own) {
    for (const [k, v] of Object.entries(own)) if (!url.searchParams.has(k)) url.searchParams.set(k, v);
    history.replaceState(null, '', url);
}
