#!/bin/zsh
# force.sh "MRO vX.Y.Z" JOBDIR FRAMES  play every job of coverage/force.py (JOBDIR/jobs.txt), P=6 at once; logs JOBDIR/SCENE_NNN.txt. Finished jobs are skipped, so the same command carries on after a stop.
W="${0:A:h}/.."
cd "$W"
export G="$PWD/$1/$1.m3u" J="$PWD/emu/$2" F="$3" R="$PWD/emu/s/ready_${1// /_}.st" PSX="${PSX:-psx_mro10}" EVERY=1000
if [[ ! -e $R ]]; then N=($(cat emu/newgame.txt)); ./emu/run.sh "$G" ${N[1,-3]} save=$R; fi
while read s k x; do
  tail -1 "$J/${s}_$k.txt" 2>/dev/null | grep -q '^\[done\]' || echo $s $k
done < "$J/jobs.txt" | xargs -P ${P:-6} -L 1 ./emu/force1.sh
