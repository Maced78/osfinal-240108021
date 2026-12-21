# disk.py - Part E1: disk zamanlama simulatoru (FCFS, SSTF, SCAN, C-LOOK)
# kullanim:  python3 disk.py               (params.txt'deki head ve istekler)
#            python3 disk.py --head 100    (savunmada head degistirmek icin)
#
# Kurallar (PDF 10-11), silindirler 0..199:
#  - SSTF: esitlikte KUCUK silindire git
#  - SCAN: once 199'a dogru, 199'a KADAR git, sonra don ve en dusuk istege kadar in
#  - C-LOOK: yukari dogru en yuksek istege kadar, sonra en dusuk bekleyen istege
#            atla (atlama mesafesi de sayilir) ve yukari devam et
#  - head ile ayni silindirdeki istek hemen, 0 hareketle servis edilir
import argparse
from common import header, read_params

MAX_CYL = 199


def total(head, path):
    """path: kafanin sirayla gittigi silindirler. Toplam hareket = mesafelerin toplami."""
    s, pos = 0, head
    for c in path:
        s += abs(c - pos)
        pos = c
    return s


def fcfs(head, req):
    return list(req), list(req)                 # (servis sirasi, kafa yolu)


def sstf(head, req):
    left, order, pos = list(req), [], head
    while left:
        nxt = min(left, key=lambda c: (abs(c - pos), c))   # esitlikte kucuk silindir
        order.append(nxt)
        left.remove(nxt)
        pos = nxt
    return order, order


def scan(head, req):
    up = sorted(c for c in req if c >= head)            # yukari giderken servis
    down = sorted((c for c in req if c < head), reverse=True)
    path = up + [MAX_CYL] + down                        # 199'a kadar git (kural), sonra in
    # not: 199 bir istek degil, sadece kafanin dondugu nokta
    return up + down, path


def clook(head, req):
    up = sorted(c for c in req if c >= head)
    low = sorted(c for c in req if c < head)            # atladiktan sonra yine yukari
    order = up + low
    return order, order                                 # atlama hareketi toplama dahil


ALGS = [("FCFS", fcfs), ("SSTF", sstf), ("SCAN", scan), ("CLOOK", clook)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=None)
    ap.add_argument("--head", type=int, default=None)
    a = ap.parse_args()

    p = read_params(a.params)
    header(p["id"])
    head = a.head if a.head is not None else p["HEAD"]
    req = p["disk"]
    print(f"head={head} requests={' '.join(map(str, req))}")
    for name, fn in ALGS:
        order, path = fn(head, req)
        print(f"{name:5} order: {head} -> " + " -> ".join(map(str, path)))
        print(f"TOTAL {name} {total(head, path)}")


if __name__ == "__main__":
    main()
