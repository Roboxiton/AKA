"""Benchmark FPB iteratif vs rekursif (Python). Pasangan input identik untuk kedua algoritma.
Pakai:  python bench.py            -> hasil/hasil_python.csv + hasil/hasil_python.json
        python bench.py 100 1000   -> ukuran n tertentu"""
import csv, gc, json, platform, random, statistics, sys, time
import fpb_iteratif as it, fpb_rekursif as rk

NS = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 10**6, 10**9]


def hitung_modulo(mod, a, b):
    mod.jumlah_modulo = 0
    g = mod.fpb(a, b)
    return g, mod.jumlah_modulo


def pasangan_worst(n):                 # pasangan Fibonacci berurutan terbesar dengan b <= n
    p, q = 1, 1
    while p + q <= n:
        p, q = q, p + q
    return (1, 1) if n == 1 else (p + q, q)


def pasangan_average(n):               # 101 pasangan acak a in [n+1, 2n-1], ambil modulo median
    if n < 3: return 2 * n, n
    rng = random.Random(12345 + n)
    v = sorted((hitung_modulo(it, x, n)[1], x) for x in (n + 1 + rng.randrange(n - 1) for _ in range(101)))
    return v[50][1], n


def median_ns(f, a, b, warm=3000, batch=20000, kali=7):
    for _ in range(warm): f(a, b)
    t = []
    for _ in range(kali):
        s = time.perf_counter_ns()
        for _ in range(batch): f(a, b)
        t.append((time.perf_counter_ns() - s) / batch)
    return statistics.median(t)


def main(ns):
    gc.disable()
    rows = []
    for n in ns:
        for kasus, (a, b) in (("best", (2 * n, n)), ("average", pasangan_average(n)), ("worst", pasangan_worst(n))):
            g1, m1 = hitung_modulo(it, a, b); g2, m2 = hitung_modulo(rk, a, b)
            rows.append(dict(kasus=kasus, n=n, a=a, b=b, fpb=g1, modulo_iteratif=m1, modulo_rekursif=m2,
                             waktu_iteratif_ns=round(median_ns(it.fpb, a, b), 1),
                             waktu_rekursif_ns=round(median_ns(rk.fpb, a, b), 1),
                             hasil_sama="ya" if g1 == g2 else "TIDAK"))
            print(rows[-1], flush=True)
    import os; os.makedirs("hasil", exist_ok=True)
    with open("hasil/hasil_python.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    env = dict(python=platform.python_version(), impl=platform.python_implementation(), mesin=platform.machine())
    json.dump(dict(env=env, rows=rows), open("hasil/hasil_python.json", "w"))


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or NS)
