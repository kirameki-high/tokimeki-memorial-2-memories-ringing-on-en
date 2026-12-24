#!/bin/zsh
# setup.sh "DISC 1 FOLDER" "DISC 2 FOLDER"   (each holds the "(Track 1).bin" and "(Track 2).bin" of one original disc)
# Links the originals (never copies or changes them), checks them, unpacks the small files to x1 and writes handoff/script_jp.tsv.
set -e
A=("${1:A}" "${2:A}"); cd "${0:A:h}"; mkdir -p "MRO original"
for n in 1 2; do for t in 1 2; do f=("$A[$n]"/*"(Track $t).bin"); ln -sf "$f[1]" "MRO original/O$n-T$t.bin"; done
  ln -sf "$(readlink "MRO original/O$n-T1.bin")" d$n.bin
  printf 'FILE "O%s-T1.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\nFILE "O%s-T2.bin" BINARY\n  TRACK 02 AUDIO\n    INDEX 00 00:00:00\n    INDEX 01 00:02:00\n' $n $n > "MRO original/O$n.cue"; done
printf 'O1.cue\nO2.cue\n' > "MRO original/MRO.m3u"
[[ $(md5 -q d1.bin) == f4d16398f9a1f1f4f7d1df2bf853c7a5 && $(md5 -q d2.bin) == 3fd018f8611cb34e4a3ab703bb33a1f6 ]] || { echo "these are not the expected discs"; exit 1 }
python3 tools/extract.py d1.bin x1; python3 tools/dump_script.py > ../handoff/script_jp.tsv; wc -l ../handoff/script_jp.tsv
