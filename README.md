# Tokimeki Memorial 2 Substories Vol. 3: Memories Ringing On — PlayStation English patch

Tools, English script and notes for an unofficial English translation of *Tokimeki Memorial 2 Substories Vol. 3:
Memories Ringing On* (ときめきメモリアル2 Substories Memories Ringing On, Konami / KCE Tokyo, 2001,
PlayStation, two discs).

**Status (24 December 2026): the whole game is translated and in final testing.** Nothing has been released yet. The
first version will be v0.5.0. Changes and version rules are in [CHANGELOG.md](CHANGELOG.md).

- In English: every scene (37,050 lines and choices), menus, memory card messages, name entry, bowling and billiards,
  the redrawn title menu and minigame pictures, and the ending credits.
- Still in Japanese: song lyrics (on purpose), the game logo, signs in background art, and one line in an unused test scene.

The translation and tools were made with Claude (Anthropic), directed by Craig.

## Disclaimer

This is an unofficial fan project, not affiliated with, endorsed by or sponsored by Konami. *Tokimeki Memorial*
and all related names, characters and artwork belong to Konami Digital Entertainment.

This repository contains no disc images, BIOS files, saves, pictures or dump of the Japanese script. The menu word lists
(`Work/menus/*_en.tsv`) do hold the short Japanese texts they replace. You need your own copy of the game. Only xdelta
patches will be released, never patched images.

## Which discs you need

The Japanese PlayStation version, both discs, as BIN/CUE images. Only Track 1 of each disc changes.

| | Disc 1 (SLPM-86881) | Disc 2 (SLPM-86882) |
|---|---|---|
| Original Track 1 (MD5) | `f4d16398f9a1f1f4f7d1df2bf853c7a5` | `3fd018f8611cb34e4a3ab703bb33a1f6` |

## Testing so far

- 93% of the script's lines have been seen on screen in a test emulator, with no garbled text. The rest have only passed
  the automatic checks. A further run is under way.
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
Work/newbuild.sh "MRO v0.5.0"
Work/tools/make_patches.sh "Work/MRO v0.5.0" v0.5.0
```

`checktr.py` tests line widths, line counts, labels and choices. It should end with `problems: 2`; both are the film
hero's name (`%x`) and are correct. `newbuild.sh` refuses to overwrite a build.

## Changing a line

Edit the scene's file in `translations/`, keeping the same number of lines, then run the last three steps with a new version
number. `主人公` stands for the player's name and `%e` for the nickname, so leave both as they are. The rest of the
rules are in [translations/STYLE.md](translations/STYLE.md).
