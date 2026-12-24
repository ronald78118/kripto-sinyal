#!/bin/bash
# isle.sh KLASOR : cekimleri ayri isler, kopyalayarak birlestirir. COL=heykel.so (heykel.c, col.c'yi icerir). Kare 3000+ = eklenen iki heykel sahnesi (videoda 31.3-45.1 sn).
cd "$(dirname "$0")";O=$1;mkdir -p $O;export OMP_NUM_THREADS=1
printf '%s\n' "753 939 s7" "405 558 s4" "1047 1248 s9" "0 156 s1" "558 644 s5" "644 753 s6" "1248 1380 s10" "302 405 s3" "156 302 s2" "939 1047 s8" "3180 3300 n2" "3000 3090 n1a" "3300 3414 n3" "3090 3180 n1b" | xargs -P2 -L1 bash -c '[ -f '$O'/$3.mp4 ] || python3 kurgu.py $1 $2 '$O'/$3.mp4' _
S="s1 s2 s3 s4 s5 s6 s7 n1a n1b n2 n3 s8 s9 s10";for i in $S;do [ -f $O/$i.mp4 ] || { echo "eksik sahne $i";exit 1;};echo "file $i.mp4";done > $O/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/l.txt -c copy $O/v.mp4
