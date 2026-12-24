# Memories Ringing On: start here

First look at **Tokimeki Memorial 2 Substories Vol. 3: Memories Ringing On** (PS1, Konami/KCE Tokyo, 30 August 2001). Written 23 Dec 2026 from a read-only look at copies of both discs. Nothing has been translated, patched or run.

**The short version:** it uses the same kind of script and drawing code as Dancing Summer Vacation (DSV), but it is a later version with more differences, and the script is about 2.5 times as long. Do Leaping School Festival first if there is a choice.

"Found" = read from the disc or code. "Guess" = not checked.

## Discs (found)
| | Disc 1 | Disc 2 |
|---|---|---|
| Boot program | SLPM_868.81 (47 KB) | SLPM_868.82 (47 KB) |
| Data track MD5 | f4d16398f9a1f1f4f7d1df2bf853c7a5 | 3fd018f8611cb34e4a3ab703bb33a1f6 |
| Data track sectors | 305,041 | 279,026 |

- The originals are still .7z files in this folder. Each disc has a data track and one audio track. The .url file in the archive is not part of the game.
- Programs and scene files are identical on both discs. **DATA.ARC is not:** 510 MB on Disc 1, 278 MB on Disc 2. Picture changes may have to be made in both.
- The boot program only starts **MAIN.EXE** (loads at 80038000, 0x58000 bytes). BALL.EXE holds bowling and/or billiards; its text has not been looked at.
- Movies on both discs: MOV/OPEN, A_PART, B_PART.STR. Not viewed.
- DUMMY.DA (27.6 MB) looks like the audio track listed as a file. Do not assume it is free space.

## Script (found)
- 89 scene files in BIN to BIN6, loaded at **800d4000**. Plain Shift-JIS strings, reached by lui/addiu pairs, as in DSV.
- 36,425 displayed lines and 897 choices found; 1 more call not resolved. 24,915 different strings, about 378,000 characters. Longest string 56 bytes. About 350 strings also appear in DSV.
- The player's name is written **主人公** (6 bytes) here, not 主役. `%e` (nickname) is in the scenes, but the text `%e` is not in MAIN.EXE.
- Some choices use a full-width number then ● instead of 『.
- Largest scene file: SHK0219.BIN, 259,120 bytes. Median spare room in a file's last sector: 1,016 bytes.
- MAIN.EXE holds more story text than DSV's did, including a monologue about the bell and graduation day, and many developer error messages that need no translation.

## Functions in MAIN.EXE
| DSV | Here | What |
|---|---|---|
| 8001c5dc | 80042bd0 | Add one line. Buffer 80092640, 256 bytes a line; row counter gp+130, row limit gp+106 |
| 800160a0 | 800427b8 | Draw line. Takes a second argument (always 1 from add-line). Columns gp+104; VRAM x starts at **640**, not 512 |
| 80015e48 | 80042318 | Draw one letter |
| 8005bc08 | 800830b8 | BIOS font call B0:51h, so the text font is again the BIOS |
| 8001c894 | 80044bdc | Add a choice |
| 8001c928 | 80045048 (likely) | Last choice |
| 80017fd4 | 800440d8 (likely) | Play voice clip; the clip name is in a0 here |
| 80016748, 80019a34 | not found | Wait for a button; name entry grid |

- **Font patch:** the letter and line functions, and the small ones between them, take 80042318-80042bcf, 2,232 bytes. DSV's replacement used 2,668. Look for unused code (`deadcode.py`) or another place for the font.
- The player's name is read from *(8008ff0c) + 4220, up to 3 letters.
- FONT3.TIM is identical to the one in Leaping School Festival.

## New in this game (from Japanese fan wikis; check in the game)
- It can load clear data from the first two Substories, which changes some events. Our DSV patch stores names as plain ASCII letters, up to 6, so test that an English DSV save loads here.
- Many endings (about 17 are reported, some hidden or bad), so plan more test time.
- Minigames: bowling and billiards.
- Cast: Hikari, Kotoko and Kasumi lead, with a Kaedeko route. Guests from the first game: Shiori Fujisaki 藤崎詩織, Miharu Tatebayashi 館林見晴. Also Sumire Nozaki 野咲すみれ, Shunichi Kagaya 加賀谷俊一, Rumi Kanbe 神戸留美, the principal 爆裂山.

## Next
1. Read the skill `ps1-tokimeki-translation`.
2. Unpack the discs into `Japanese/`, check the MD5s above, then make `Patches/`, `Work/` and `English/`.
3. Copy the tools from `../Leaping School Festival` if that project has working ones, otherwise from `../Dancing Summer Vacation` (`handoff/tools`, `Work/tools`, `Work/menus/tools`, `Work/emu`). Replace the addresses, the overlay base, the name token and the file names.
4. Run the original game in the windowless emulator first, then a one-line test, then the font.

`tools/find_functions.py` made most of the table above. File lists: `disc1_files.txt`, `disc2_files.txt`.

## Late learnings from Dancing Summer Vacation (23 Dec 2026, after v0.5)
These came after this note was first written, and are worth checking in work already started:
- **build.py:** copies made before this date place equally long strings in a random order, so two builds of the same script get different checksums. In `Work/tools/build.py`, change the sort to `key=lambda e:(-len(e),e)`. The copies in this folder and in DSV still have the old line.
- **Patches:** use `-B 134217728` with xdelta3. A 1 GB window pushed the Mac into swap. If a movie is redrawn, also make a small patch without it (about 1 MB instead of 80 MB in DSV).
- **Test scripts moved:** they are now in DSV's `Work/emu/coverage` (not `Work/emu/progress/t5`), described in `Work/emu/README.md`. They still contain an old scratch path.
- **Reaching the last lines:** random story flags stalled at about 82% of lines in DSV. `flags2.py`, `gate.py`, `reach.py` and `pdisc.py` got it to 98%.
- **Not faults in DSV:** a black screen after the credits when a test jumps straight to an ending, and blank rows in some menus (options cut from the original). Check the original game before treating these as bugs.
