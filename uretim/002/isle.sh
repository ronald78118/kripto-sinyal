#!/bin/bash
# Sahneleri ayri ayri isler (kesim karelerinde), sonra kopyalayarak birlestirir.
cd "$(dirname "$0")";O=$1;mkdir -p $O;export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
printf '%s\n' "750 894 6" "1056 1179 8" "102 235 2" "235 369 3" "600 750 5" "894 1056 7" "369 600 4" "0 102 1" "1179 1290 9" | xargs -P2 -L1 bash -c 'python3 kurgu.py $1 $2 '$O'/s$3.mp4' _
for i in 1 2 3 4 5 6 7 8 9;do echo "file s$i.mp4";done > $O/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/l.txt -c copy $O/v.mp4
