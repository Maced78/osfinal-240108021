# philo.py - Part D3: yemek yiyen filozoflar
# kullanim:  python3 philo.py 1          -> Versiyon 1: herkes sol catali alir -> DEADLOCK
#            python3 philo.py 2 [sn]     -> Versiyon 2: catal siralama kurali, 30 sn calisir
# Watchdog: 3 saniye kimse yemezse DEADLOCK ve catallarin durumunu basar.
# Duzeltme (v2): her filozof ONCE kucuk numarali catali alir (resource ordering).
#   Filozof 4'un catallari 4 ve 0 -> once 0'i alir. Boylece dairesel bekleme (circular
#   wait) imkansiz olur: Coffman kosullarindan "circular wait" kirilir.
import os
import sys
import threading
import time
from common import header, read_params

N = 5
forks = [threading.Lock() for _ in range(N)]
holder = [None] * N              # catal i'yi kim tutuyor (watchdog icin)
meals = [0] * N
last_meal = time.monotonic()     # en son kim olursa olsun yemek yenen an
state_lock = threading.Lock()
stop = threading.Event()


def take(p, f):
    forks[f].acquire()
    holder[f] = p


def drop(p, f):
    holder[f] = None
    forks[f].release()


def philosopher(p, version):
    global last_meal
    left, right = p, (p + 1) % N
    if version == 1:
        first, second = left, right                  # herkes once sol
    else:
        first, second = min(left, right), max(left, right)   # once kucuk numara
    while not stop.is_set():
        time.sleep(0.01)                             # dusunme
        take(p, first)
        time.sleep(0.1)                              # PDF: sol catal, 0.1 s bekle
        take(p, second)
        with state_lock:
            meals[p] += 1
            last_meal = time.monotonic()
        time.sleep(0.01)                             # yeme
        drop(p, second)
        drop(p, first)


def watchdog():
    while not stop.is_set():
        time.sleep(0.2)
        if time.monotonic() - last_meal > 3:
            print("DEADLOCK - nobody ate for 3 s")
            for f in range(N):
                print(f"  fork {f}: held by philosopher {holder[f]}")
            for p in range(N):
                print(f"  philosopher {p}: holds fork {p}, waits for fork {(p + 1) % N}"
                      if holder[p] == p else f"  philosopher {p}: ?")
            print("meals:", meals)
            sys.stdout.flush()
            os._exit(1)                              # thread'ler kilitte, zorla cik


def main():
    version = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 30
    header(read_params()["id"])
    print(f"version={version}")
    threading.Thread(target=watchdog, daemon=True).start()
    ts = [threading.Thread(target=philosopher, args=(p, version), daemon=True) for p in range(N)]
    for t in ts:
        t.start()
    time.sleep(seconds)
    stop.set()
    print(f"NO DEADLOCK in {seconds:.0f} s. meals per philosopher: {meals} total={sum(meals)}")


if __name__ == "__main__":
    main()
