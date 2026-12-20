# buffer.py - Part D2: sinirli tampon (bounded buffer), uretici-tuketici
# kullanim:  python3 buffer.py               -> 1, BUF, 10*BUF slot ile zaman olcer
#            python3 buffer.py --slots 3     -> tek bir slot sayisi
#            python3 buffer.py --mode nolock      (Q10: Lock yok)
#            python3 buffer.py --mode lockfirst   (Q10: Lock'u semaphore'dan ONCE al)
# Araclar: empty = Semaphore(slots)  bos yer sayisi  (uretici bekler)
#          full  = Semaphore(0)      dolu yer sayisi (tuketici bekler)
#          mutex = Lock()            tampona ayni anda tek thread dokunsun
import argparse
import sys
import threading
import time
from collections import Counter
from common import header, read_params

STOP = None          # tuketiciye "bitti" demek icin ozel deger (poison pill)


class Buffer:
    def __init__(self, slots, mode):
        self.buf = [0] * slots
        self.n = slots
        self.inp = 0                     # bir sonraki yazilacak indeks
        self.out = 0                     # bir sonraki okunacak indeks
        self.empty = threading.Semaphore(slots)
        self.full = threading.Semaphore(0)
        self.mutex = threading.Lock()
        self.mode = mode

    def put(self, item):
        if self.mode == "lockfirst":
            self.mutex.acquire()         # YANLIS sira: once kilit...
            self.empty.acquire()         # ...sonra bekle -> tampon doluysa kilitle uyur
        else:
            self.empty.acquire()         # bos yer yoksa burada bekle
            if self.mode != "nolock":
                self.mutex.acquire()
        self.buf[self.inp] = item        # kritik bolge
        self.inp = (self.inp + 1) % self.n
        if self.mode != "nolock":
            self.mutex.release()
        self.full.release()              # "bir dolu yer daha var"

    def get(self):
        if self.mode == "lockfirst":
            self.mutex.acquire()
            self.full.acquire()
        else:
            self.full.acquire()          # dolu yer yoksa bekle
            if self.mode != "nolock":
                self.mutex.acquire()
        item = self.buf[self.out]
        self.out = (self.out + 1) % self.n
        if self.mode != "nolock":
            self.mutex.release()
        self.empty.release()
        return item


def run(slots, P, C, K, mode, timeout=20):
    b = Buffer(slots, mode)
    taken = [[] for _ in range(C)]       # her tuketicinin aldiklari

    def producer(j):                     # j = 1..P : j, j+P, j+2P, ... <= K
        for item in range(j, K + 1, P):
            b.put(item)

    def consumer(c):
        while True:
            x = b.get()
            if x is STOP:
                return
            taken[c].append(x)

    prods = [threading.Thread(target=producer, args=(j,), daemon=True) for j in range(1, P + 1)]
    cons = [threading.Thread(target=consumer, args=(c,), daemon=True) for c in range(C)]
    t0 = time.perf_counter()
    for t in cons + prods:
        t.start()
    end = t0 + timeout
    for t in prods:
        t.join(max(0, end - time.perf_counter()))
    if any(t.is_alive() for t in prods):
        return None, time.perf_counter() - t0, taken      # takildi (deadlock)
    for _ in range(C):
        b.put(STOP)                      # her tuketiciye bir "dur" isareti
    for t in cons:
        t.join(max(0, end - time.perf_counter()))
    if any(t.is_alive() for t in cons):
        return None, time.perf_counter() - t0, taken
    return sum(sum(x) for x in taken), time.perf_counter() - t0, taken


def check(taken, K):
    cnt = Counter(x for lst in taken for x in lst)
    missing = [i for i in range(1, K + 1) if cnt[i] == 0]
    dup = [i for i, c in cnt.items() if c > 1]
    return missing, dup


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slots", type=int, default=None)
    ap.add_argument("--mode", choices=["ok", "nolock", "lockfirst"], default="ok")
    ap.add_argument("--switch", type=float, default=None, help="setswitchinterval (nolock icin)")
    a = ap.parse_args()
    p = read_params()
    header(p["id"])
    if a.switch:
        sys.setswitchinterval(a.switch)
    P, C, K, BUF = p["PROD"], p["CONS"], p["K"], p["BUF"]
    expected = K * (K + 1) // 2          # 1+2+...+K (Gauss)
    print(f"PROD={P} CONS={C} K={K} BUF={BUF} mode={a.mode}")
    sizes = [a.slots] if a.slots else [1, BUF, 10 * BUF]
    for s in sizes:
        times = []
        for rep in range(3):
            total, dt, taken = run(s, P, C, K, a.mode)
            if total is None:
                print(f"slots={s}: HANG after {dt:.1f}s (deadlock), consumed so far "
                      f"{sum(len(x) for x in taken)}")
                break
            times.append(dt)
        else:
            missing, dup = check(taken, K)
            print(f"slots={s:>3} times={' '.join(f'{t:.3f}' for t in times)} "
                  f"median={sorted(times)[1]:.3f}s missing={len(missing)} duplicates={len(dup)}")
            print(f"SUM {total} EXPECTED {expected}")
            continue
        break


if __name__ == "__main__":
    main()
