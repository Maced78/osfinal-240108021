# paging.py - Part C2: sayfa degistirme simulatoru (FIFO, LRU, OPT, CLOCK)
# kullanim:  python3 paging.py              F ve F+1 cerceve icin FAULTS satirlari
#            python3 paging.py -v           her adimdan sonra cerceveleri goster (kagitla karsilastir)
#            python3 paging.py --frames 4   savunmada cerceve sayisini degistir
#            python3 paging.py --belady     FIFO icin Belady anomalisi arama
#
# Kurallar (PDF 7-9):
#  - baslangicta tum cerceveler bos, her ilk yukleme = fault, sirayla cerceve 0,1,2,...
#  - OPT: bir sonraki kullanimi en uzak olani at; hic kullanilmayacak birden fazla
#         sayfa varsa en ONCE yukleneni at
#  - CLOCK: el (hand) 0'da baslar. Yuklenen sayfa R=1 alir, el bir ilerler.
#         Hit'te sadece R=1, el oynamaz. Dolu iken fault: el R=1 gosterdikce R=0 yap ve
#         ilerle; ilk R=0 olani degistir, R=1 yap, eli bir ilerlet.
import argparse
import random
from common import header, read_params


def show(step, page, frames, fault, extra=""):
    cells = " ".join(f"{x if x is not None else '-':>2}" for x in frames)
    print(f"  {step:>2}: ref {page}  [{cells}]  {'F' if fault else ' '} {extra}")


def fifo(ref, n, verbose=False):
    frames = [None] * n
    loaded_order = []                    # yuklenme sirasi (en eski basta)
    faults = 0
    for i, pg in enumerate(ref):
        fault = pg not in frames
        if fault:
            faults += 1
            if None in frames:
                slot = frames.index(None)            # bos cerceve, sirayla
            else:
                victim = loaded_order.pop(0)         # en eski yuklenen gider
                slot = frames.index(victim)
            frames[slot] = pg
            loaded_order.append(pg)
        if verbose:
            show(i + 1, pg, frames, fault)
    return faults


def lru(ref, n, verbose=False):
    frames = [None] * n
    last_used = {}                       # sayfa -> en son kullanildigi adim
    faults = 0
    for i, pg in enumerate(ref):
        fault = pg not in frames
        if fault:
            faults += 1
            if None in frames:
                slot = frames.index(None)
            else:
                victim = min((x for x in frames), key=lambda x: last_used[x])
                slot = frames.index(victim)          # en uzun suredir kullanilmayan gider
            frames[slot] = pg
        last_used[pg] = i                # hit'te de guncellenir
        if verbose:
            show(i + 1, pg, frames, fault)
    return faults


def opt(ref, n, verbose=False):
    frames = [None] * n
    load_time = {}                       # sayfa -> cervece yuklendigi adim
    faults = 0
    for i, pg in enumerate(ref):
        fault = pg not in frames
        if fault:
            faults += 1
            if None in frames:
                slot = frames.index(None)
            else:
                def next_use(x):
                    future = ref[i + 1:]
                    return future.index(x) if x in future else float("inf")
                # en uzak gelecek kullanim; esitlik (ikisi de inf) -> once yuklenen
                victim = max(frames, key=lambda x: (next_use(x), -load_time[x]))
                slot = frames.index(victim)
            frames[slot] = pg
            load_time[pg] = i
        if verbose:
            show(i + 1, pg, frames, fault)
    return faults


def clock(ref, n, verbose=False):
    frames = [None] * n
    R = [0] * n
    hand = 0
    faults = 0
    for i, pg in enumerate(ref):
        fault = pg not in frames
        if not fault:
            R[frames.index(pg)] = 1          # hit: sadece R=1, el yerinde kalir
        else:
            faults += 1
            if None in frames:
                slot = frames.index(None)    # bos cerceve (el zaten burada)
            else:
                while R[hand] == 1:          # ikinci sans: R'yi sifirla, ilerle
                    R[hand] = 0
                    hand = (hand + 1) % n
                slot = hand
            frames[slot] = pg
            R[slot] = 1
            hand = (slot + 1) % n            # yuklemeden sonra el bir ilerler
        if verbose:
            rbits = "".join(str(b) for b in R)
            show(i + 1, pg, frames, fault, f"R={rbits} hand={hand}")
    return faults


ALGS = [("FIFO", fifo), ("LRU", lru), ("OPT", opt), ("CLOCK", clock)]


def belady_search(seed=None, pages=5, length=12, tries=200000):
    """Belady anomalisi arama: FIFO(4 cerceve) > FIFO(3 cerceve) olan 12'lik dizi.
    Saf rastgele arama cok yavas (milyonda ~1). Bu yuzden 'tepe tirmanma' (hill climbing):
      skor = (FIFO(4) - FIFO(3), FIFO(4))   fark pozitif olunca bulduk;
      ikinci eleman esitlikte 4 cercevede daha cok fault yapan diziyi tercih ettirir
      (sadece farka bakinca arama duz bir 'ova'da kayboluyor, denedim).
      Rastgele diziyle basla, her adimda tek elemani degistir, skor dusmuyorsa tut;
      500 adimda olmazsa yeni rastgele diziyle bastan."""
    rnd = random.Random(seed)
    score = lambda s: (fifo(s, 4) - fifo(s, 3), fifo(s, 4))
    t = 0
    while t < tries:
        s = [rnd.randrange(pages) for _ in range(length)]
        best = score(s)
        for _ in range(500):
            t += 1
            if best[0] > 0:
                return s, fifo(s, 3), fifo(s, 4), t
            c = list(s)
            c[rnd.randrange(length)] = rnd.randrange(pages)     # tek eleman mutasyonu
            sc = score(c)
            if sc >= best:
                s, best = c, sc
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=None)
    ap.add_argument("--frames", type=int, default=None, help="F'yi degistir")
    ap.add_argument("-v", "--verbose", action="store_true", help="her adimi goster")
    ap.add_argument("--belady", action="store_true", help="Belady arama")
    ap.add_argument("--seed", type=int, default=None, help="arama icin tohum")
    a = ap.parse_args()

    p = read_params(a.params)
    header(p["id"])
    ref = p["ref"]
    F = a.frames if a.frames else p["F"]
    print("ref =", " ".join(map(str, ref)))

    for n in (F, F + 1):
        for name, fn in ALGS:
            if a.verbose:
                print(f"\n-- {name} with {n} frames --")
            c = fn(ref, n, a.verbose)
            print(f"FAULTS {name} F={n} {c}")

    if a.belady:
        r = belady_search(a.seed)
        if r:
            s, f3, f4, t = r
            print(f"\nBELADY string = {' '.join(map(str, s))}  "
                  f"FIFO 3 frames={f3}  4 frames={f4}  (found after {t} tries)")
        else:
            print("BELADY: not found")


if __name__ == "__main__":
    main()
