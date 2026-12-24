#!/bin/zsh
# cov.sh "MRO testN" OUTDIR FRAMES SCENE...  explore scenes in parallel (P=6 at once, SEEDS="1 2", IDLE=7000 frames without text before giving up); results in emu/OUTDIR. Finished scenes are skipped, so the same command carries on after a stop.
# EVSALL=1 also turns on the spoken-nickname lines (needs PSX=psx_mro6)
W="${0:A:h}/.."; cd $W; G="$PWD/$1/$1.m3u"; O=$PWD/emu/$2; F=$3; shift 3; mkdir -p $O; R=$PWD/emu/s/ready_${${G:h:t}// /_}.st
if [[ ! -e $R ]]; then N=($(cat emu/newgame.txt)); ./emu/run.sh "$G" ${N[1,-3]} save=$R; fi
for s in $@; do for k in ${=SEEDS:-1 2}; do tail -1 $O/${s}_$k.txt 2>/dev/null | grep -q '^\[done\]' || echo $s $k; done; done | G=$G F=$F O=$O R=$R xargs -P ${P:-6} -L 1 ./emu/one.sh | grep -v '^shot'
