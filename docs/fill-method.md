# Filling a walk: the method

How a batch of things is placed on a stretch of the ship, from the plan to the user's approval, with as few rounds
between the user and the builder as it can be done in. Written 2026-11-28 for part 11's third round
(`docs/plan-the-rest.md` §7f: twenty things on decks 5, 6, 7, 10 and 11), on the user's word: "come up with a method to
implement this proposal, step by step. By rechecking yourself and thus minimizing our cycles of back and forth".

**Where it comes from:** `docs/sequence-remake-plan.md` (the seven remakes and their twenty-six kinds of correction),
the log of part 11's first two rounds (`docs/progress-decisions.md`, 2026-11-26 to 28: twenty-two things, about two
corrections a thing), the lessons in `CLAUDE.md`, and what went wrong in writing the third round itself.

## What the last two weeks show

- **A remake went best with a record first, one preview stop, a self-check, one play stop:** near-catches 2, 4 and 6
  were approved on their first play. The ones that went round again had something built that the user had not seen
  (the horn's panel, the balconies' hop over the rail), a link never walked as given, or a thing moved unasked.
- **Part 11's things were built one at a time**, each with its own questions and its own play: quick each (25 to 50
  minutes), but about forty corrections in all, and the same kinds came back from thing to thing (a depth against a
  door, a few px, a hop that was not fair, a pace): nobody measured the next thing for what the last one had been
  corrected on.
- **About half of those corrections could have been measured before the user played** (the first eight to twelve rows
  of the table below); the other half were the user's taste (a place, a look, a pace) and cost a round each only
  because they were asked one by one or not asked at all.
- **Writing the third round, three mistakes of one kind:** a thing proposed where it cannot be (a soaking in a pool she
  swims through), the doors across the decks left out of a count, a question put to the user that the code already
  answered. Each was a claim made from the data or from memory and not looked at in the running game.

So the method has four ideas: **a walk is built as one batch; the user is asked once and shown once for each walk;
everything that can be measured is measured before they see it; a correction is mended where the user made it, and
where else it might hold is offered to them, never applied unasked.**

## Every step ends, and begins, the same way

The user, on this method: **"After each step I will still have to verify and we will still have to commit and compact
the context."** So the work is cut into **steps that each end at the user**, and nothing is carried from one to the
next but what is in the repo:

- **A step ends with:** what was made, shown in the chat with its file paths and its link; the user's check; then the
  commit (the art's sources and job ids, the code, the tests, the log), the memory note, and the line "safe to
  compact", with what the next step is.
- **A step begins with:** the log's head read again (where the round stands, the user's choices and corrections so
  far), §7f's row for each thing of the step, and this file's table. Nothing is taken from memory of an earlier
  step: the context may have been compacted since.
- **A correction stays where it was made** (the user, on this method's first draft, which made every correction a
  rule for the whole round: "I would not make that a rule, unless I say in my correction something that indicates that
  it should be a general thing. Sometimes you made such assumptions based on my corrections is a specific scenario and
  applied them were they were less relevant."). It is general only when their words say so ("everywhere", "all of
  them", "always").
- **So the log holds the state**, not the conversation: at its head, the step that is next and what it needs; every
  choice the user made, in their words, the moment it is made; every measured number a later step rests on (a thing's
  final metres, a hop's sweep, a pace); where each picture shown lies in the repo.
- **Nothing that a later step needs lives outside the repo:** the tools of step 1 are in `tools/`, the roughs, the
  tries and the chosen art in `assets/source/` with a README of their jobs, the strips shown in the log's own folder.
- **A step is small enough for one context:** one walk's preview, or one walk's build with its checks. The buffet is
  two steps of its own.

**A step ends when the user has reviewed it in the game** (the user, 2026-11-29, when the first draft of this section
called a walk's preview a step and said "safe to compact" after it: "Nothing is placed in the game yet, so why do you tell me it is safe to compact? This is not the end of this step. The end is, when, after my review of proposed ideas, pictures, and gifs, I review all of it in the game"). So **a walk is one step:** its preview
(the ideas, the pictures, the clips as GIFs: a stop for the user's choices, inside the step), its build, and the play
in the game with its link, which is the step's end. A commit at the preview keeps the work; "safe to compact" is said
only at the step's end.

**The steps of this round, each ending at the user's review in the game.** As first counted, six: the tools, deck
5's walk, deck 6's, decks 7 and 10's, the buffet, the close. **Since 2026-11-30 the fill is for the whole ship**
(`docs/plan-the-rest.md` §7f, "The fill for the whole ship"; the user: "The plan is for the whole ship"), and what is
left is nine: the tools and the mend (the layering check, the housekeeper built once, the map refusing a doubled id,
the measure made to count the outside routes, Champs and the atriums); deck 6; deck 7; deck 9's corridor and deck 8;
deck 11 (the cafe with Washie, one mock-up); the hallways; deck 12; the bow's decks; the close. **Since 2026-12-02** deck 6's step has a second part, its floor forward of the trunk (§7f, "Deck 6 forward of the trunk": two mends first), deck 7's gains its atrium, Magnum's and the Stardust balcony, and the bow's a placeholder on deck 9. Each walk is its
preview, build and play, a fix round part of the step. The numbered parts below (0 to 10) are the parts of the work,
not the steps.

## The steps

**0. Set up, once.** The latest `main` on a branch and worktree of its own, its own port and test folder. Open
`docs/part-11-round-3-log.md`: at its head **where the round stands** (the step that is next, what it needs) and a
list, **"the user's corrections"**: each in their words, the thing it was made on, whether they said it holds
elsewhere, and what was offered and answered. Under them the user's words as given, then for each walk what was decided, measured, changed and
spent.

**Anyone made or placed in her way** (a walker, a stander, an eater) **is built by `docs/people-rules.md`**: their
tangerine reaction, their eating clip, their bounce and the gag it plays, their hop's sweep.

**1. The tools, before the first thing** (half a day; they pay for themselves on the first walk):

- `tools/check_corridors.py` made the measure (§7f's test 1): each stretch in the order she walks it, the things in
  her way, the gaps, each thing's span by its kind, and every pair of spans over the same floor. Run after every
  placement; it must list no fault. (**Since 2026-11-29 a fault is only a real break,** a ride into another thing or a
  thing on a near-catch's floor: the user, shown the built spots where things are close together or by a door, found
  them "good examples for the places where the gameplay feels engaging and not empty", and loosened the rule. Overlaps
  and closeness are listed as notes, and said in the preview.)
- A strip of any stretch at the game's own pixels, from the renderer's snapshot, a deck cut open, with pictures not
  yet in the game laid in at their places (`textures.addBase64`): the preview's picture and the play stop's.
- A sweep of take-offs: her hop against a thing standing, coming and going, hands free and with each load whose way
  it is on; it gives how many take-offs of how many clear it.
- A walk played with real keys and recorded: from a start link to a place, a frame every tenth of a second, her state
  beside each; both ways, and with a load.
- The `loads` playtest (§7f's test 2), first for the lunch, the pills and the tea.

**The step's end:** the user is shown the measure's table for the ship as it is and one strip (deck 5), so that they
see what the later stops will look like; the tools committed.

**2. For each walk, look before anything is made** (deck 5, then deck 6, then decks 7 and 10, then deck 11's buffet).
For every thing of the walk, in the running game, not from the data:

- The spot shot at the game's size, and every built piece within 2 m of it listed (doors, plates, props, pickups,
  people, what E acts on), with the deck above and below at that metre.
- Its metres set against those pieces; where the plan's spot does not hold (a piece drawn there, a door under it), the
  nearest that does, and the change written down. `check_corridors.py` after each: no fault, and its notes (what the
  thing is close to) kept for the preview.
- What it is at that spot **in each state of the story** it lives through (its `until` and `after`, the regions that
  open, a load in her hands), and what she is doing there (walking, swimming, on stairs, stepping out of a door).
- **The deck from its first metre to its last, before its walk** (added 2026-12-02). A plan's list of walks is not
  the ship: deck 6's forward 105 m lay outside every round's walks and was found empty by the user's play ("Doesn't
  the plan cover it at all?"). The whole deck is shot end to end and gone through: every metre a thing, a bare floor
  with its reason written in the plan, or a gap to fill; a mover's lane is not filled floor; a free stretch is
  measured as she walks it, through the stairs' lobbies. No tool is built for this (the user: "I will be the tool
  walking and playing the decks"): it is done by eye, and the user's play is the measure.
- **Three questions asked of each thing before a pixel is made:** could such a thing stand here on a real ship; what
  holds it up and what is behind it; what will she be doing when she meets it, from each side.

**3. Rough everything at its size, on one strip.** Each new thing as a flat shape of its size at its place, beside
her, on the walk's strip. Measured there, before any generation: its height against her 59 px and against a load's hop
(a standing thing 25 px at the most with a flat top; a low one 16 by 23 px or 12 by 28), its span on the floor, the
free floor each side.

**A new person or a new gag is first shown moving, before any art** (added 2026-11-30): flat shapes at their size on
the game's own screen, a few seconds as a GIF, its tell and its hit in it. Two of deck 4's eight ideas were approved in
words and replaced by the user once seen moving, their art already made.

**4. Make the art** (PixelLab freely, as the standing rules have it). Two or three looks where the look is open, one
where the plan fixes it. Each checked before it is shown: frame by frame for a clip; a person's head against the ruler
(`check_people.py --heads`) before any clip of theirs; at the game's size in its place, not only enlarged; beside what
stands round it for its wash; every other copy of the same kind of thing in sight in the same art.

**5. One preview stop for the walk.** One message, nothing of it built yet:

- the walk's strip with every new thing in its place, at the game's pixels;
- each thing enlarged beside her, once;
- every choice that is the user's, numbered, each with its picture and with what would be taken if they say nothing:
  a look of two or three, a place where two are sensible, a pace where it is a matter of feel (as a GIF);
- **anything that goes beyond the plan, in a line of its own**, with its rough;
- what was moved from the plan's metres, and why;
- **the lamps along the walk, and where each new hit sends her** (added 2026-11-30: one checkpoint, the lamp she
  passed last; two lamps 13.6 m apart and 125 m with none were both corrected on decks 4 and 5);
- anything of a new kind of place as a mock-up beside the old kind (a lamp at a door across the deck).

Letters and numbers are never shared between two choices. **Two sessions build the fill since 2026-12-12, the decks in
turn** (the Implementation session decks 9 and 11, the Refinement session decks 10 and 12: `docs/plan-the-rest.md`
§7f, "The order"), **and their choices never share a label either:** the Implementation session's go on in two
letters (OU next), the Refinement session's are the deck's number and a letter (10A, 10B, ... then 10AA), begun again
with each deck. **Since 2026-12-13 both sessions' choices are the deck's number and a letter** (the user: "we have a new
choice naming pattern by placing deck number in front. I think we should start using it"): deck 11's from 11A. Before a
question is asked, the game is looked at for its answer.

**After the stop, not a step's end:** the user's choices written into the log in their words; the art's sources, tries
and job ids, the roughs and the strip committed (nothing placed in the game yet); then straight on to the build.
**Every clip is shown as a GIF, in its place, and approved before it is placed** (the standing rule): the clips whose
making waits for a choice are shown at a second, short stop before the build places them.

**6. Build the whole walk**: the data, the options, each thing's mishap and sounds, its answers to her cry, her dash
and a thrown tangerine, a start place for each new spot, the tests' cases.

**7. Check it twice before the user sees it.**

- **The first pass, thing by thing, against the table below:** every row a number or a picture, kept in the log. A row
  that cannot be measured (how a pace feels, a sound) is written down as the user's to judge.
- **The second pass, the walk as a player:** from her door or the walk's own start, with real keys and no teleport,
  recorded; forward and back; with each load whose way it is; once again after a hit by each new thing (where she
  comes back, and what she meets on the way back); once after a reload. Then the strips are read whole, each thing's
  row in the plan beside them: whatever differs from the plan is mended or goes into the stop's message.
- The scenarios the walk touches, `check_overlaps.py`, `check_layers.py` (the walk's decks and those above and below
  them: nothing seen through the closed side; added 2026-11-30), `check_corridors.py`, `boot`. Never the whole suite
  unasked. **What a check finds in the walk's own new things is mended as part of the walk; what it finds in anything
  already approved is shown to the user, with its picture and the fix, and mended only on their word** (the user,
  2026-11-30).
- **A pair made together is played as a pair** (added 2026-11-30): what the pairing promises is measured (the vacuum
  could not overrun her at the rack until it was sped up).
- **Every new mover is met with each of her tools in each of its states** (added 2026-11-30): her cry, her dash, a
  thrown tangerine and a load, while it walks, stops at a door, turns, eats (the housekeeper "splits in two" when hit
  by a tangerine: she had been built twice; the map's build is to refuse a doubled id: §7f's first step).
- **Every new thing is tried with her jumping on the deck below it** (added 2026-12-02): a hit test that asks only
  whether she is under a thing's top reaches her through the floor (deck 7's painting on deck 6, then deck 7's tag
  kids on deck 6 at 41 to 45 m). `docs/part-11-round-3/deck6-forward/jump_probe.py` jumps along a floor and lists
  whatever hit her.
- **A load walked past a mover in a test waits for the mover to come at her** (added 2026-12-02): `loads.pills`
  hopped the rolling cup whichever way it rolled and failed one run in four, though the delivery never fails when
  she waits (`docs/part-11-round-3/deck6-forward/pills_cup.py`: the mover set at twelve places of its round).

**8. One play stop for the walk.** One message:

- the link, walked exactly as given, from the walk's start and from the game's start;
- the recorded strip of her walk and a GIF of each new gag from each side;
- what was measured, in a few lines, and what could not be (motion, pace, sound: theirs);
- every decision taken without them, each in its own line.

**9. The fix round.** Each correction is mended **on the thing it was made on**, with a check in a test, and written
into the log in the user's words. It is not turned into a rule for other things. **In the same reply, in one line, the
other things of the round where the same might hold are named and offered** ("the same on 27 and 30?"); they are
changed only on the user's yes, or where the correction's own words made it general. Where a fix could be two different
things, the question is put before it is made. A new picture where a patch would show.

**10. Close the walk** on the user's word: the documents §7f names, the log's head and its table of generations, the
memory note, a commit, "safe to compact"; then the next walk's preview. After the last: `main` fetched and taken in,
the merge and the push on the user's word.

## The table: what the user has corrected on a placed thing, and the check that finds it first

| # | The kind | In the user's words | The check before they see it |
|---|---|---|---|
| 1 | It is not where such a thing would be | "a suitcase belongs in a cabin corridor or the atrium" | Step 2's three questions; two places shown at the preview where two are sensible |
| 2 | Its look | "generate different forts. They also have to be higher"; "all of the balloons should match" | Two or three looks at the preview; every copy of its kind in sight in one art |
| 3 | It stands out of its place, or is lost in it | "make the background props less washed out"; the stage "pops out too much" | Beside its neighbours at the game's size; its place's wash (`tools/wash_levels.py`) |
| 4 | Its depth against a door, a person, a cart, a rail | "obscured by the door"; "This guy should obscure" | A shot with someone walking past it and with her in front of it and beyond it, at every depth it meets |
| 5 | Seen from somewhere else | "dimming, when on decks above or below, the hull, outside" | Her on the deck above and below at that metre, in the rooms beside it, the outside view (O) |
| 6 | A few px off | "shifted down by two"; "shift her 2 pixels up" | Its lowest row against the floor's strip and against what it stands on; her picture's 1 px sink for anything drawn in front of her |
| 7 | Its size next to her; a head | "The kids look enormous"; the big heads "again" | The rough at step 3; the head ruler for every figure |
| 8 | It never meets her at a run; its tell is not seen | "can run past them without even realizing they would move" | Recorded at a run from both sides: the tell on the screen before she is in reach, the thing at its worst as she gets there |
| 9 | Its pace | "Reduce the delay between the steam cycles" | A GIF at the preview with the number named; said to be theirs |
| 10 | A hop that is not fair | "like I'm hitting some wall above them"; "caught in mid air" | The sweep of take-offs; its touch by what is drawn, not by its box |
| 11 | The hit does not fit its side | "If she is hit from the back ..." | The hit made from each side, standing and running, each recorded |
| 12 | People who vanish, or move in step | "They just disappear, that doesn't make any sense ... Also, not in sync" | A minute of them recorded: nobody gone without a place to go, no two in step, nobody through anybody |
| 13 | A motion that is not the thing's | "The balls have lines, so they should turn. The light has to stay still" | Ask of each moving thing what moves on the real one, and what does not |
| 14 | Something added that they had not seen | "No gusts there"; "I don't like the panels" | Step 5's line of its own; nothing beyond the plan is built first |
| 15 | A thing moved or mended unasked | "Wait, why Bumbot doesn't run by the pool?" | Findings are offered with a picture; what was moved is said in its own line |
| 16 | A sign's words | "the player is the crew" | A sign that stops her gives a reason; every new sign shown beside the old ones |
| 17 | A gag that reads as mischief | "This is not the spirit of the game" | Her built falls first; a gag of its own only where the user asks |
| 18 | A slip in the art | the apron on his back; "a double dish"; "not the door handle mount" | Step 4, frame by frame, and what the thing shares with the world's own picture of it |
| 19 | A load meets it | "she cannot jump high when loaded" | The sweep with each load; the `loads` playtest; a wait never taken inside another thing's span |
| 20 | It breaks another's sequence | "the obstacles not breaking each other's sequence" | `check_corridors.py` lists no fault (a ride into another thing, a thing on a scene's floor); step 7's walk as a player, every gag watched to its end for what it runs through |
| 21 | A link that does not put the thing in front of her | the ladder "10 m from" its link | The link walked as given: the thing on the screen, her not in its lane |
| 22 | A claim not looked at | a soaking where she swims; a question the code answered | Nothing is written into a plan, a message or a question from the data or from memory alone: the running game first |

| 23 | A thing that moves faces the wrong way | "The toy car moves backwards" | Every new mover shot moving each way, its picture's front named from the picture itself |
| 24 | No telling who is in her way | "No distinction between the NPC's that are passable and the NPC's that are not" | Until the user has chosen a way (part 11's round 3, step 2b): each preview says of every person shown whether she can walk through them |
| 25 | A walk plays faster or slower than the figure moves | "The walk animation of the people you added looks faster than their actual movement" | The planted foot's slide a frame, measured in the clip; frames a second times that is the speed it moves at |
| 26 | Behind something on the wall in one of its states | "the sign on the wall started to show through his head" | Row 4's shot in every state the thing has (aside, startled, eating), by each door plate and sign on its round |
| 27 | A preview that makes no sense | "Inspect each one of the gifs that you gave me, carefully. And tell me if they make sense to you" | Every GIF made on the game's own screens and read whole, frame by frame, before it is shown |
| 28 | A stop with no reason | "when they stop and face the door, the door has to slightly open and close, for it to make sense" | Every stop of a walker has its reason in the picture: a door that opens a little, a poster, a shelf, a table, a rail |
| 29 | A picture of the ship that is made up | "just verify that the central section of the map is approximately accurate" | Whatever a picture shows of the ship is drawn from `tools/ship_layout.py`, not from memory |
| 30 | A gag's seat off the floor | "all the sit-down gags should end at the same ground level"; "her bottom should touch the floor, not her bent feet" | Every new sit placed by her bottom: its lowest row on the row her standing feet stand on (`sits`), in the preview too |
| 31 | A pair that does not meet | "the vacuum still cannot overrun her" | Step 7: a pair made together is played as a pair, its catch measured |
| 32 | Seen through the hull from another deck | "The pillow is visible through the hull" | `tools/check_layers.py` (built 2026-11-30; its line is in part 7's checks): the walk's decks and those above and below them |
| 33 | Lamps too close, or too far apart | "remove one of those two lamps from deck 4 and place it on deck 5" | Step 5: the lamps along the walk at the preview, and where each new hit sends her |
| 34 | People who do not answer a tangerine | "If almost nobody reacts, why would we need them at all" | The people's basic rule (§7f): each new person's answer to a tangerine shown at the preview |
| 35 | A new one built on another logic than the approved ones | "Check carefully, how the currently approved eaters look, frame by frame. Find the logical differences" | The approved instances laid out frame by frame first, their rules written, the new one made by them |
| 36 | A mover that breaks when her tool meets it | "she splits in two" | Step 7: every new mover met with each of her tools in each of its states; no id twice in the map |
| 37 | A sudden change of tone | "the sudden change in tone looks weird" | A wash that comes and goes is looked at in motion, and what the figure holds takes the same wash |
| 38 | An idea replaced once seen moving | "let's drop this idea. Instead, ..." | Step 3: a rough moving on the game's own screen before any art for a new person or gag |
| 39 | Empty floor left to the user | "This is the point of the plan: for you to design the right fill ... Not for you to leave empty spaces to me." | Every stretch is filled to the measure, or its bare floor has a hard reason written in the plan |
| 40 | An end with nothing in it | "every end of the corridor has to hold something of interest" | Every end a walk reaches is listed with what it holds |
| 41 | A way of hers given as a reason without being tried | "isn't the climb only at the aft part?" | A way she takes that the plan leans on (a climb, a door, a ladder) is tried with real keys, with and without what unlocks it, before it is written |
| 42 | A person named in a row from the data, not from the picture | (found by looking: the plan's fan with the foam finger was the man on the stool beside him) | A row that makes someone an obstacle names them from a picture of the place, their id read off the map after |
| 43 | A measure's number repeated without looking at the place | (found by looking: 93 m was two gaps added across decks; half the boat walkway is behind its boats; the jogger's lap hid the promenade's gaps) | Each new walk of the measure is shot end to end and its gaps read against the picture before its numbers are used |
| 44 | Layering that breaks the hull or a dim | "always check that the hull is not breached by anything, and that when we're on surrounding decks/areas, nothing breaches the dim" | After every change of layering: `tools/check_layers.py` on the decks round it; for pictures not built yet, each surrounding view shot without and with them and compared where they are (`docs/part-11-round-3/deck6_breach.py`): the deck as the control, the decks under and over, the outside route beside it, the outside view |
| 45 | Floor that no walk covered | "Starting with the DJ's machine, and to the left/forward until the very end, the deck is completely empty! Doesn't the plan cover it at all?" | Part 2: the deck from its first metre to its last before its walk; a plan says a deck is covered only once every metre of it is a thing, a bare floor with its reason, or a gap to fill |
| 46 | A mover's lane taken for filled floor | (found by looking: the robot waited at the bow end of its 35 m; the user met nothing in it) | A mover is counted where she meets it, not along its lane; a gentle ride is no obstacle |
| 47 | A hit through the floor | (found by a sweep: deck 7's tag kids caught her on deck 6 as she jumped under them; the painting had done the same) | Part 7: every new thing tried with her jumping on the deck below it |
| 48 | A test that passes by a mover's place in its round | (found by the routes' check: the pills' test hopped the cup whichever way it rolled) | Part 7: a load's test waits for the mover to come at her, and is run with the mover at every place of its round before it is trusted |

**The table says what to look at, not what to change.** Where a thing plainly fails a row (feet off the floor, a head
through a sign, a hop no take-off clears, a link that misses), it is mended before the user sees it. Where the row
came of the user's taste on another thing (a wash, a pace, a size, a place, a look), the thing is shown as the plan
has it, with the doubt named beside it: what they said of one thing is not assumed of the next.

A new kind of correction is added here, with its check, when the user makes it.

## What it should cost

Two checks from the user for a walk when it goes well (the preview's choices, the play's word), a third where the play
finds something: six steps, each ending at the user's review in the game with its commit and its place to compact, for
the twenty things, against about two rounds a thing in the first two rounds. The time is §7f's guess, with half a day more for step 1.

**Outside, the measure is its own (2026-11-30, plan-the-rest §7f, "The measure's new walks, looked at"):** on the
promenade nothing free for more than 13 m between its doors, its ladder and its things, the jogger counted apart; on
the balcony rows a thing or a place at most every ten balconies (26 m, 13 seconds: with real keys she covers 1.95 m a
second there, a press of Space every 2.6 m); floor behind a boat on the walkway holds nothing, since she is not seen
there. `tools/walk.py strip` shoots only inside: an outside stretch is shot with her standing on it, hidden and
untouchable, screen by screen.

**What decks 4 and 5 cost (2026-11-30):** three or four looks a walk; 44 corrections and 9 findings over about 35 new
things, about a third of them measurable beforehand (what shows from another deck, a walk's pace, whether a pair meets,
a seat's level). The two largest costs were not corrections of things: the measure, set at half the density the user
approves, and the people left for a later review. The analysis: `docs/part-11-round-3-log.md`, "The analysis of decks 4
and 5, and the fill for the whole ship".
