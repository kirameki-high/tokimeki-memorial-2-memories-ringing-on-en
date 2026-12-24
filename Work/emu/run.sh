#!/bin/zsh
# run.sh "path/to/game.m3u" COMMAND...   (no window; uses OpenEmu's own Mednafen core and BIOS; saves go to a temporary folder)
E="${0:A:h}"; G="${1:A}"; shift
export DYLD_FRAMEWORK_PATH=/Applications/OpenEmu.app/Contents/Frameworks
T=$(mktemp -d); "$E/${PSX:-psx_mro4}" "${SUP:-$T}" "$G" "$@" 2>&1 | grep -v 'Mednafen\]'; rm -rf "$T"
