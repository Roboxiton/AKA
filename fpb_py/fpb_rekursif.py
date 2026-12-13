"""FPB (Euclidean) REKURSIF - O(log(min(a,b))). Basis: b == 0. Rekurens: FPB(a,b) = FPB(b, a mod b)."""
import csv, math, os, sys, time

jumlah_modulo = 0
cetak_langkah = False
PHI = 1.6180339887


def fpb(a, b):
    global jumlah_modulo
    if b == 0:                      # basis
        return a
    jumlah_modulo += 1
    if cetak_langkah:
        print(f"   {a} % {b} = {a % b}")
    return fpb(b, a % b)            # rekurens


def fpb_daftar(v, i=0):
    global jumlah_modulo
    if i + 1 == len(v):             # basis: tinggal satu angka
        return v[i]
    sisa = fpb_daftar(v, i + 1)
    jumlah_modulo = 0
    hasil = fpb(v[i], sisa)
    print(f"FPB({v[i]}, {sisa}) = {hasil}  -> modulo {jumlah_modulo} kali")
    return hasil


def baca_interval(path):
    total, jumlah = {}, {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                area, t = row["Area"].strip(), float(row["Delivery_Time"])
            except (KeyError, ValueError):
                continue
            total[area] = total.get(area, 0.0) + t
            jumlah[area] = jumlah.get(area, 0) + 1
    # interval = rata-rata dibulatkan ke kelipatan 5 (half-up, sama dengan llround di C++)
    return {a: (total[a] / jumlah[a], int(math.floor(total[a] / jumlah[a] / 5 + 0.5)) * 5) for a in sorted(total)}


def bagian_dataset(path="data/amazon_delivery.csv"):
    global jumlah_modulo
    if not os.path.exists(path):
        print("File amazon_delivery.csv tidak ditemukan (bagian 1 dilewati)"); return
    iv = baca_interval(path)
    print(f"{'Rute (Area)':<15}{'Rata-rata':<11}Interval")
    for a, (r, i) in iv.items():
        print(f"{a:<15}{r:<11.2f}{i} menit")
    print("\nFPB semua rute (rekursif, dari kanan ke kiri):")
    jumlah_modulo = 0
    g = fpb_daftar([i for _, i in iv.values()])
    print(f"FPB semua interval = {g} menit")


def bagian_input_size(ns=None):
    global jumlah_modulo, cetak_langkah
    ns = ns or [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 10**6, 10**9]
    print("\nKasus terbaik  : a = 2n, b = n\nKasus terburuk : a mendekati n * 1.618, b = n\nBatas teori    : ceil(log_phi(n)) + 2\n")
    print(f"{'n':<14}{'Terbaik':<10}{'Terburuk':<10}{'Batas teori':<14}Waktu terburuk (ns)")
    print("-" * 62)
    for n in ns:
        a_baik, a_buruk = 2 * n, int(math.floor(n * PHI + 0.5))
        jumlah_modulo = 0; fpb(a_baik, n); mb = jumlah_modulo
        jumlah_modulo = 0; fpb(a_buruk, n); mk = jumlah_modulo
        batas = math.ceil(math.log(n) / math.log(PHI)) + 2
        ULANG = 200000
        t0 = time.perf_counter_ns()
        for _ in range(ULANG): fpb(a_buruk, n)
        waktu = (time.perf_counter_ns() - t0) / ULANG
        print(f"{n:<14}{mb:<10}{mk:<10}{batas:<14}{waktu:.2f}")
    kecil = min([x for x in ns if x >= 10] or [ns[0]])
    a, b = int(math.floor(kecil * PHI + 0.5)), kecil
    print(f"\n=== BAGIAN 3: Langkah hitung tangan ===\nn = {kecil} -> FPB({a}, {b})")
    cetak_langkah = True; jumlah_modulo = 0
    g = fpb(a, b); cetak_langkah = False
    print(f"   % terakhir menghasilkan 0 -> FPB = {g}")
    print(f"   Jumlah modulo = {jumlah_modulo}, jumlah pemanggilan fungsi = {jumlah_modulo + 1}")


if __name__ == "__main__":
    print("=== BAGIAN 1: Interval pengiriman dari dataset ===")
    bagian_dataset()
    print("\n=== BAGIAN 2: Analisis O(log(min(a,b))) dengan input size ===")
    bagian_input_size([int(x) for x in sys.argv[1:]] or None)
