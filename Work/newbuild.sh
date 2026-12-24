#!/bin/zsh
# newbuild.sh "MRO vX.Y.Z": new build folder from fresh copies of the originals, with everything translated so far. Refuses to overwrite.
cd "${0:A:h}"; B="$1"; [[ ! $B =~ '^MRO v[0-9]+\.[0-9]+\.[0-9]+$' || -e $B ]] && { echo "give a new version, like \"MRO v0.5.0\""; exit 1 }
python3 tools/checktr.py | grep -v 'lines, wid' | cut -c1-300; python3 tools/build.py | grep BIG && exit 1
[[ -z $NOSIGNS ]] && { python3 tools/signs.py && python3 tools/logo.py && python3 tools/thumbs.py || exit 1 }   # English signs and logo -> pics/out
mkdir "$B"; for n in 1 2; do cp -c "$(readlink -f d$n.bin)" "$B/MRO$n-T1.bin"; cp -c "$(readlink -f "MRO original/O$n-T2.bin")" "$B/MRO$n-T2.bin"; chmod u+w "$B"/*.bin; sed "s/O$n-/MRO$n-/" "MRO original/O$n.cue" > "$B/MRO$n.cue"; done
printf 'MRO1.cue\nMRO2.cue\n' > "$B/$B.m3u"
for n in 1 2; do python3 -W ignore tools/build.py d$n.bin "$B/MRO$n-T1.bin" & done; wait
for n in 1 2; do md5 -q d$n.bin & done | sort | tr "\n" " " | grep -q "3fd018f8611cb34e4a3ab703bb33a1f6 f4d16398f9a1f1f4f7d1df2bf853c7a5" && echo originals unchanged || echo ORIGINALS DIFFER
