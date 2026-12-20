# race.py - Part D1: race condition (yaris durumu)
# kullanim:  python3 race.py                 -> 5 kez kilitsiz + kilitli
#            python3 race.py --switch 1e-6   -> sys.setswitchinterval'i kucult (daha cok kayip)
# counter += 1 aslinda 3 adim: OKU, 1 EKLE, YAZ. Iki thread arasinda bu adimlar
# karisirsa bir artis kaybolur (lost update).
import sys
import threading
import time
from common import header, read_params

N = 200_000
counter = 0
lock = threading.Lock()


def unsafe():
    global counter
    for _ in range(N):
        counter += 1            # korumasiz kritik bolge


def inc(x):
    return x + 1


def unsafe_wide():
    """Ayni OKU-EKLE-YAZ, ama adimlar ayri satirlarda ve arada bir fonksiyon cagrisi var.
    CPython 3.10+ GIL'i sadece belirli noktalarda (fonksiyon cagrisi, dongu basi) birakir.
    'counter += 1' tek satirda bu noktalardan birine denk gelmiyor -> kayip gormeyebiliriz.
    Burada okuma ile yazma arasinda bir cagri var -> thread tam ortada degisebilir."""
    global counter
    for _ in range(N):
        c = counter             # OKU
        c = inc(c)              # EKLE (burada thread degisebilir)
        counter = c             # YAZ  (diger thread'in yazdigini ezer)


def safe():
    global counter
    for _ in range(N):
        with lock:              # ayni anda tek thread
            counter += 1


def run(fn, threads):
    global counter
    counter = 0
    ts = [threading.Thread(target=fn) for _ in range(threads)]
    t0 = time.perf_counter()
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return counter, time.perf_counter() - t0


def main():
    p = read_params()
    header(p["id"])
    if "--switch" in sys.argv:
        # GIL'in thread degistirme araligi (varsayilan 0.005 s). Kucultmek = daha sik
        # thread degisimi = OKU-EKLE-YAZ arasinda kesilme ihtimali artar.
        sys.setswitchinterval(float(sys.argv[sys.argv.index("--switch") + 1]))
    print(f"python={sys.version.split()[0]} switchinterval={sys.getswitchinterval()}")
    P = p["PROD"]
    exp = P * N
    for i in range(1, 6):
        c, dt = run(unsafe, P)
        print(f"RUN {i} no-lock counter={c} expected={exp} lost={exp - c} time={dt:.3f}s")
    for i in range(1, 6):
        c, dt = run(unsafe_wide, P)
        print(f"WIDE {i} no-lock counter={c} expected={exp} lost={exp - c} time={dt:.3f}s")
    c, dt_safe = run(safe, P)
    _, dt_un = run(unsafe, P)
    print(f"LOCK counter={c} expected={exp} lost={exp - c} time={dt_safe:.3f}s "
          f"(no-lock {dt_un:.3f}s, x{dt_safe / dt_un:.1f} slower)")


if __name__ == "__main__":
    main()
