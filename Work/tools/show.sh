#!/bin/zsh
# show.sh NAME: Japanese still to do, shortened labels, into draft/NAME.jp
python3 tools/dr.py -p $1 | sed 's/「/:/;s/ *主人公:/P:/;s/　*:/:/;s/陽ノ下:/H:/;s/水無月:/K:/;s/坂城:/T:/;s/穂刈:/J:/;s/麻生:/A:/;s/ ~ 主人公: / ~ /' > draft/$1.jp; wc -c draft/$1.jp
