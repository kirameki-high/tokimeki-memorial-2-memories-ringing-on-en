# Windowless test emulator (23 Dec 2026)

**Copied from Dancing Summer Vacation.** Addresses and results below are from that game. What is different for Memories Ringing On is in `../../handoff/01-progress.md`; use `cov.sh`, `newgame.txt` and `coverage/` here.
Compile: `clang -arch x86_64 -O2 -fobjc-arc -framework Cocoa -o psx_mro8 psx.m`, then `PSX=psx_mro8 ./run.sh ...`.

`Work/emu/run.sh "GAME.m3u" command command ...` loads OpenEmu's Mednafen core (x86_64, 1.26.1) without a window and runs about 300 frames a second. OpenEmu stays closed and its saves are not touched (memory cards start blank; set SUP=folder to keep them). The emulator core and BIOS are the ones OpenEmu uses. Not covered: OpenEmu's own window scaling, shaders and key setup.

Commands (one argument each, run in order; use absolute paths for files):
- A disc swap is `disc=2`; `auto` does it by itself when the game asks.
- `run=N` run N frames (60 = 1 second)
- `tap=BUTTON:hold:after` e.g. `tap=circle:6:300`; `mash=BUTTON:count:hold:after`. Buttons: up down left right triangle circle cross square l1 l2 r1 r2 start select
- `shot=FILE.png`; `save=FILE`, `load=FILE` (states); `disc=N`
- `peek=ADDR` prints the string there; `poke=ADDR:text` writes ASCII; `copyw=FROM:TO:BYTES` (addresses in hex, no 0x)
- `auto=FRAMES:SEED:IDLE:PREFIX:EVERY` presses Circle through the story, picks random choices, logs each text page (Shift-JIS) to PREFIX.txt, a screenshot every EVERY pages and at choices, stops after IDLE frames with no new text

Title to first scene: `run=2700 tap=start:6:200 tap=start:6:400 tap=start:6:300 tap=circle:6:300 tap=circle:6:300 tap=circle:6:300 tap=down:6:30 tap=circle:6:300` (name entry is now open), `mash=circle:8:6:40 tap=triangle:6:120` then `mash=circle:8:6:40 tap=triangle:6:120` (name あああ あああ, at "is this OK?"), then `tap=circle:6:200`.

Jump to any scene: at "is this OK?", `copyw=ADDR:80061544:8` with ADDR from `scenes.txt` puts that overlay in place of sMy816; then press Circle. The player name used in text is at 80070678.

A saved state holds the program that was in memory. After changing the main program, start again from boot instead of loading an old state.
`sheet.py OUT.png COLUMNS IMAGES...` makes a contact sheet at 4:3.

More commands:
- `hex=ADDR:BYTES` writes raw bytes in memory order (a MIPS word goes in lowest byte first); `ram=FILE` saves memory.
- `route=...` and `until=...` play a full route; `explore=FRAMES:SEED:IDLE:PREFIX:ENTRY:FLAGFILE:BASESTATE` plays one scene again and again from a state at "is this OK?", tries every option of every menu, and gives each fresh start random story flags. FLAGFILE lines are `address size value value ...`; repeat a line to make it nearly certain, the last one wins. `SKIPDANCE=20` in the environment leaves most dances early, so more story is played.
- Scripts for this are in `coverage/`: `ex.sh` (one scene), `flags2.py` (which flags a scene reads), `ana.py` (lines seen), `un.py SCENE` (unseen lines), `gate.py SCENE` (which flags stand in front of unseen lines), `reach.py v` (unseen lines, split into reachable and dead code), `pdisc.py` (test disc with a condition forced). They still name the scratch folder they ran in; change that path first.
- Useful addresses: 8006fd84 date (816 to 829, 2 bytes), 8006fd86 time of day, 8006fd98 result of the last dance, 80070684 last choice or scene step, 8001ac58 the "who should I call?" picker (its answer also goes to 80070684: 5 Homura, 11 Takumi, 12 Jun).

## Results, 23 Dec 2026, afternoon (DSV menus5)
- One full route to Hikari's ending, English credits and back to the title: passed.
- All 76 story overlays played with many flag combinations: 9,650 of 9,851 distinct lines (98%) came up in English. No crash and no wrong text. "Stops" were only the opening movie and the endings playing out.
- The other 201 lines pass the automatic check (width, characters, labels) but were not seen; at least 34 of them sit in code the original game never runs.
- Some choices are cut in the original and show as a blank row (sMy816 "Don't go", sMi822 and sMi826 option 2). With the condition forced they show and play correctly.

## Results, 23 Dec 2026 (DSV test4)
- All 76 story overlays jumped to and auto-played for about 4 minutes of game time each, random choices, one run each: no crash, no garbled text found. 3,963 of 9,856 distinct English lines were reached; the rest are later branches. Screenshots were sampled, not all viewed.
- A long wait with an empty box (sMa822, sMi827) is a dance sequence, not a hang.
- `%e` lines only show when the byte at 80070660 is 5 (EVS voice-name data loaded); that check is in the original code. Forced with `poke=80070660:$'\x05' poke=80073e68:Kenny`, the line shows correctly. An English player name also works: `poke=80070678:Ken` after the name is confirmed.
