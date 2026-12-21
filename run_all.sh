#!/usr/bin/env bash
# run_all.sh - simulatorlerin ciktisini outputs/ klasorune kaydeder (teslim icin)
cd "$(dirname "$0")"
mkdir -p outputs
python3 sched.py                > outputs/out_sched.txt
python3 paging.py -v --belady   > outputs/out_paging.txt
python3 disk.py                 > outputs/out_disk.txt
grep -h -E "^(AVG|FAULTS|TOTAL|BELADY)" outputs/out_*.txt
