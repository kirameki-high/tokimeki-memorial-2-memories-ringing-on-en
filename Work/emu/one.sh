#!/bin/zsh
# one.sh SCENE SEED  (called by cov.sh; G F O R IDLE EVSALL come from its environment). EVSALL=1: load voice-name data for a character this scene names (coverage/evs.txt)
E="${0:A:h}"
if [[ -n $EVSALL ]]; then v=$(python3 -c "import sys;[print(','.join(l.split()[1:])) for l in open(sys.argv[1]) if l.split()[0]==sys.argv[2]]" "$E/coverage/evs.txt" ${1:u}); [[ -n $v ]] && export EVS=$v; fi
nice "$E/run.sh" "$G" "explore=$F:$2:${IDLE:-7000}:$O/$1_$2:$1:$E/coverage/flags/${1:u}.txt:$R"
