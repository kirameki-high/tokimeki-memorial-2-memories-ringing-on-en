#!/bin/zsh
# seq.sh PREFIX STATE|- CMD... : one screenshot per command, contact sheet s/PREFIX.png, final state s/PREFIX.st  (G=game folder's m3u)
E="${0:A:h}"; S=$E/s; P=$1; L=$2; shift 2; A=(); F=(); i=0
[[ $L != - ]] && A+=(load=$L)
for c in "$@"; do A+=("$c"); if [[ $c = tap=* || $c = run=* || $c = mash=* ]]; then i=$((i+1)); f=$S/${P}_$(printf %02d $i).png; A+=(shot=$f); F+=($f); fi; done
"$E/run.sh" "${G:-$E/../MRO original/MRO.m3u}" $A save=$S/$P.st | grep -v '^shot'; python3 $E/sheet.py $S/$P.png ${COLS:-4} $F; rm -f $F
