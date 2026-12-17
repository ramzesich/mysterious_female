# The people in her way: tangerines and bounces

The rules for every person who walks or stands where she goes: what they do with a tangerine, how an eating clip is
made, when and how they bounce her, and how a hop clears them. Drawn on 2026-11-30 from every round so far (the porter
and the paper rounds 2026-11-16, the kid's cone, the officer's lunch F9, the porter's hop, deck 5's and deck 4's fills,
the user's corrections 4 to 6, 34, 37 to 43, F6, F8b in `docs/part-11-round-3-log.md`) and the code as it is; the four
open points answered by the user the same day. **Read it before making or placing anyone in her way, or an eating
clip.** A rule changes only on the user's word; a correction made on one person stays on that person
(`docs/fill-method.md`).

## A. Who does what with a tangerine

1. **Everyone placed in a walk reacts** (the user: "If almost nobody reacts, why would we need them at all"), one of:
   - **eats it**: anyone with a `bite` clip (`People.canEat`);
   - **turns their back**: hands full (`fed: 'turn'` on a `QUEUES` line: the minibar stewardess, the towel steward;
     the barmaid with her tray is planned so): as long as their stop at a door (`look`), the tangerine fades, out of
     her way meanwhile;
   - **pockets it**: the waiter (a `PEOPLE` walker), 2 s and on;
   - **hops it**: the jogger, it rolls on;
   - **looks at it**: anyone standing about who is not in her way (`PEOPLE` idlers) turns to it for 1.8 s. **The look
     is enough for them** (the user, 2026-11-30);
   - **nothing**: only on the user's word (the housekeeper: "Let the tangerine just roll by"; Bliss's twisting couple, "They don't
     want it", 2026-12-15: it bounces off them and lies where it lands).
2. **What reaches them:** thrown into their hand's reach or lying at their feet, a box round their middle 11 px either
   way and 31 up and down (`Queue.offered`).
3. **Where they eat:** a `QUEUES` person where they stand (`People.eatFromFloor`); **the porter by the wall for 10 s**
   (kept, the user, 2026-11-30). While eating they are out of her way, never a bump.
4. **After eating:** back to what they were doing. The tourist alone holds his map out after it, if she is still within
   3 m (`showsNear`), with no trip to her checkpoint.

## B. An eating clip (after "No, it doesn't work. Check carefully, how the currently approved eaters look")

5. **A holding pose first:** their standing picture edited (`edit_image_pro_flash`, 5 generations) into one hand held
   out at waist height, palm up, empty; what the other hand holds is kept (the phone, the mop, the map, the napkin).
   Never a clip from the standing picture with a reach each round.
6. **The clip pinned from the pose back to it:** `animate_image_pixminimax`, 8 frames, 1 generation: 0 the pose, 1 and 2
   the hand rising, 3 and 4 at the mouth (the bite at 3), 5 coming down (the bitten picture), 6 and 7 the pose. The hand
   goes back down to the waist; never held at the chin ("eating their hands"). `BITE_AT` [3, 5].
7. **The figure is the same in every frame:** their sheet's face, size, tone, two arms; the mouth moves (the officer's
   lunch: "three arms", "his face changes", "slightly bigger dimensions and other color tone").
8. **Laid beside an approved eater frame by frame before it is shown**, then shown as a GIF on their own spot from the
   renderer's snapshot (`assets/source/people/tries-eat/preview.py`). The whole way and its tools:
   `assets/source/people/tries-eat/README.md`.

## C. The tangerine in the hand

9. **Glued to the traced hand in every frame** (`FISTS` in `src/world/people.js`): the skin or the glove traced
   (`trace2.py`), checked on a grid (`overlay2.py`), frames where the trace falls on a face or hat set by hand. Never
   placed by eye or nudged a px at a time.
10. **Over the hand** (`FRUIT_OVER`: "make it obscure his hand"). **The porter keeps his approved way**, the fruit behind
    his palm and his fingers over it (the user, 2026-11-30: "he is approved, leave him"). Over anything of theirs drawn
    over them (his trolley while he stands aside).
11. **Three bites:** a bite each round of the clip at its bite frame (a munch), the bitten picture as the hand comes
    down (`tangerine-bit1`, `-bit2`), gone after the third. Never squashed or shrunk (it "melted"). The bitten picture
    moved where it sits off the fingers (`BITE_OFF`, per eater and bite: "Move the not whole tangerine 1 px out and 1 px
    up").
12. **Its own pace:** `anims.timeScale` 1 (a walk's leftover pace slows the bites).
13. **Washed together:** while eating, the eater and the tangerine at 0.6 of the place's wash (`EATING_WASH` in
    `src/highlight.js`: "every NPC who eats a tangerine should get the same wash, together with the tangerine").
14. **Where no hand is free or no clip can hold it:** the back turned (A.1), or eaten out of sight with the back turned
    (the kid: his pistol is in every pose).

## D. Who bounces her

15. **Every passenger bounces her, and crew walking a round** (`QUEUES` with `bounce`; the user, 2026-11-28: "all of the
    passengers bounce her, except for the queue on deck 11").
16. **Not:** deck 11's queue (holds her back); a kid who is not running (holds her: "If not running, then only hold
    her"); the electrician (his discharge is his hazard); La Cucina's waiter (his pan beside him).
17. **A new walker is built as the stewards are** (`QUEUES`, `browse`, `bounce`), so a load gets past; never as the
    porter, the waiter or the jogger (`PEOPLE` with a `touch`), who spill a load.

## E. When

18. **Only when she comes at them** (her speed toward them over 20 px/s). Pressed against them standing, she is held at
    their side (`hold`, a grumble every 1.5 s).
19. **A walker never walks into her standing:** 40 px short they stop and turn back after 0.7 to 1.3 s (an E inside
    their round is no trap).
20. **No bump for 1 s** after she steps out of a door or a trunk, a checkpoint or a close-up (`graceUntil`); none for
    1.5 s after a bump (`bouncedAt`).
21. **Out of her way, no bump:** at a stop with their back to us (a door opening a little, "has to slightly open and
    close"; a poster; a photo), eating, turned from a load within 62 px, turned at her cry (`CRY.startleMs`) (the steward on his rounds too, his cart with him, and at
    her "Excuse me!" only: 2026-12-11). **In her
    way they are in full colour, out of it washed like the place's props** (step 2b): that is how she tells who is
    passable (correction 4, closed by the user, 2026-11-30).

## F. Which gag

22. **A passenger or a worker run into is the bounce, 10f** (`MISHAPS`' `passenger`, `carrier`, `waiter`,
    `stewardess`): she bounces off and sits, front or back, walking or standing.
23. **The spin (9a) only** for someone who runs or twirls at her, something her size or bigger moving fast at her, and
    the Stardust's lamp (F6: "the spin will be played when only someone runs into her ..."). The running housekeeper:
    head-on 9a, at her back 9e, she into the housekeeper's back 9d. The jogger's 9a only while he runs at her.
24. **Then her checkpoint** (the lamp passed last) with the 2 s blink; the person stands until she is gone (walking on,
    the tourist went through her as she sat). **Never frozen in the middle of something:** he finishes it, then stands, on
    both feet (the user, 2026-12-15, of deck 10's officer with his cap in the air). The tourist's map at every bump (`showsMap`, held by `afterGag`).
25. **Her bottom touches the floor, not her bent feet**, in every gag that ends sitting (`sits`; the user, 2026-12-02:
    "This is how I was always correcting the sits"): her bottom's lowest row on the row her standing feet stand on.
    **Measured by `python tools/check_sits.py`, not by eye** (the user, 2026-12-17: "We're returning to the same mistake here, over and over again"): run it for every gag that ends sat, before it is shown; a
    gag whose mover draws her itself goes into its `OWN`.

## G. A hop over them, fair by what is drawn

26. **Clear when her feet are over their height** (`over`, 42 px by default): swept before placing (one standing
    person: take-offs 40 to 76 px short clear); two 24 px apart are one hop (`reach`); one with a pile to the eyebrows
    is not hopped.
27. **In the air only her middle counts, against what is drawn** (`touch_parts`: the porter to his shoulders, his heap
    to 36 px of 54). A hop that meets them knocks her back (`knock`, 70 px/s, no higher than she was), the gag where she
    lands; nothing slides to her. **Anyone who gives her the common bounce (10f) throws her back at the hit itself** (the
    user, 2026-12-15: "I jump onto an NPC, bump into them in mid air, slide down, and then the bounce gag plays"): 120 px/s
    away from them, the clip's frames in the air as she falls, its sitting ones where she lands; a wall behind her stops it.
28. **Before anyone is made an obstacle:** the hop swept (the third guard); whoever already stands in her lane through
    the six checks of `docs/plan-the-rest.md` §7f ("Those who stand in her way"); walkers 1 px lower than their sheet;
    the walk paced by its planted foot (`slide`); every stop with its reason in the picture.

## H. Her dash

29. **Everyone in her way is passable in her dash** (the user, 2026-12-09: "the NPC's should be passable on dash"):
    while she dashes and for its 0.3 s after, no one holds her at their side and no one bounces her, whether her cry
    reached them or not. (Built for every person of a line, `Queue.dashed` and its own ways, the paper rounds' stewards,
    the sleepwalker, the steward on his rounds, the porter, the waiter, the jogger.)
30. **How each one reacts to the dash is asked of the user, for every person we work on** (the user, 2026-12-09: "It's
    ok that some of them look back or have small reactions on a dash, and some don't. Let's just write a rule that I
    will be asked on every NPC we're working on, whether they should react to the dash and how"): whether they react,
    and how (a look back, a start, nothing), before it is built.
