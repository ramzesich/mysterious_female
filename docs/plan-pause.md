# The pause screen (built 2026-12-10, `src/pause.js`; approved in the game: "Yes")

The user's design, settled over five rounds of mock-ups on 2026-12-10 and approved ("I approve. Don't build it yet";
the language option added after it, "Yes"). Profiles are not added for now (the user: "We will not add profiles
meanwhile"). The mock-ups were drawn in the running game with its own pieces (the Refinement session's
`%LOCALAPPDATA%/Temp/bumbusik-npc/pause/mock_j.js`, the last round; not kept in the repo).

## What it shows, from the top (VIEW 960 x 540, the UI's px)

1. **The dim:** the finish screen's own (`WIN.dim`, 0x0d0b14 at 0.86) over the frozen game.
2. **The title:** "PAUSE" / "ПАУЗА" in the BUMBUSIK lettering (`pixelText` font `T`, `TITLE_BANDS`, thick 2, at 2x), its
   middle at y 62.
3. **A separator:** a line 2 px tall, the table's width, in 0x7f708a, at y 100.
4. **Three options**, one under the other, in the finish screen's rows' lettering (`winWords`: Galmuri9, navy outline,
   at 2x), **left-aligned with the table**, their middles at y 132, 164, 196:
   - "Load from last checkpoint" / "Завантажити з останнього чекпойнта"
   - "Restart the game" / "Почати гру заново"
   - "Language: English" / "Мова: українська" (the language now in use)

   **Nothing is chosen when it opens.** An arrow key, the D-pad or the left stick (↑ ↓) starts the choice. Unchosen:
   the rows' name colour (#fdcbb0); chosen: gold (#f9c22b), the tangerine (at 3x) beside it, outside the table, left
   of its edge, so the words do not move.
5. **A second separator** at y 226, **only when the table below has at least one row, so never before the ending** (2026-12-13; and kept while a confirmation
   shows in the table's place, the user: "Ok").
6. **The found items table:** the finish screen's rows in the finish screen's order (tangerines, Bumbot's, Bumbusik's,
   husband's, pictures, books returned, secrets), from y 244, 34 px apart. **Only the rows with more than zero are
   shown**, one after the other. **Before the ending there is no table at all** (the user, 2026-12-13: "Remove the counts from the
   pause menu. Show them only after the ending. Until then, there are only actionable menu items, and no second horizontal
   separator"; it was a count alone until then); **after it "n of N" ("4 of 8", "4 з 8"; the tangerines a count alone since 2026-12-13)**
   as the finish screen says it. **The table is 400 px wide** (half 200; the finish screen's stays 190): as wide as the
   widest option of both languages (the Ukrainian first, 398 px), the user's choice B over a shorter wording.
7. **The bottom line**, as the finish screen's "...the ship is yours to explore" (Verdana 15 px, white on navy, at
   y 506): "Press Esc to resume" / "Натисни Esc, щоб продовжити"; with the controller "Press B to resume" /
   "Натисни B, щоб продовжити".

## The confirmations

**Both** "Load from last checkpoint" and "Restart the game" ask first; the language does not. The question takes the
table's place (two lines, centred, the first white, the second #fdcbb0, from y 254, 38 px apart; they may be wider
than the table); the options and both separators stay, the chosen option lit. **No answer plates:** Enter (A) confirms,
Esc (B) cancels back to the pause screen.

| | English | Ukrainian |
|---|---|---|
| Load's question | Are you sure you want to reload from the last checkpoint? | Точно завантажити гру з останнього чекпойнта? |
| its second line | You will keep everything you found until now | Усе знайдене досі залишиться |
| Restart's question | Are you sure you want to restart the game? | Точно почати гру заново? |
| its second line | This will delete your progress! | Увесь прогрес буде видалено! |
| Bottom line, keyboard | Press Enter to confirm, Esc to cancel | Enter — так, Esc — скасувати |
| Bottom line, controller | Press A to confirm, B to cancel | A — так, B — скасувати |

Every text goes into `src/lang.js` in both languages (the user: "Everything will have a proper UA translation").

## What each does

- **Load from last checkpoint:** as a fright brings her back: at the lamp she lit last, keeping everything she found
  (the user: "You will keep everything you found until now"); what is in her hands goes back where it came from.
- **Restart the game:** to the welcome screen as a new game. **The save is not deleted:** it is kept as a backup under a
  key of its own (with the date), and a new save is used (the user: "It is still stored (for backup), and a new save
  file is used").
- **Language:** switches at once to the other language (the welcome screen's LANGUAGE switch); the pause screen is
  drawn again in it, and everything the game says after.

## Keys

- **Opens:** Esc; on the controller the Menu button (B is the dash in play). Where Esc already closes something (a hint
  plate, a close-up, the reading row, the binoculars, the claw machine, the outside view), it closes that first. Not
  during the intro (Esc skips it) nor on the finish screen.
- **Resumes:** Esc, B or Menu.
- **Chooses:** ↑ ↓ (arrows, D-pad, left stick); Enter or A acts on the chosen option.
- **The whole game freezes**, its sound too: the scenes run on clocks of their own from the game's time, so the game's
  loop is held and given back with no gap in its time (a plain pause would make them jump on resume); this is
  prototyped first, before the screen's look.

## Built so (choices made in the build, shown to the user with the build and approved with it)

1. "Load from last checkpoint" chosen while a scene holds her waits until the scene is over (`pendingLoad` in the ship
   scene): moved out of a scene's middle, the scene could break.
2. The line at the foot pulses as the finish screen's does.
3. The pause screen makes no sound (the sound is held, `sfx.freeze`; a key pressed in it does not wake it).
4. While nothing is kept between loads (`DEV_FRESH`) there is no save to back up: the restart goes to the welcome
   screen; the backup (`bumbusik-save-v3-backup-<date>`) is made whenever a save is there.
5. The restart keeps the address's flags but those that start the game somewhere or skip the welcome screen (`play`,
   `at`, `intro`, `did`, `reset`, `keeps`, `books`, `stay`).

How: the ship scene is paused (`scene.pause()`, the pause scene launched over it) and **the game's time held**:
`installClock` wraps the game's `step` and `headlessStep` (and the loop's callback, bound before) so every step is given
the loop's time less all the time spent paused (`holdClock`), and every clock read from it (`time.now` in some 250
places, the timers, the scenes' clocks) goes on after the pause with no jump; the tweens' own clock (`Date.now`) skips a
long gap by itself. The keys let go while paused are reset (`resetKeys`). `canPause` in the ship scene: not while
`viewing`, the outside view, a fright's way back, the books' row, a panel (`library.panels`) or the win screen.
The rows are the win screen's (`foundRows` in `src/world/finale.js`). The `pause` playtest.

## Still to record


`GAME_DESIGN.md` says "No pause and no map, at least for now" (§3, its line 139): the pause is the user's decision of
2026-12-10; the line is changed with the user's word, as every shared document is.
