#!/bin/zsh
# movies.sh: English titles in two movies -> mov/out (OPEN.STR: graduation banner; A_PART.STR: Godriller film title). Then the subtitles. Needs numpy in PY and Pillow in python3.
cd "${0:A:h}/.."; mkdir -p mov; cd mov; PY=${PY:-~/whisper-env/bin/python3}; mkdir -p fr out
[[ -e B_PART.STR ]] || python3 - <<'P' || exit 1
import sys;sys.path[:0]=['../tools','../../handoff/tools']
from iso import Disc
d=Disc('../d1.bin')
for a,l,s,_ in d.walk():
    if a.startswith('MOV/'): open(a[4:],'wb').write(b''.join(d.raw(l+i) for i in range(s//2048)))
P
clang -O2 -w -DDIMS='W=288,H=208,MBW=18,MBH=13,NF=6000' -o mvA ../tools/mvpatch.c && clang -O2 -w -DDIMS='W=320,H=192,MBW=20,MBH=12,NF=6000' -o mvO ../tools/mvpatch.c || exit 1
(./mvA A_PART.STR dump 0 95 fr/A.f32 && python3 ../tools/filmtitle_masks.py fr/masks.raw && $PY ../tools/filmtitle.py fr/A.f32 fr/masks.raw fr/A2.f32 && ./mvA A_PART.STR patch 0 95 fr/A2.f32 out/A_PART.STR | tail -1) &
(./mvO OPEN.STR dump 176 50 fr/O.f32 && python3 ../tools/gradbanner_text.py fr/banner.raw && $PY ../tools/gradbanner.py fr/O.f32 fr/banner.raw fr/O2.f32 && ./mvO OPEN.STR patch 176 50 fr/O2.f32 out/OPEN.STR | tail -1) &
wait
# subtitles on the two film clips (subs.tsv) -> mov/out; the versions without them stay in mov/nosub
mkdir -p nosub; cp -f out/A_PART.STR nosub/; cp -f B_PART.STR nosub/; python3 ../tools/subs_text.py fr/subs || exit 1
sub(){ ./mvA nosub/$1.STR dump $2 $3 fr/$1.s.f32 && $PY ../tools/subtitles.py $1 fr/$1.s.f32 $2 fr/$1.t.f32 fr/subs && ./mvA nosub/$1.STR patch $2 $3 fr/$1.t.f32 out/$1.STR | tail -1; }
sub A_PART 95 609; sub B_PART 60 1170
