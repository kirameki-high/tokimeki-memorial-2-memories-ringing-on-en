#!/bin/zsh
# last play-throughs on the finished builds, BUILD:SEED. STILL=3000: a 10 s pause in the story is not the disc prompt.
cd "${0:A:h}/.."; export PSX=psx_mro9 STILL=3000; mkdir -p emu/route7
for a in 0.6.0:9 0.6.0:10 0.5.0:9; do v=${a%:*}; k=${a#*:}
(caffeinate -i ./emu/run.sh "$PWD/MRO v$v/MRO v$v.m3u" load=$PWD/emu/s/ready_MRO_v$v.st tap=circle:6:200 "route=450000:$k:$PWD/emu/route7/s${k}_$v:1" > emu/route7/s${k}_$v.log 2>&1) & done; wait
