# Daily log - 240108021


## Day 1 - 2026-12-18
- Time: 20:48 - 22:19
- Did: Created files and git , about project ; made a prediction about the cores, RAM, page sizes and etc , and then observed their actual points
and also predicted the FCFS / SJF / RR / SRTF average waiting and response times

- Problem:
Problem: At first I did not understand where my commits go, because I had no GitHub repo. 
I found out that git init creates a local repository in the hidden .git folder, and the whole folder is submitted as a zip.

- Learned:

Learned about the size of pages, which was unknown for me, and also how many threads are there running currently in my pc
## Day 2 - 2026-12-19

- Time: 21:00 - 21:36
- Did: Calibrated burn.py to about 15 s and ran it with 24, 48 and 48+48 (nice 19) copies, then compared the context switches of burn.py and sleeper.py. I also ran touch.py three times and measured its page faults with ps from a second terminal.
- Problem: I expected 24 copies to finish in 15 s because I have 24 logical processors, but they took about 37 s. I found out that 16 of them are hyperthreads of 8 P-cores and the other 8 are slower E-cores, so they are not 24 full cores.
- Learned: mmap does not give real memory; the first write to each page causes a minor page fault (exactly 8192 for 32 MB), and the second pass is about 50 times faster because the pages are already mapped.
## Day 3 - 2026-12-20
- Time: 21:15 - 22:28
- Did: Ran race.py, buffer.py (1, 5, 50 slots and the Q10 modes) and philo.py (deadlock and the ordering fix), drew the wait-for graph and my hand Gantt charts for RR and SRTF.
- Problem: I committed sched.py before the photo of my hand Gantt charts, because the photos were saved in the wrong folder (an old copy in Downloads). The paper was drawn before I ran sched.py; I moved the photos and committed them as soon as I noticed, without changing the paper or the git history.
- Learned: counter += 1 never lost an update in Python because of the GIL; only when I split read and write did I see up to 118 712 lost updates. A bigger buffer was faster, not slower.
## Day 4 - 2026-12-21
- Time: 21:30 - 22:22
- Did: Drew the LRU and Clock tables by hand, committed the photos, then ran paging.py with the Belady search, disk.py and fileio.py.
- Problem: The Clock table was hard because the R bits and the hand change at every fault; at step 14 all R bits were 1, so the hand had to go a full circle before replacing frame 0. I checked my paper with paging.py -v and they matched.
- Learned: fsync after every 4 KB block made writing 260 times slower (6.8 MB/s), but one fsync at the end of 64 MB cost almost nothing on my NVMe SSD.
## Day 5 - 2026-12-22
- Time: 19:20 - 20:04
- Did: Turned my notes into the final report, rewrote the draft in my own words, added all photos and exported report.pdf (7 pages). I also renamed the C1 photos to c1.jpg and checked the whole repository.
- Problem: My Q1 answer said "only a browser is open", but my screenshots show the terminal, VS Code and the Claude app too. I changed the sentence in the report and in machine.md so that the text matches the screenshots, instead of changing the screenshots.
- Learned: Writing "prediction / result / why different" for every part showed me that most of my wrong guesses came from the same thing: I did not think about what the OS does in between (page cache, GIL, hyperthreads, kernel threads).
