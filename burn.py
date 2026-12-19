# burn.py - Part B3: sadece hesap yapan (CPU-bound) program, ~15 saniye
# kullanim:  python3 burn.py --calibrate     -> bu makinede 15 sn icin kac tur gerektigini bulur
#            python3 burn.py [N]             -> N tur hesap yapar, ne kadar surdugunu basar
# Is miktari SABIT (N tur). Boylece cok kopya ayni anda calisinca sure uzar ve olcebiliriz.
import os
import sys
import time
import resource
from common import header

DEFAULT_N = 410_712_483          # from: python3 burn.py --calibrate


def work(n):
    x = 0
    for i in range(n):           # saf CPU isi: I/O yok, sleep yok
        x = (x + i * i) % 1_000_003
    return x


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--calibrate":
        n = 5_000_000
        t0 = time.perf_counter()
        work(n)
        dt = time.perf_counter() - t0
        need = int(n / dt * 15)
        print(f"{n} loops = {dt:.2f} s  ->  for 15 s, N is about {need:,}")
        print(f"set DEFAULT_N in burn.py to {need}, or run: python3 burn.py {need}")
        return

    n = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_N
    header()
    nice = os.nice(0)                                   # bu surecin nice degeri
    t0 = time.perf_counter()
    work(n)
    dt = time.perf_counter() - t0
    ru = resource.getrusage(resource.RUSAGE_SELF)
    # ru_nvcsw  = gonullu context switch (surec kendisi bekledi: sleep, I/O)
    # ru_nivcsw = zorunlu context switch (kuantum bitti / scheduler aldi)
    print(f"BURN pid={os.getpid()} nice={nice} N={n} time={dt:.2f}s "
          f"vol_cs={ru.ru_nvcsw} invol_cs={ru.ru_nivcsw}", flush=True)


if __name__ == "__main__":
    main()
