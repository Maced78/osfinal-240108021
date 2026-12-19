# touch.py - Part C3: first-touch (ilk dokunus) deneyi
# kullanim:  python3 touch.py            -> S/2 MB anonim bellek, her sayfaya 1 bayt, 2 tur
#            python3 touch.py --pause    -> her asamada durur, baska terminalden
#                                           ps -o pid,min_flt,maj_flt,rss -p <PID> ile bak
# Neden ilk tur yavas? mmap sadece SANAL adres ayirir. Fiziksel sayfa, o sayfaya ilk
# yazildiginda verilir (demand paging) -> her sayfa icin bir minor page fault.
import mmap
import os
import sys
import time
import resource
from common import header, read_params


def faults():
    ru = resource.getrusage(resource.RUSAGE_SELF)
    return ru.ru_minflt, ru.ru_majflt          # minor, major page fault sayaclari


def rss_kb():
    """Linux: /proc/self/status icindeki VmRSS = fiziksel bellekte duran kisim."""
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    return -1


def stage(name, pause):
    mn, mj = faults()
    print(f"[{name:13}] minflt={mn:>8} majflt={mj:>3} RSS={rss_kb():>8} kB", flush=True)
    if pause:
        input(f"   PID={os.getpid()} - check with ps, then press Enter... ")


def main():
    pause = "--pause" in sys.argv
    p = read_params()
    header(p["id"])
    size = p["S"] // 2 * 1024 * 1024           # S/2 MB
    page = mmap.PAGESIZE                       # Part A'daki sayfa boyutu (Linux: 4096)
    npages = size // page
    print(f"size={size // 2**20} MB page={page} B pages={npages} (expected faults ~{npages})")

    stage("before mmap", pause)
    mem = mmap.mmap(-1, size)                  # -1 = dosya yok -> anonim bellek
    stage("after mmap", pause)

    for rnd in (1, 2):
        mn0, _ = faults()
        t0 = time.perf_counter()
        for off in range(0, size, page):       # her sayfaya tam 1 bayt yaz
            mem[off] = 1
        dt = time.perf_counter() - t0
        mn1, _ = faults()
        print(f"PASS {rnd} time={dt * 1000:.1f} ms  new_minor_faults={mn1 - mn0}")
        stage(f"after pass {rnd}", pause)
    mem.close()


if __name__ == "__main__":
    main()
