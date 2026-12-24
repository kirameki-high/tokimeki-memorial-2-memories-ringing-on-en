#!/bin/zsh
# force1.sh SCENE NNN  (called by force.sh; G J F R PSX come from its environment)
E="${0:A:h}"
FORCE="$J/${1:u}_$2.f" nice "$E/run.sh" "$G" "explore=$F:${SEED:-1}:${IDLE:-7000}:$J/$1_$2:$1:$E/coverage/flags/${1:u}.txt:$R" | grep -v '^shot'
