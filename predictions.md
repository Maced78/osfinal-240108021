## Part A (before looking)
- CPU cores (physical / logical): I think my laptop has 24 logical processors. I am not sure about the physical cores, maybe half of that (12).
- RAM: I expect about 32 GB of RAM.
- Running processes now: I guess around 300-400 processes, because the browser and background services start many of them.
- Page size: I think the page size is 2 KB.# Predictions - 240108021

## Part B (before calculating)
- Lowest average waiting time among FCFS / SJF / RR / SRTF: I think SJF, because it always runs the shortest job first, so short jobs do not wait behind long ones.
- Lowest average response time: I think FCFS, because it runs the jobs slowly one after another in arrival order, without switching between them.

## Part C (before simulating)
- LRU page faults with F=5: I expect about 5 page faults.
- Will one more frame (F+1=6) help FIFO? I think no, because FIFO still only looks at which page was loaded first,
 so one more frame will not change which pages it removes.

## Part D
- D1: how many increments will be lost (out of 400000)? I think about half of them (around 200 000), because the two threads will often read the same value and overwrite each other.
- D2: fastest buffer size (1 / 5 / 50): I think 1 slot, because the threads can quickly take turns, but 5 slots may also be good because it balances the speed and the load well.
## Part E
- 4 KB vs 1 MB blocks: I think writing with 4 KB blocks is faster, about 256 times faster (1 MB / 4 KB = 256).
- How much slower will fsync be? I think fsync makes writing slower by (file size / block size) times, so the number of blocks decides it: for example 2 MB with 4 KB blocks and fsync after every block = 512 times slower.
