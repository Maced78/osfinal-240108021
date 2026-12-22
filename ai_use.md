# AI use - 240108021

| Date | What I asked | What I did with the answer |
|---|---|---|
| 2026-12-18 | Gave the project PDF and params.py to Claude (Anthropic) and asked it to explain every part and to create the programs (common.py, sched.py, paging.py, disk.py, burn.py, sleeper.py, run_burn.sh, touch.py, race.py, buffer.py, philo.py, fileio.py, machine_info.sh, run_all.sh)-- Not the code but only to create.  | Ran them on my own machine to check the errors, compared the simulator output with my hand-drawn Gantt charts and page tables. Measurements and predictions are my own. |
| 2026-12-18 | Asked what "page size" means, to make a better guess. | Claude explained the idea but did not tell the value; 
I kept my own guess in predictions.md. |
| 2026-12-18 | Showed my log.md for day 1 and asked for feedback. | Rewrote the "Problem" line in my own words (git repo question). |

| 2026-12-19 | Asked Claude to explain the Part C prediction questions (frames, LRU, FIFO). 
| 2026-12-19 | Asked how to see page faults with an OS tool and how to wrap long lines in nano. | Ran touch.py --pause with ps -o min_flt,maj_flt,rss in a second terminal; enabled softwrap in ~/.nanorc. |

| 2026-12-20 | Asked for the day 3 task list and an explanation of race conditions and the D prediction questions. | Wrote my own guesses (half lost, 1 slot fastest).
| 2026-12-20 | Asked why my photos were not in git. | Found they were in a copy of the folder in Downloads. |
| 2026-12-20 | Gave the output of race.py, buffer.py and philo.py. | Claude helped to enhance my sentences of answers (grammar) for D1, Q9, Q10, Q11; I saved them in report_notes.md. |

| 2026-12-21 | Asked for the day 4 task list and how should I write LRU/Clock tables; | Drew both tables by hand and checked them. |
| 2026-12-21 | Asked what fsync means, to make the E prediction. | Wrote my own guesses (4 KB 256x faster; fsync slower by file size / block size) |

| 2026-12-22 | Asked what common.py is and how it works. | Claude explained header() and read_params(); I can explain them in the defense. |
| 2026-12-22 | Asked Claude to check my GitHub repository. | It found that report.pdf on GitHub was an old version; I replaced it. |
