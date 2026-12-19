Q4 


Yes. With 48 normal + 48 low-priority (nice 19) copies, the normal copies finished after 77–106 s (median ≈ 98 s), the low-priority ones after 160–176 s (median ≈ 169 s), so about 70 s later (≈1.7×). The low copies got very little CPU while normal copies were running and did most of their work after them. The normal copies were still about 25% slower than in the 48-copy run (≈98 s vs ≈78 s), so nice 19 did not stop the low copies completely. A likely reason is that load balancing between logical processors is not perfect, and a low copy on the sibling hyperthread of a busy core still slows that core down.
Doubling the copies from 24 to 48 increased the batch time from 37.4 s to 81.8 s (×2.19), roughly double: all 24 logical processors were already busy, so twice the work needs about twice the time. But 24 copies did not finish in 15 s: my 24 logical processors are 8 P-cores with Hyper-Threading (16 threads) plus 8 E-cores, and two threads on one core share it, while the E-cores are slower and the clock drops under full load. 24 × 14.6 s of work finished in 37.4 s, so the machine behaved like about 9.4 full-speed cores.


Q5

burn.py alone (measured with /usr/bin/time -v): 1 voluntary and 51 involuntary context switches in 14.6 s. sleeper.py: 1002 voluntary and 3 involuntary. burn.py never waits for anything, so it only leaves the CPU when the scheduler takes it away (involuntary, e.g. timer tick or another task needs the CPU). sleeper.py gives the CPU away itself 1000 times when it calls sleep (voluntary), and while it runs it is so short that it is almost never preempted. In the 48-copy batches the involuntary switches of each burn.py grew to about 10 000, because two copies share every logical processor.

Q6

Expected first-pass faults: S/2 = 32 MB = 33 554 432 B / 4096 B = 8192 pages → 8192 minor faults. Measured: exactly 8192 in all 3 runs, and 0 in the second pass. mmap only reserves virtual addresses (after mmap minflt grew by only 2 and RSS stayed ~11.4 MB). The first write to each page causes a page fault: the kernel finds a free physical page, fills it with zeros and adds it to the page table (demand paging). RSS grew from 11 424 kB to 44 256 kB (+32 MB). The second pass finds all pages already mapped, so there are no faults and it is only memory writes: 0.2 ms vs 8.2–14.0 ms, about 40–70× faster (about 1–1.7 µs per page fault).Measured with ps -o min_flt,maj_flt,rss: minor faults 1149 → 1149 after mmap → 9342 after pass 1 (+8193) → 9342 after pass 2; RSS 11 456 → 44 288 kB (+32 MB); major faults stayed 0.

Q7

No. In touch.py all faults were minor (majflt stayed 0): no disk was used, the kernel only gave a fresh zero page. The faults in my simulator correspond to major faults: the page must be read from disk (swap or a file), which is thousands of times slower. A minor fault is resolved in memory (new zero page, or a page already in the page cache); a major fault needs disk I/O.
