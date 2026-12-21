# fileio.py - Part E2: dosya I/O ve page cache olcumu (her test 3 kez, medyan)
# kullanim:  python3 fileio.py
#   1) S MB yaz, blok 4 KB / 64 KB / 1 MB, fsync YOK
#   2) ayni uc test, sonda tek os.fsync
#   3) sadece 2 MB, 4 KB blok, HER bloktan sonra os.fsync
#   4) S MB dosyayi art arda iki kez oku
# Not: okuma testinden once posix_fadvise(DONTNEED) ile dosyayi page cache'ten atmaya
# calisiyoruz; boylece 1. okuma diskten (soguk), 2. okuma RAM'den (sicak) gelir.
import os
import time
import statistics
from common import header, read_params

FN = "fileio_test.bin"
KB, MB = 1024, 1024 * 1024


def write_file(size, block, fsync_end=False, fsync_each=False):
    data = b"\xab" * block
    t0 = time.perf_counter()
    fd = os.open(FN, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    for _ in range(size // block):
        os.write(fd, data)
        if fsync_each:
            os.fsync(fd)             # her blogu diske kadar zorla
    if fsync_end:
        os.fsync(fd)                 # page cache'teki kirli sayfalari diske yaz, bekle
    os.close(fd)
    return size / MB / (time.perf_counter() - t0)


def drop_cache():
    fd = os.open(FN, os.O_RDONLY)
    os.fsync(fd)
    if hasattr(os, "posix_fadvise"):
        os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)   # "bu sayfalari cache'ten at"
    os.close(fd)


def read_file(block=1 * MB):
    size = os.path.getsize(FN)
    t0 = time.perf_counter()
    fd = os.open(FN, os.O_RDONLY)
    while os.read(fd, block):
        pass
    os.close(fd)
    return size / MB / (time.perf_counter() - t0)


def med(fn, n=3):
    vals = [fn() for _ in range(n)]
    return statistics.median(vals), vals


def main():
    p = read_params()
    header(p["id"])
    S = p["S"] * MB
    rows = []
    for name, blk in (("4 KB", 4 * KB), ("64 KB", 64 * KB), ("1 MB", MB)):
        rows.append((f"write {p['S']} MB, block {name}, no fsync",
                     *med(lambda: write_file(S, blk))))
    for name, blk in (("4 KB", 4 * KB), ("64 KB", 64 * KB), ("1 MB", MB)):
        rows.append((f"write {p['S']} MB, block {name}, fsync at end",
                     *med(lambda: write_file(S, blk, fsync_end=True))))
    rows.append(("write 2 MB, block 4 KB, fsync every block",
                 *med(lambda: write_file(2 * MB, 4 * KB, fsync_each=True))))
    write_file(S, MB, fsync_end=True)
    r1, r2 = [], []
    for _ in range(3):
        drop_cache()
        r1.append(read_file())       # 1. okuma (soguk cache)
        r2.append(read_file())       # 2. okuma hemen ardindan (sicak cache)
    rows.append(("read 1st (after cache drop)", statistics.median(r1), r1))
    rows.append(("read 2nd (right after 1st)", statistics.median(r2), r2))
    os.remove(FN)                    # test dosyasini sil (kural)

    print(f"{'test':45} {'median MB/s':>12}   runs")
    for name, m, vals in rows:
        print(f"{name:45} {m:>12.1f}   " + " ".join(f"{v:.1f}" for v in vals))


if __name__ == "__main__":
    main()
