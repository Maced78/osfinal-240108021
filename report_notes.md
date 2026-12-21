Q4 


Yes. With 48 normal + 48 low-priority (nice 19) copies, the normal copies finished after 77–106 s (median ≈ 98 s), the low-priority ones after 160–176 s (median ≈ 169 s), so about 70 s later (≈1.7×). The low copies got very little CPU while normal copies were running and did most of their work after them. The normal copies were still about 25% slower than in the 48-copy run (≈98 s vs ≈78 s), so nice 19 did not stop the low copies completely. A likely reason is that load balancing between logical processors is not perfect, and a low copy on the sibling hyperthread of a busy core still slows that core down.
Doubling the copies from 24 to 48 increased the batch time from 37.4 s to 81.8 s (×2.19), roughly double: all 24 logical processors were already busy, so twice the work needs about twice the time. But 24 copies did not finish in 15 s: my 24 logical processors are 8 P-cores with Hyper-Threading (16 threads) plus 8 E-cores, and two threads on one core share it, while the E-cores are slower and the clock drops under full load. 24 × 14.6 s of work finished in 37.4 s, so the machine behaved like about 9.4 full-speed cores.


Q5

burn.py alone (measured with /usr/bin/time -v): 1 voluntary and 51 involuntary context switches in 14.6 s. sleeper.py: 1002 voluntary and 3 involuntary. burn.py never waits for anything, so it only leaves the CPU when the scheduler takes it away (involuntary, e.g. timer tick or another task needs the CPU). sleeper.py gives the CPU away itself 1000 times when it calls sleep (voluntary), and while it runs it is so short that it is almost never preempted. In the 48-copy batches the involuntary switches of each burn.py grew to about 10 000, because two copies share every logical processor.

Q6

Expected first-pass faults: S/2 = 32 MB = 33 554 432 B / 4096 B = 8192 pages → 8192 minor faults. Measured: exactly 8192 in all 3 runs, and 0 in the second pass. mmap only reserves virtual addresses (after mmap minflt grew by only 2 and RSS stayed ~11.4 MB). The first write to each page causes a page fault: the kernel finds a free physical page, fills it with zeros and adds it to the page table (demand paging). RSS grew from 11 424 kB to 44 256 kB (+32 MB). The second pass finds all pages already mapped, so there are no faults and it is only memory writes: 0.2 ms vs 8.2–14.0 ms, about 40–70× faster (about 1–1.7 µs per page fault).Measured with ps -o min_flt,maj_flt,rss: minor faults 1149 → 1149 after mmap → 9342 after pass 1 (+8193) → 9342 after pass 2; RSS 11 456 → 44 288 kB (+32 MB); major faults stayed 0.

Q7

No. In touch.py all faults were minor (majflt stayed 0): no disk was used, the kernel only gave a fresh zero page. The faults in my simulator correspond to major faults: the page must be read from disk (swap or a file), which is thousands of times slower. A minor fault is resolved in memory (new zero page, or a page already in the page cache); a major fault needs disk I/O.

Q8

FIFO 11, LRU 9, OPT 8, Clock 11 faults with F=5; with F=6 all four had 8. The string has 8 different pages, so 8 faults are the minimum. OPT was best and LRU was only 1 fault behind it. A real OS cannot use OPT because it needs to know which pages the program will use in the future; LRU uses the past as a guess for the future. My predictions were wrong: LRU had 9 faults, not 5, and one more frame helped FIFO (11 -> 8). Belady string found by my search: 4 3 1 0 4 3 2 4 3 1 0 2 (FIFO 9 faults with 3 frames, 10 with 4).

D1

With the normal counter += 1 I lost 0 updates in all 10 runs (Python 3.14.4), also with sys.setswitchinterval(1e-6). I predicted about half would be lost. In CPython only one thread runs Python code at a time (the GIL), and it switches threads only at certain points of the bytecode (function calls, jumps back in a loop). counter += 1 is so short that it is never interrupted between read and write. setswitchinterval sets how often the running thread is asked to give up the GIL (default 5 ms); a smaller value means more switches, but they still happen only at those points. To show that the race is real, I split the update into read, a function call, and write (WIDE). Now threads can switch in the middle: with the default interval 2 of 5 runs lost updates (55 916 and 5 112), with 1e-6 all 5 runs lost 93 920–118 712 updates (about 25%). With a threading.Lock I lost 0, but it was 2.8–3.2× slower (0.042–0.047 s vs 0.015 s), because every increment acquires and releases the lock.

Q9

Wait-for graph (photos/d3_waitfor.jpg): P0 → P1 → P2 → P3 → P4 → P0. Each philosopher i holds fork i and waits for fork (i+1) mod 5, held by the next one, so the graph is a cycle and the watchdog printed DEADLOCK after 3 s with all forks held and 0 meals. All four Coffman conditions held: mutual exclusion (a fork is a Lock), hold and wait (keep the left fork while waiting), no preemption (nobody takes a fork away), circular wait. My fix (always take the lower-numbered fork first; philosopher 4 takes fork 0 before fork 4) breaks circular wait: there is a global order of forks, so a cycle is impossible. In 30 s there was no deadlock; meals: [124, 248, 248, 248, 124]. Philosophers 0 and 4 ate half as often because both want fork 0 as their first fork, so they take turns on it, while 1, 2 and 3 never wait for the same first fork.

Q10

Lock taken before the semaphore (--mode lockfirst): the program hung after 20 s with 0 items consumed. A thread took the mutex and then waited on the semaphore (for example a consumer on full while the buffer was empty). It sleeps while holding the mutex, so the producer that would release full can never get the mutex: deadlock. Without the lock (--mode nolock, also with switchinterval 1e-6) I did not lose or duplicate any item in my runs. The semaphores still limit how many threads are in put/get, and between self.buf[self.inp] = item and self.inp = ... there is no function call, so the GIL did not switch there. This is luck from the CPython implementation, not correctness: two producers can still read the same inp and overwrite each other's item, and in a language without a GIL (C, Java) or a free-threaded Python this would break.

Q11:

1 slot: 0.068 s, 5 slots: 0.037 s, 50 slots: 0.013 s (median of 3). With 1 slot every item needs a hand-off: the producer must wait until a consumer has emptied the slot, so threads block and wake up for every one of the 3600 items (many context switches). With 5 slots a producer can put several items before it blocks. With 50 slots producers and consumers almost never wait for each other, so it is 5× faster than 1 slot. I predicted 1 slot would be fastest, which was wrong: a small buffer does not make threads "take turns faster", it makes them wait more.

Q12

Without fsync, write() only copies the data into the page cache in RAM and returns, so I measured memory speed, not disk speed (64 MB with 4 KB blocks: 1792 MB/s, 1 MB blocks: 2697 MB/s). At that moment the data is only in RAM; the kernel writes it to the SSD later in the background, and it is lost if the power fails before that. With fsync after every 4 KB block the speed fell to 6.8 MB/s (about 260x slower, about 0.57 ms per fsync), because every fsync waits until the SSD confirms the write. One fsync at the end of 64 MB was not measurably slower (2049-2945 MB/s), because my NVMe SSD flushes 64 MB very quickly.

Q13

The first read came from the SSD after I removed the file from the page cache: 4302 MB/s. The second read came from the page cache in RAM: 16 549 MB/s, 3.8x faster. It becomes slow again when the pages leave the cache: other programs need the memory, the cache is dropped (echo 3 > /proc/sys/vm/drop_caches), the computer restarts, or the file is bigger than the free RAM.

Q14

Not for head movement. My disk is an NVMe SSD (lsblk ROTA = 0) with no moving head, so the distance between cylinders costs nothing, and the difference between FCFS (464) and SSTF (146) in E1 would not exist on it. Linux uses the "none" scheduler for my disk. What still matters on an SSD is the number and size of requests, as E2 showed (4 KB vs 1 MB blocks, 512 fsyncs), so the OS still merges small requests and keeps fairness between processes.
