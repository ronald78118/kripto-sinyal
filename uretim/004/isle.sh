#!/bin/bash
# isle.sh KLASOR : sahneleri ayri isler (2 cekirdek, ~1 saat), kopyalayarak birlestirir
cd "$(dirname "$0")";O=$1;mkdir -p $O;export OMP_NUM_THREADS=1 SS=${SS:-1.3}
printf '%s\n' "657 741 s6a" "741 825 s6b" "0 141 s1" "141 273 s2" "531 657 s5" "825 981 s7" "273 399 s3" "399 531 s4" "981 1105 s8a" "1105 1230 s8b" "1230 1380 s9" | xargs -P2 -L1 bash -c '[ -f '$O'/$3.mp4 ] || python3 kurgu.py $1 $2 '$O'/$3.mp4' _
for i in s1 s2 s3 s4 s5 s6a s6b s7 s8a s8b s9;do [ -f $O/$i.mp4 ] || { echo "eksik $i";exit 1;};echo "file $i.mp4";done > $O/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/l.txt -c copy $O/v.mp4 && echo TAMAM
