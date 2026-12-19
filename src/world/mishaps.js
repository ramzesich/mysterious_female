// How she takes a hit (docs/plan-three-uses.md §1.6): which of an obstacle's scenarios a hit is, by
// the two facts read at every hit, which side of her it is on and who was moving. The scenarios
// themselves (her word, her reaction with a tangerine on her, what stands in for her gag without
// one) are `MISHAP_SCENES` in src/config.js; the obstacles are `MISHAPS` there.

// `f`: { front: the hit is on the side she faces; she: she was moving toward it; it: it was moving
// toward her; faces: it faces her (a person: the porter, the jogger); lying: a thing at rest on the
// floor (a paper); crowded: someone stands just past it (the trolley's stewardess) }. Returns the scenario's number, as in the plan's tables.
const PICK = {
    chips: () => '1',
    popcorn: () => '1',
    disc: f => f.front ? '25a' : '1',       // (over it forward; from behind, her feet away: the user, 2026-12-17)
    // (Deck 9's golfer's ball, or a tangerine he putts, rolling under her foot: OY, the user, 2026-12-12.)
    golfball: () => '1',
    lead: () => '2',
    trays: () => '3',
    // A paper (the user, 2026-11-16): at her front, sliding at her or lying where she steps, her
    // leg goes up behind her and she falls on her belly; at her heel, from behind, her leg goes up
    // in front and she falls on her bottom. Standing still she slips too.
    papers: f => f.front ? '4a' : '4b',
    // (With none on her she rides it off either way, the user, 2026-11-16; with one, the side.)
    vacuum: f => f.front || f.she ? '5a' : '5b',
    // The suitcase: run into; rolled into her back; rolled into her front. With none on her she
    // rides it off in all three (the user, 2026-11-16); the side picks her reaction with one on her.
    suitcase: f => f.she ? '6a' : f.front ? '6c' : '6b',
    deckchair: f => f.front ? '7a' : '7b',
    // The porter: into his cart (he faces her) or into his back; standing, the cart pushes into her
    // front or reaches her back.
    cart: f => f.she ? (f.faces ? '8a' : '8d') : f.front ? '8b' : '8c',
    jogger: f => f.she && f.front ? (f.faces ? '9a' : '9d') : f.front ? '9b' : '9c',
    breakfast: f => f.front ? '10a' : '10b',
    // Her trolley: at her front, over it if no one stands just past it, else back off it; at her
    // back. The stewardess herself, her hands empty: bounced off.
    trolley: f => f.front ? (f.crowded ? '10d' : '10c') : '10e',
    stewardess: () => '10f',
    // (The Seven Seas' waiter, either way: she bounces off him as off her, the user, 2026-11-28.)
    waiter: () => '10f',
    jet: f => f.front ? '11a' : '11b',
    light: f => f.front ? '12a' : '12b',
    // A door: opening in her face (she faces it), or catching her just past it.
    door: f => f.front ? '13a' : '13b',
    ball: f => f.front ? '14a' : '14b',
    boat: () => '15',
    sprinkler: () => '16',
    steam: () => '17',
    towels: () => '18',
    bedsheet: () => '43',
    flare: () => '19',
    railgull: () => '20',
    funnelgull: () => '21',
    crossgull: () => '22',
    dnd: () => '23',
    balcony: () => '24',
    // A gym ball: at her front she trips over it, forward; at her back it bumps her onto her bottom (the user).
    gymball: () => '51',       // (25a, 25b until 2026-12-19)
    // A passenger run into (the user, 2026-11-28: "all of the passengers bounce her"): she bounces off and sits (10f,
    // as off the waiter), walking or standing, front or back. **The spin (9a) is not for one who walks** (the user's
    // play, 2026-11-29: "the spin will be played when only someone runs into her, or something approximately her size
    // or bigger, moves relatively fast into her. And the lamp in the theater"): head-on into one walking at her it
    // played until then. A passenger never walks into her standing: he stops and turns (`Queue`).
    passenger: () => '10f',
    // (Deck 8's flamingo dad's ring: thrown further back than off a passenger, row 62.)
    flamingo: () => '10g',
    // (A delivery robot run into: the bounce, as off a passenger; the user, 2026-12-02: "he also bounces her".)
    robot: () => '10f',
    // (A paper round's steward run into: she bounces off, as off the breakfast stewardess.)
    carrier: () => '10f',
    mop: () => '1',
    // The boy's car: as the balls, a trip forward at her front, a bump onto her bottom at her back.
    car: f => f.front ? '25a' : '25b',
    wheel: f => f.front ? '25a' : '25b',
    pillow: () => '26',
    kid: () => '27',
    painting: () => '28',
    // Deck 4's electrician's discharge (46): her shock.
    sparks: () => '29',
    lampsparks: () => '29',     // the Stardust balcony's lamp (row 93): her shock again (the user's BA)
    blast: () => '31',          // deck 6's guitarist's solo: blown back
    cable: () => '30',          // his cable's floor run: tripped
    // Deck 6's fill: the Library's step stool and the theatre's rolling cup, as the balls (22, 61); the cleaner's dust, her
    // coughing fit (60); the deckhand's water, a slip as on deck 5's wet floor (75).
    stool: f => f.front ? '25a' : '25b',
    cup: f => f.front ? '25a' : '25b',
    // (Deck 10's officer's cap rolling at her, 10AT: "She trips over it", the user, 2026-12-13.)
    cap: f => f.front ? '25a' : '25b',
    dust: () => '32',
    cork: () => '33',            // Magnum's champagne cork (deck 7's fill, 88)
    blender: () => '50',         // Los Lobos' blender with no lid (deck 12, the user, 2026-12-18)
    coffee: () => '34',          // the coffee station's overflow (deck 11, the user, 2026-12-06)
    cocktails: () => '35',       // Magnum's cocktail waiter (row 32)
    // The casino's poker player (row 50): his thrown card, his outburst's.
    card: f => f.front ? '36' : '37b',
    cards: f => f.front ? '37a' : '37b',
    drone: () => '38',           // Entourage's racing drone (deck 7's play-test, 3)
    can: () => '1',              // its vending machine's cans
    florist: () => '39',         // the forward lobby's florist (deck 7's play-test, 3): into her bouquet, into her back
    floristBack: () => '39b',
    bulge: () => '40',           // the atrium walk's bulge under the carpet (deck 7's play-test, 4): under her, or as she runs
    bulgeRun: () => '40b',
    vrgirl: () => '41',          // the Arcade's girl boxing (deck 7's play-test, 7): facing her, her back to her
    vrgirlBack: () => '41b',
    spider: () => '42',          // a spider on its thread in the shaft
    hose: () => '1',
    // Deck 4's housekeeper running (47), the jogger's rule without his apology: head on the spin, at her back the shove,
    // she into the housekeeper's back the bounce.
    runner: f => !f.front ? '9e' : f.faces ? '9a' : '9d',
    // Deck 9's officer's tape measure, its end reeling back (QJ, the runner's rule): at her front the spin, at her back the shove.
    tape: f => f.front ? '9a' : '9e',
    // Deck 9's waltzing couple (item 8): run or jumped into, she goes round them with their turn and sits dizzy (45; the
    // user, 2026-12-13, in place of the spin, 9a).
    waltz: () => '45',
    // Deck 11's two ladies at their towel (item 1, VS): either of them bounces her (46).
    towelwar: () => '46',
    // Deck 11's man under the hood dryer: a slice of cucumber at her face (47; from behind it bounces off her: src/world/sneezer.js).
    cucumber: () => '47',
    // Deck 11's elastic band across the aerobics studio: she is slung back (48).
    band: () => '48',
    // The gym's barbell: up with it, both hands on it (49).
    barbell: () => '49',
    // The cadets' paper plane: at her head, in her hair (44); lower, she sits down (the bounce, 10f).
    planeHead: () => '44',
    plane: () => '10f',
    // Deck 6's cafe technician rolling back first (83; the user: "As the housekeeper"), by his motion, not his facing:
    // he rolls at her, the spin; into her back, the shove; she into him rolling away, the bounce (`dir` his motion's).
    techroll: f => !f.front ? '9e' : f.faces ? '9a' : '9d',
};

export function scenario(what, f) {
    return (PICK[what] ?? (() => null))(f);
}
