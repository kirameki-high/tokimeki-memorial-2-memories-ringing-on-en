#!/bin/zsh
# make_patches.sh "FOLDER WITH THE ENGLISH BUILD" VERSION     writes Patches/VERSION/, one xdelta per disc, and proves each one:
# checks the originals first, applies the patch and compares the result byte for byte. -A= keeps this Mac's file names out of the patch.
set -e
export PATH=/opt/homebrew/bin:$PATH
cd "${0:A:h}/../.."; S="$1"; V="$2"; [[ -d $S && -n $V ]] || { echo "usage: make_patches.sh BUILD VERSION"; exit 1 }
[[ -e "Patches/$V" ]] && { echo "Patches/$V is already there"; exit 1 }
T=$(mktemp -d); trap 'rm -rf $T' EXIT; O=(Work/d1.bin Work/d2.bin)
for d in 1 2; do echo "original disc $d $(md5 -q "$(readlink -f $O[$d])")"; done | tee $T/sums
grep -q 3fd018f8611cb34e4a3ab703bb33a1f6 $T/sums && grep -q f4d16398f9a1f1f4f7d1df2bf853c7a5 $T/sums || { echo "originals are not as expected"; exit 1 }
mkdir -p "Patches/$V"
one() { local o="$(readlink -f $O[$1])" e="$S/MRO$1-T1.bin" p="Patches/$V/MRO-English-$V-disc$1.xdelta" out=$T/$1.bin
  xdelta3 -e -9 -S djw -B 134217728 -A= -f -s "$o" "$e" "$p" && xdelta3 -d -B 134217728 -f -s "$o" "$p" $out && cmp $out "$e" &&
  echo "ok  $p  $(stat -f %z "$p") bytes  English Track 1 md5 $(md5 -q $out)" || { echo "FAILED disc $1"; return 1 }; rm -f $out }
one 1; one 2
for d in 1 2; do md5 -q "$(readlink -f $O[$d])"; done | diff - <(awk '{print $4}' $T/sums) && echo originals unchanged
