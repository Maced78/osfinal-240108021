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
