# Tokimeki Memorial 2 Substories Vol. 3: Memories Ringing On — PlayStation English patch

Tools, English script and notes for an unofficial English translation of *Tokimeki Memorial 2 Substories Vol. 3:
Memories Ringing On* (ときめきメモリアル2 Substories Memories Ringing On, Konami / KCE Tokyo, 2001,
PlayStation, two discs).

**Status (30 December 2026): v0.7.2, the whole game is translated.** Testing on a real PlayStation has not been done.
Changes and version rules are in [CHANGELOG.md](CHANGELOG.md).

- In English: every scene (37,050 lines and choices), menus, memory card messages, name entry, bowling and billiards,
  the ending credits, the title logo, signs in the pictures, and subtitles on the two film clips.
- Still in Japanese: song lyrics (on purpose), very small or cut-off print in the pictures, and one line in an unused test
  scene. Four shouts in the film clips have no subtitle, because the words could not be made out for certain.

## Screenshots

| | |
|---|---|
| ![Title screen with an English logo and menu](screenshots/title.png) | ![Kotoko in the cooking room, with an English line of dialogue](screenshots/kotoko.png) |
| ![Hikari with a choice of two English answers](screenshots/hikari-choice.png) | ![Bowling minigame title screen in English](screenshots/bowling.png) |

Taken from the English patch running in a test emulator.

The translation and tools were made with Claude (Anthropic), directed by Craig.

## Disclaimer

This is an unofficial fan project, not affiliated with, endorsed by or sponsored by Konami. *Tokimeki Memorial*
and all related names, characters and artwork belong to Konami Digital Entertainment.

This repository contains no disc images, BIOS files, saves or dump of the Japanese script, and no pictures from the game
apart from the four screenshots above. The menu word lists
(`Work/menus/*_en.tsv`) do hold the short Japanese texts they replace. You need your own copy of the game. Only xdelta
patches will be released, never patched images.

## Which discs you need

The Japanese PlayStation version, both discs, as BIN/CUE images. Only Track 1 of each disc changes.

| | Disc 1 (SLPM-86881) | Disc 2 (SLPM-86882) |
|---|---|---|
| Original Track 1 (MD5) | `f4d16398f9a1f1f4f7d1df2bf853c7a5` | `3fd018f8611cb34e4a3ab703bb33a1f6` |
| English Track 1, v0.7.2 | `7686654d3182061bc4d438d44ca04146` | `fbb26583506361e4e3d82f972293b387` |
| English Track 1, v0.7.1 | `b5a149787994474219af82fa6537327c` | `d4099929be1e8e660ad9e73e05e1898a` |
| English Track 1, v0.7.0 | `7d060fc2f9ae201eb1e3d76b0b2a3289` | `f198e1cda9557addc42aee3a5d1157cf` |
| English Track 1, v0.6.0 | `0dc899f13895e0bb02af013c4db4b92f` | `8a5381574a106ad9610d3b9a6a201c93` |
| English Track 1, v0.5.0 | `838c2d0d00aba56f0ab04892a79a72c4` | `0c4c26f1db2dde4d1e4b477286ad0008` |

## Installing a patch

1. Copy your disc folders and work on the copies.
2. With an xdelta program (xdelta3, or Delta Patcher on Windows), apply `MRO-English-v0.7.2-disc1.xdelta` to Track 1 of
   disc 1 and `MRO-English-v0.7.2-disc2.xdelta` to Track 1 of disc 2. On the command line:
   `xdelta3 -d -B 134217728 -s "ORIGINAL TRACK 1.bin" PATCH.xdelta "ENGLISH TRACK 1.bin"`
3. Put each new Track 1 in its disc folder under the name the `.cue` file expects. Track 2 stays as it is.
4. For OpenEmu, make a text file ending in `.m3u` that lists both `.cue` files, and add that.

Always patch the original Japanese discs, not an earlier English version.

## Testing so far

- More than 99% of the script's lines have been seen on screen in a test emulator, with no garbled text. The rest have only
  passed the automatic checks. Most of this was on test builds with the same script apart from the fixes in the changelog.
- Six play-throughs with random choices went from New Game through the disc change to an ending and the credits.
- Tested with OpenEmu's PlayStation core and a Japanese BIOS, not on a real PlayStation. The spoken-nickname lines were
  shown by setting their flag in memory, without real voice data.
- Some staff names in the credits, and the first name of Kureha Sakura, are not confirmed by a second source.

## What is where

| Folder | Contents |
|---|---|
| `translations/` | The English script, one file per scene, one line per line of the game. Names and style are in `STYLE.md` |
| `handoff/` | Notes. `01-progress.md` is the current state; `README.md` was written before translation began |
| `Work/tools/` | Reads the discs, checks the script, adds the narrow font, menus, name entry and pictures, builds the discs and makes the patches |
| `Work/menus/` | Menu, credits and save title text |
| `Work/emu/` | Runs a build without a window for testing (macOS, uses OpenEmu's own emulator core and BIOS) |

The folder names match the working folder on purpose: the tools find each other by these paths.

## Building

You need macOS, Python 3.10 or newer, `python3 -m pip install -r requirements.txt`, and `xdelta3` for the patches.
The original discs are only read, never changed.

```sh
Work/setup.sh "FOLDER WITH DISC 1" "FOLDER WITH DISC 2"
python3 Work/tools/checktr.py
Work/newbuild.sh "MRO v0.7.2"
Work/tools/make_patches.sh "Work/MRO v0.7.2" v0.7.2
```

`checktr.py` tests line widths, line counts, labels and choices. It should end with `problems: 0`. `newbuild.sh` refuses to overwrite a build.
The English movies are made first, with `Work/tools/movies.sh`; `NOMOVIES=1` leaves them in Japanese.
Put `NOSIGNS=1` in front of `newbuild.sh` to leave the logo and signs in Japanese, as in v0.5.0.

## Changing a line

Edit the scene's file in `translations/`, keeping the same number of lines, then run the last three steps with a new version
number. `主人公` stands for the player's name and `%e` for the nickname, so leave both as they are. The rest of the
rules are in [translations/STYLE.md](translations/STYLE.md).
