#!/bin/zsh
# d.sh ADDR COUNT [FILE BASE SKIP]: disassemble MAIN.EXE (default), or another file
cd "${0:A:h}/.."; python3 tools/da.py ${3:-x1/MAIN.EXE} ${4:-80038000} ${5:-800} $1 $2
