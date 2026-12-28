#!/bin/bash
# isle.sh KLASOR : sahneleri ayri isler (2 cekirdek), kopyalayarak birlestirir
cd "$(dirname "$0")";O=$1;mkdir -p $O;export OMP_NUM_THREADS=1 SS=${SS:-1.2}
printf '%s\n' "0 150 s1" "486 636 s4" "636 759 s5" "1092 1170 s8a" "1170 1248 s8b" "882 987 s7a" "987 1092 s7b" "759 882 s6" "288 387 s3a" "387 486 s3b" "150 288 s2" "1248 1380 s9" | xargs -P2 -L1 bash -c '[ -f '$O'/$3.mp4 ] || python3 kurgu.py $1 $2 '$O'/$3.mp4' _
for i in s1 s2 s3a s3b s4 s5 s6 s7a s7b s8a s8b s9;do [ -f $O/$i.mp4 ] || { echo "eksik $i";exit 1;};echo "file $i.mp4";done > $O/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/l.txt -c copy $O/v.mp4 && echo TAMAM
