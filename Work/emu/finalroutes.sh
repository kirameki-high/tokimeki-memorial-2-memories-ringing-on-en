#!/bin/zsh
# last play-throughs on the finished builds (seeds 7 and 8 on v0.6.0, 9 on v0.5.0)
cd "${0:A:h}/.."; export PSX=psx_mro8
for a in 0.6.0:7 0.6.0:8 0.5.0:9; do v=${a%:*}; k=${a#*:}
(caffeinate -i nice ./emu/run.sh "$PWD/MRO v$v/MRO v$v.m3u" load=$PWD/emu/s/ready_MRO_v$v.st tap=circle:6:200 "route=400000:$k:$PWD/emu/route6/r$k:1" > emu/route6/r$k.log 2>&1) & done; wait
