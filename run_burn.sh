#!/usr/bin/env bash
# run_burn.sh - Part B3 deneyleri. Kullanim:  bash run_burn.sh  | tee out_burn.txt
#   1) L kopya (L = mantiksal islemci sayisi)
#   2) 2L kopya
#   3) 4L kopya, yarisi en dusuk oncelikte (nice -n 19)
#   4) context switch: burn.py ve sleeper.py icin /usr/bin/time -v
cd "$(dirname "$0")"
L=$(nproc)                       # mantiksal islemci sayisi
echo "logical processors L=$L"

run_batch () {                   # $1 = normal kopya sayisi, $2 = nice 19 kopya sayisi
  local normal=$1 low=$2
  echo "=== $normal normal + $low low-priority copies ==="
  local start=$(date +%s.%N)
  for i in $(seq 1 "$normal"); do python3 burn.py | grep BURN | sed 's/^/normal /' & done
  for i in $(seq 1 "$low");    do nice -n 19 python3 burn.py | grep BURN | sed 's/^/low    /' & done
  wait                           # hepsi bitene kadar bekle
  local end=$(date +%s.%N)
  echo "batch wall time: $(awk "BEGIN{printf \"%.2f\", $end - $start}") s"
}

run_batch "$L" 0
run_batch $((2*L)) 0
run_batch $((2*L)) $((2*L))

echo "=== context switches (GNU time -v) ==="
/usr/bin/time -v python3 burn.py   2>&1 | grep -E "BURN|Elapsed|context switches"
/usr/bin/time -v python3 sleeper.py 2>&1 | grep -E "SLEEP|Elapsed|context switches"
