# Memories Ringing On: progress (23 Dec 2026)
Work from `Work/`. Newest build: `MRO test14` (whole script, menus, name entry, pictures). Never overwrite a build; next is `MRO v0.5.0`.

**Versions:** Craig asked for semantic versioning (24 Dec 2026). Builds and patches share one number, vX.Y.Z, as in Dancing Summer Vacation: rules in `CHANGELOG.md`. The number is in `VERSION`, changes in `CHANGELOG.md`. test1 to test14 keep their names.

- **Script:** 37,050 of 37,051 lines written (STEST is a test scene). Drafts in `Work/draft`, results in `translations/`. Loop: `tools/show.sh NAME`, write `draft/NAME`, `tools/dr.py -w NAME`, `tools/fix.py`, then `tools/checktr.py` (2 known "bare %" notes, %x is the film hero's name, same as the Japanese).
- **Menus:** `tools/menutext.py` (called by build.py) redirects 80042700 (draw string) and 80052a34 (string width) to narrow versions at 80081fb4. Text in `Work/menus/exe_en.tsv`, `credits_en.tsv`, `titles_en.tsv`. Choice boxes are 8 px a letter wide, so wide choices are padded with spaces automatically. gp+104 (dialogue line width) is changed by the load screen, so menu text uses its own limit of 28 cells (byte 253 of the frame).
- **Name entry:** `tools/nameentry.py` replaces 8004d3b8-8004eca4. 6 ASCII letters each; surname save+4220, given save+4212, copies at +4254 and +4228. The two reading screens are skipped.
- **Pictures:** `tools/pictures.py`, preview `pics/en.png`. The game logo and signs are Japanese in v0.5.0 (build with `NOSIGNS=1 ./newbuild.sh "MRO v0.5.0"`) and English from v0.6.0.
- **Seen in the emulator (test10-test12):** name entry, title menu, options, save, overwrite, load from boot, disc change, monologue, credits, autosave, extras, album (empty), bowling and billiards. Not seen: unformatted, full or missing card messages, EVS loading, album titles.
- **Emulator:** `emu/cov.sh "BUILD" OUTDIR FRAMES SCENE...` then `emu/seen.py OUTDIR SCENE...`. It skips finished scenes, so the same command resumes a run. Driver `emu/psx_mro3` (default) skips bowling and billiards with a random result and sets story flags from `emu/coverage/flags/` (made by `flags2.py`). `emu/newgame.txt` is for test9 on; `newgame_to_test8.txt` for older builds.
- **Runs so far:** `emu/cov12` (test12, all 79 scenes, 16,000 frames x 2): 24,628 of 35,571 lines seen, 69%, nothing garbled; the "stops" were credits and movies. Now running: `SEEDS="3 4" emu/cov.sh "MRO test13" cov13 45000 $(cat emu/low1.txt)` (repeat the same command to carry on) and two play-throughs in `emu/route/r1.txt`, `r2.txt` (`route=` command, `PSX=psx_mro5`).
- **Reports:** `emu/coverage/un.py cov12,cov13 [SCENE]` (put `v` first to list unseen lines), `emu/coverage/reach.py cov12,cov13 [-g SCENE]` (which unseen lines can be reached; only 12 cannot), `tools/leftover.py BUILD/MRO1-T1.bin` (Japanese text left in the program; the rest are developer messages).

- **Play-throughs (test13):** r1 to r6 (random choices) all ran New Game, sStart, disc prompt, disc 2, ending, credits and back to New Game without a fault. `emu/coverage/odd.py DIR...` lists on-screen text that is not in the script (only one, a line caught half written by the logger).
- **Also seen on test12/13:** unformatted card message and format, full card, Vol. 1 and Vol. 2 import screens (`emu/supi`; only clear records come over, the name is still asked for), filled album (pictures only, bytes from 80010877; the scene titles belong to the save files).

- **cov13 (test13, 44 scenes, seeds 3 and 4, 45,000 frames):** with cov12 and the play-throughs 32,163 of 35,571 lines seen (90.4%); by different text 93.5%; 12 lines can never be shown. No garbled text.
- **Stops explained:** after an ending the game saves the clear data and waits at "Please insert DISC 1."; sHk0226 and sSr0228 wait at the DISC 2 prompt (the explorer does not answer prompts outside the text buffer); black stops in sKs0217, sSr0217, sKo02172 are long films (checked with IDLE=50000, `emu/stopchk`). None are game faults.
- **Third run:** `PSX=psx_mro5 SEEDS="5 6 7 8" emu/cov.sh "MRO test13" cov14 45000 $(cat emu/low2.txt)`; the same command resumes it.

- **cov14 (test13, seeds 5 to 8, 21 scenes):** total 33,187 of 35,571 lines (93.3%), 95.3% of different lines.
- **Spoken nickname (%e) lines:** 112 rows, shown only when byte 80013000 holds the number of the right character (1 Kasumi, 2 Hikari, 3 Kotoko, 4 Miyuki, 5 Akane, 7 Homura, 8 Kaori, 10 Mei, 14 Shiori ...; per scene in `emu/coverage/evs.txt`); the nickname is at 80013001. `EVSALL=1` with `PSX=psx_mro6` in cov.sh switches them on. Found and fixed in **test14**: our line routine called the voice (80048680, which waits up to 1,000 frames) before sending the line to the screen, so the name showed late. Now it calls it after the line. Seen working in sSmEnd, sFjEnd, sHk0218. The voice itself was not tested (no real voice data). LSF's routine makes the call in the same place, so it probably has the same delay; DSV's makes no voice call at that point (not checked against its original).
- **Fourth run:** `EVSALL=1 PSX=psx_mro6 SEEDS="11 12 13" emu/cov.sh "MRO test14" cov15 45000 $(cat emu/low3.txt)`; finished: 33,733 of 35,571 lines (94.8%), 96.3% of different lines, nothing garbled. "I was hoping iw what to say" in its log is only the logger reading a line while the game copies it (checked with `WAITON=text`, `PSX=psx_mro8`, which holds a page and takes a picture).
- **Finished builds:** `emu/finalroutes.sh` plays v0.6.0 (seeds 7, 8) and v0.5.0 (seed 9) from New Game; results in `emu/route6`. Credits seen on v0.6.0 with the three corrected names.

## Left
1. Release: `MRO v0.5.0` (NOSIGNS=1) and `MRO v0.6.0` are built, patches in `Patches/`, checksums in README.md. Craig publishes the release pages.
2. "No memory card is inserted." has not been seen in the game (the emulator always has a card in).
3. Second source for Kureha Sakura (searched 23 Dec, nothing usable). Staff name readings are the usual ones, not confirmed. 新里英之 is Hideyuki Niisato, to match Dancing Summer Vacation (changed 24 Dec after test14; Anime News Network), but still unsettled: MobyGames has Shinzato. スタジオフォーマ is Studio Foma (MobyGames list, VGMdb, Nexarda) and 酒見義敬 is Yoshitaka Sakemi (MobyGames list; the dictionary allows Sakami too), also to match. Sources for shared staff: Dancing Summer Vacation/Work/menus/STAFF.md.
4. `tools/make_patches.sh "Work/BUILD" VERSION` makes and proves the patches (1.6 to 2 MB each).

## English signs and logo for v0.6.0 (24 Dec 2026)
- `tools/signs.py` (jobs in `signjobs.py`), `logo.py`, `thumbs.py` write to `pics/out`; `pictures.py` puts everything there into DATA.ARC. `newbuild.sh` runs them unless NOSIGNS=1. Wording: `Work/menus/SIGNS.md`. Look closely with `tools/zoom.py` (`+NAME` = redrawn).
- Emulator-only disc with them: `Work/emu/signtest` (link `Work/signtest`). Scenes: `P=4 EVERY=5 PSX=psx_mro7 SEEDS=1 emu/cov.sh signtest signrun 30000 $(cat emu/signscenes.txt)`; the same command resumes it.
- Seen in the game so far: title, graduation banners, Mei's school sign, bowling sign, sushi stall, ENTRY, PARK MAP, TODAY, NORTH EXIT.
- All 19 scenes played: also seen Hibikino Cinema, Riverside Park, tea house banners, IDIOT graffiti, HINOMOTO plate, COUNCIL armband. All 53 album pages opened with the new thumbnails. Not seen in the game: a few home and shop backgrounds (checked as pictures only).
- sHk0216: Kotoko's nickname line shares its box with the next speaker. The original code has no button wait there, so it is not our bug.
- To open the full album: copy a cleared card (emu/sup12) to the build's card name, pick Extras, set flags with hex=80010800:01x768 before opening.
- Release screenshots for Craig: `Release screenshots/` (not in the repo); 01, 08 and 09 are v0.6.0 only.
