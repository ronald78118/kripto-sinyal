#!/bin/bash
# isle.sh KLASOR : sahneleri ayri isler (2 cekirdek), kopyalayarak birlestirir
cd "$(dirname "$0")";O=$1;mkdir -p $O;export OMP_NUM_THREADS=1 SS=${SS:-1.2}
printf '%s\n' "702 774 s6a" "0 75 s1a" "774 846 s6b" "75 150 s1b" "846 918 s6c" "438 558 s4" "150 294 s2" "558 702 s5" "294 438 s3" "918 1056 s7" "1056 1218 s8" "1218 1380 s9" | xargs -P2 -L1 bash -c '[ -f '$O'/$3.mp4 ] || python3 kurgu.py $1 $2 '$O'/$3.mp4' _
for i in s1a s1b s2 s3 s4 s5 s6a s6b s6c s7 s8 s9;do [ -f $O/$i.mp4 ] || { echo "eksik $i";exit 1;};echo "file $i.mp4";done > $O/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/l.txt -c copy $O/v.mp4 && echo TAMAM
