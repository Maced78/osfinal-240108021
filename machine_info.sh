#!/usr/bin/env bash
# machine_info.sh - Part A icin ham bilgileri toplar. Kullanim: bash machine_info.sh | tee machine_raw.txt
# Bu ciktiyi okuyup machine.md'yi KENDI cumlelerinle doldur (komutu da yaz).
echo "### user@host";              echo "$(whoami)@$(hostname)"
echo "### OS (cat /etc/os-release, uname -r)"; grep -E '^(PRETTY_NAME|VERSION)=' /etc/os-release; uname -r
echo "### CPU (lscpu)";            lscpu | grep -E 'Model name|^CPU\(s\)|Thread\(s\) per core|Core\(s\) per socket|Socket\(s\)'
echo "### RAM (free -h)";          free -h
echo "### page size (getconf PAGESIZE)"; getconf PAGESIZE
echo "### processes (ps -e --no-headers | wc -l)"; ps -e --no-headers | wc -l
echo "### threads (ps -eLf --no-headers | wc -l)"; ps -eLf --no-headers | wc -l
echo "### filesystem of / (df -T /)"; df -T /
echo "### block size (stat -f /)"; stat -f / | grep -i 'block size'
echo "### last boot (uptime -s)";  uptime -s
