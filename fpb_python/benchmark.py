"""Benchmark FPB iteratif vs rekursif.  Pasangan (a, b) IDENTIK untuk kedua algoritma.
Pemakaian:
    python benchmark.py                 # ukuran bawaan, semua kasus
    python benchmark.py 100 5000        # ukuran n sendiri
    python benchmark.py --pair 48 18    # satu pasangan (a, b) manual
Hasil: hasil/hasil_python.csv dan hasil/hasil_python.json"""
import csv, gc, json, os, platform, statistics, sys, time

import fpb_iteratif as it
import fpb_rekursif as rek
import pasangan

UKURAN = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 1000000, 1000000000]
WARMUP, ULANG, BATCH = 3000, 10000, 15
HASIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hasil")


def hitung(modul, a, b):
    modul.jumlah_modulo = 0
    g = modul.fpb(a, b)
    return g, modul.jumlah_modulo


def waktu_ns(f1, f2, a, b):
    """Median dari BATCH pengulangan per algoritma; batch kedua algoritma DISELANG-SELING
    agar terkena kondisi CPU yang sama. Hasil = ns per pemanggilan (overhead loop sama untuk keduanya)."""
    for _ in range(WARMUP):
        f1(a, b); f2(a, b)
    u1, u2 = [], []
    for _ in range(BATCH):
        for f, u in ((f1, u1), (f2, u2)):
            t0 = time.perf_counter_ns()
            for _ in range(ULANG):
                f(a, b)
            u.append((time.perf_counter_ns() - t0) / ULANG)
    return statistics.median(u1), statistics.median(u2)


def uji(kasus, n, a, b):
    g1, m1 = hitung(it, a, b)
    g2, m2 = hitung(rek, a, b)
    assert g1 == g2 and m1 == m2, f"hasil berbeda pada a={a}, b={b}"
    t1, t2 = waktu_ns(it.fpb, rek.fpb, a, b)
    return {"kasus": kasus, "n": n, "a": a, "b": b, "fpb": g1,
            "modulo_iteratif": m1, "modulo_rekursif": m2,
            "waktu_iteratif_ns": round(t1, 2), "waktu_rekursif_ns": round(t2, 2), "hasil_sama": g1 == g2}


def main(argv):
    gc.disable()
    baris = []
    if argv[:1] == ["--pair"]:
        a, b = int(argv[1]), int(argv[2])
        baris.append(uji("manual", min(a, b), a, b))
    else:
        ukuran = [int(x) for x in argv] or UKURAN
        for n in ukuran:
            for kasus, bentuk in pasangan.KASUS.items():
                a, b = bentuk(n)
                baris.append(uji(kasus, n, a, b))
                print(f"{kasus:8s} n={n:<12d} modulo={baris[-1]['modulo_iteratif']:<3d} "
                      f"it={baris[-1]['waktu_iteratif_ns']:>9.1f} ns  rek={baris[-1]['waktu_rekursif_ns']:>9.1f} ns", flush=True)
    os.makedirs(HASIL, exist_ok=True)
    meta = {"python": platform.python_version(), "implementasi": platform.python_implementation(),
            "mesin": platform.machine(), "sistem": platform.system(),
            "warmup": WARMUP, "ulang": ULANG, "batch": BATCH}
    with open(os.path.join(HASIL, "hasil_python.json"), "w") as f:
        json.dump({"meta": meta, "baris": baris}, f, indent=1)
    with open(os.path.join(HASIL, "hasil_python.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
        w.writeheader(); w.writerows(baris)


if __name__ == "__main__":
    main(sys.argv[1:])
