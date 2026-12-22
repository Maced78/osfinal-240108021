# Machine profile - 240108021

# Machine profile - 240108021

| Item | Value | Command / tool |
|---|---|---|
| User / computer name | akeo / mac | `whoami`, `hostname` |
| OS name and version | Ubuntu 26.04.1 LTS (Resolute Raccoon), kernel 7.0.0-48-generic | `cat /etc/os-release`, `uname -r` |
| CPU model | Intel Core i7-14650HX | `lscpu` |
| Physical cores / logical processors | 16 physical cores (8 P-cores with Hyper-Threading + 8 E-cores without) / 24 logical processors | `lscpu` (Core(s) per socket x Socket(s) / CPU(s)) |
| Total / free RAM | 30 GiB total, 21 GiB free, 25 GiB available; swap 8 GiB (unused) | `free -h` |
| Page size | 4096 bytes (4 KB) | `getconf PAGESIZE` |
| Running processes / threads | 468 processes / 1411 threads | `ps -e --no-headers \| wc -l`, `ps -eLf --no-headers \| wc -l` |
| File system of / and block size | ext4 on /dev/nvme0n1p5 (NVMe SSD), block size 4096 bytes | `df -T /`, `stat -f /` |
| Last boot time | 2026-12-18 20:03:45 | `uptime -s` |

Screenshots: photos/terminal.png (user@host visible), photos/top.png (top).

**Q1.** My furthest guess was the page size: I guessed 2 KB, but it is 4 KB, so I was off by a factor of two. 
I also underestimated the processes (I guessed 300-400, there are 468), because I did not count the many kernel threads and
 background services that run even when only a few programs are open (browser, terminal, VS Code, Claude).
 My core and RAM guesses were close: 24 logical processors is exactly right, and 30 GiB is the usable part of 32 GB.

**Q2.** My machine has 24 logical processors, so all 6 jobs of Part B could really run at the same time,
 each on its own logical processor.
 A scheduler still makes sense because right now 468 processes with 1411 threads share these 24 processors. 
Each logical processor can run only one thread at a time, so the OS must still decide which thread runs next, and every core
 has its own run queue that works like the single-CPU scheduler in Part B.
