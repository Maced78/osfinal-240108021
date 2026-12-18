# common.py - butun programlarin ortak kullandigi iki fonksiyon:
#   header()       -> zorunlu ilk satiri basar: ID=... HOST=... TIME=...
#   read_params()  -> params.txt dosyasini okuyup bir sozluk (dict) dondurur
import os
import socket
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))   # bu dosyanin bulundugu klasor


def read_params(path=None):
    """params.txt'yi satir satir okur. Sayilari kodun icine yazmiyoruz (kural)."""
    if path is None:
        path = os.path.join(HERE, "params.txt")
    p = {"jobs": []}
    in_jobs = False                       # "Jobs" basligindan sonraki satirlar is listesi
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            if s.startswith("Jobs"):
                in_jobs = True
                continue
            if in_jobs and s.startswith("P") and ":" not in s:
                name, arr, burst, prio = s.split()          # ornek: P1 0 2 4
                p["jobs"].append((name, int(arr), int(burst), int(prio)))
                continue
            in_jobs = False
            key, _, val = s.partition(":")                  # "Frames F : 5" -> ("Frames F ", "5")
            key, val = key.strip(), val.strip()
            if key == "Student ID":
                p["id"] = val
            elif key == "Variant V":
                p["V"] = int(val.split()[0])                # "1 -> SRTF" -> 1
            elif key == "RR quantum Q":
                p["Q"] = int(val)
            elif key == "Frames F":
                p["F"] = int(val)
            elif key == "Reference str":
                p["ref"] = [int(x) for x in val.split()]
            elif key == "Buffer slots":
                # "5  producers: 2  consumers: 2  items K: 3600"
                parts = val.replace(":", " ").split()
                p["BUF"] = int(parts[0])
                p["PROD"] = int(parts[parts.index("producers") + 1])
                p["CONS"] = int(parts[parts.index("consumers") + 1])
                p["K"] = int(parts[parts.index("K") + 1])
            elif key == "File size":
                p["S"] = int(val.split()[0])                # "64 MB" -> 64
            elif key == "Disk head":
                p["HEAD"] = int(val.split()[0])
            elif key == "Disk requests":
                p["disk"] = [int(x) for x in val.split()]
    return p


def header(sid=None):
    """Her programin ilk satiri. HOST = socket.gethostname() ile bilgisayar adi."""
    if sid is None:
        sid = read_params()["id"]
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"ID={sid} HOST={socket.gethostname()} TIME={now}", flush=True)
