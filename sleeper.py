# sleeper.py - Part B3: 1000 kere 10 ms uyuyan program (context switch karsilastirmasi icin)
import os
import time
import resource
from common import header

header()
t0 = time.perf_counter()
for _ in range(1000):
    time.sleep(0.010)            # her uykuda surec CPU'yu kendi istegiyle birakir
dt = time.perf_counter() - t0
ru = resource.getrusage(resource.RUSAGE_SELF)
print(f"SLEEP pid={os.getpid()} time={dt:.2f}s vol_cs={ru.ru_nvcsw} invol_cs={ru.ru_nivcsw}")
