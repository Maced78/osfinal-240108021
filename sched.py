# sched.py - Part B2: CPU zamanlama simulatoru
# kullanim:  python3 sched.py            (params.txt'deki isler ve Q)
#            python3 sched.py --q 3       (savunmada Q degistirmek icin)
#            python3 sched.py --all       (dort varyantin hepsini de calistir)
#
# Kurallar (PDF "Exact rules" 1-6):
#  - zaman 0'dan baslar, tam sayi birimler, context switch = 0
#  - beraberlik: once erken gelis (arrival), sonra kucuk is numarasi (P2 < P5)
#  - preemptive algoritmalar her birimde yeniden karar verir; esitse calisan devam eder
#  - Waiting = TAT - burst, TAT = completion - arrival, Response = ilk CPU - arrival
import argparse
from fractions import Fraction
from common import header, read_params


def num(name):
    """'P5' -> 5 (beraberlikte kucuk numara once)."""
    return int(name[1:])


def tie(job):
    """Beraberlik anahtari: (arrival, is numarasi)."""
    return (job["arr"], num(job["name"]))


def make_jobs(raw):
    return [{"name": n, "arr": a, "burst": b, "prio": p} for (n, a, b, p) in raw]


def add_slice(gantt, name, start, end):
    """Gantt listesine dilim ekler; ayni is art arda calistiysa birlestirir."""
    if gantt and gantt[-1][0] == name and gantt[-1][2] == start:
        gantt[-1] = (name, gantt[-1][1], end)
    else:
        gantt.append((name, start, end))


# ---------------------------------------------------------------- FCFS
def fcfs(jobs):
    gantt, t = [], 0
    for j in sorted(jobs, key=tie):          # gelis sirasina gore
        if t < j["arr"]:                     # hazir is yoksa CPU bos (IDLE)
            add_slice(gantt, "IDLE", t, j["arr"])
            t = j["arr"]
        add_slice(gantt, j["name"], t, t + j["burst"])
        t += j["burst"]
    return gantt


# ---------------------------------------------------------------- non-preemptive genel
def nonpreemptive(jobs, key):
    """SJF, PRIO-NP ve HRRN icin ortak iskelet: is bitince 'key' ile en iyisini sec.
    key(job, t) kucuk olan once secilir."""
    gantt, t = [], 0
    left = list(jobs)
    while left:
        ready = [j for j in left if j["arr"] <= t]
        if not ready:                                   # kimse gelmemis -> IDLE
            nxt = min(j["arr"] for j in left)
            add_slice(gantt, "IDLE", t, nxt)
            t = nxt
            continue
        j = min(ready, key=lambda x: (key(x, t), tie(x)))
        add_slice(gantt, j["name"], t, t + j["burst"])  # sonuna kadar calisir
        t += j["burst"]
        left.remove(j)
    return gantt


def sjf(jobs):
    return nonpreemptive(jobs, lambda j, t: j["burst"])          # en kisa burst


def prio_np(jobs):
    return nonpreemptive(jobs, lambda j, t: j["prio"])           # kucuk sayi = yuksek oncelik


def hrrn(jobs):
    # response ratio = (bekleme + burst) / burst ; EN BUYUK secilir, o yuzden eksi isaret.
    # Fraction ile tam kesir: 0.1+0.2 gibi ondalik hatasi olmasin.
    return nonpreemptive(jobs, lambda j, t: -Fraction(t - j["arr"] + j["burst"], j["burst"]))


# ---------------------------------------------------------------- preemptive genel
def preemptive(jobs, key):
    """SRTF ve PRIO-P: her zaman biriminde yeniden karar.
    Calisan isle ayni derecede iyi bir is varsa calisan devam eder (kural 4)."""
    rem = {j["name"]: j["burst"] for j in jobs}         # kalan sure
    gantt, t, running = [], 0, None
    while any(rem.values()):
        ready = [j for j in jobs if j["arr"] <= t and rem[j["name"]] > 0]
        if not ready:
            add_slice(gantt, "IDLE", t, t + 1)
            t += 1
            running = None
            continue
        best = min(ready, key=lambda x: (key(x, rem), tie(x)))
        if running is not None and rem[running["name"]] > 0 \
                and key(running, rem) == key(best, rem):
            best = running                              # esitlikte calisan CPU'yu tutar
        add_slice(gantt, best["name"], t, t + 1)
        rem[best["name"]] -= 1
        t += 1
        running = best
    return gantt


def srtf(jobs):
    return preemptive(jobs, lambda j, rem: rem[j["name"]])      # en az kalan sure


def prio_p(jobs):
    return preemptive(jobs, lambda j, rem: j["prio"])


# ---------------------------------------------------------------- Round Robin
def rr(jobs, q):
    rem = {j["name"]: j["burst"] for j in jobs}
    order = sorted(jobs, key=tie)          # henuz kuyruga girmemis isler, gelis sirasiyla
    queue, gantt, t = [], [], 0

    def admit(upto):
        """gelis zamani <= upto olan isleri kuyrugun SONUNA ekle (FIFO)."""
        while order and order[0]["arr"] <= upto:
            queue.append(order.pop(0))

    admit(0)
    while queue or order:
        if not queue:                       # kuyruk bos -> bir sonraki gelise kadar IDLE
            add_slice(gantt, "IDLE", t, order[0]["arr"])
            t = order[0]["arr"]
            admit(t)
            continue
        j = queue.pop(0)
        run = min(q, rem[j["name"]])        # erken biten is CPU'yu hemen birakir
        add_slice(gantt, j["name"], t, t + run)
        t += run
        rem[j["name"]] -= run
        admit(t)                            # kural 3: once t'ye kadar gelenler...
        if rem[j["name"]] > 0:
            queue.append(j)                 # ...sonra kuantumunu bitiren is sona
    return gantt


# ---------------------------------------------------------------- metrikler
def metrics(jobs, gantt):
    res = {}
    for j in jobs:
        slices = [s for s in gantt if s[0] == j["name"]]
        first, comp = slices[0][1], slices[-1][2]
        tat = comp - j["arr"]
        res[j["name"]] = {"C": comp, "TAT": tat, "W": tat - j["burst"],
                          "R": first - j["arr"]}
    return res


def gantt_text(gantt):
    return "".join(f"|{n} {a}-{b} " for (n, a, b) in gantt) + "|"


def report(alg, jobs, gantt):
    m = metrics(jobs, gantt)
    print(f"\n== {alg} ==")
    print(gantt_text(gantt))
    print(f"{'job':4} {'arr':>3} {'bur':>3} {'pri':>3} {'C':>4} {'TAT':>4} {'W':>4} {'R':>4}")
    for j in sorted(jobs, key=lambda x: num(x["name"])):
        r = m[j["name"]]
        print(f"{j['name']:4} {j['arr']:>3} {j['burst']:>3} {j['prio']:>3} "
              f"{r['C']:>4} {r['TAT']:>4} {r['W']:>4} {r['R']:>4}")
    n = len(jobs)
    aw = sum(r["W"] for r in m.values()) / n
    at = sum(r["TAT"] for r in m.values()) / n
    ar = sum(r["R"] for r in m.values()) / n
    print(f"AVG {alg} W={aw:.2f} TAT={at:.2f} R={ar:.2f}")


VARIANTS = {1: ("SRTF", srtf), 2: ("PRIO-P", prio_p),
            3: ("PRIO-NP", prio_np), 4: ("HRRN", hrrn)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=None, help="baska bir params dosyasi")
    ap.add_argument("--q", type=int, default=None, help="RR kuantumunu degistir")
    ap.add_argument("--v", type=int, default=None, help="varyanti degistir (1-4)")
    ap.add_argument("--all", action="store_true", help="dort varyantin hepsi")
    a = ap.parse_args()

    p = read_params(a.params)
    header(p["id"])
    jobs = make_jobs(p["jobs"])
    q = a.q if a.q else p["Q"]
    v = a.v if a.v else p["V"]
    print(f"Q={q} V={v}")

    report("FCFS", jobs, fcfs(jobs))
    report("SJF", jobs, sjf(jobs))
    report("RR", jobs, rr(jobs, q))
    for k in ([1, 2, 3, 4] if a.all else [v]):
        name, fn = VARIANTS[k]
        report(name, jobs, fn(jobs))


if __name__ == "__main__":
    main()
