"""FPB (Euclidean) ITERATIF dan REKURSIF dalam satu berkas.

Operasi dasar : modulo (a % b)
Waktu         : O(log(min(a, b))) untuk keduanya
Ruang         : iteratif O(1); rekursif O(log(min(a, b))) untuk call stack

Pemakaian:
    python fpb.py             # menu interaktif
    python fpb.py 130 105     # langsung hitung FPB(130, 105) dengan kedua algoritma
"""
import sys

jumlah_modulo = 0  # penghitung operasi dasar (modulo); direset sebelum tiap pemanggilan


# ===================== ALGORITMA =====================
def fpb_iteratif(a, b):
    global jumlah_modulo
    while b != 0:
        jumlah_modulo += 1
        sisa = a % b
        a = b
        b = sisa
    return a


def fpb_rekursif(a, b):
    global jumlah_modulo
    if b == 0:                      # basis
        return a
    else:
        jumlah_modulo += 1
        return fpb_rekursif(b, a % b)   # rekurens


# ===================== PEMBANTU (bukan bagian algoritma) =====================
def jejak(a, b):
    """Daftar langkah (a, b, a mod b) untuk ditampilkan."""
    hasil = []
    while b != 0:
        hasil.append((a, b, a % b))
        a, b = b, a % b
    return hasil


def hitung(a, b):
    """Jalankan kedua algoritma pada pasangan (a, b) yang SAMA; kembalikan hasil dan jumlah modulonya."""
    global jumlah_modulo
    jumlah_modulo = 0
    g1 = fpb_iteratif(a, b)
    m1 = jumlah_modulo
    jumlah_modulo = 0
    g2 = fpb_rekursif(a, b)
    m2 = jumlah_modulo
    return g1, m1, g2, m2


def tampilkan(a, b):
    g1, m1, g2, m2 = hitung(a, b)
    langkah = jejak(a, b)
    print(f"\nFPB({a}, {b})")
    print(f"  Iteratif : FPB = {g1}, modulo = {m1}, iterasi = {m1}")
    print(f"  Rekursif : FPB = {g2}, modulo = {m2}, pemanggilan fungsi = {m2 + 1}")
    print("  Hasil kedua algoritma", "SAMA" if (g1, m1) == (g2, m2) else "BERBEDA")
    print("\nLangkah iteratif:")
    for i, (x, y, r) in enumerate(langkah, 1):
        print(f"  iterasi {i}: {x} % {y} = {r}   ->  a = {y}, b = {r}")
    print("\nJejak rekursif:")
    for i, (x, y, _) in enumerate(langkah):
        print(" " * i + f"fpb_rekursif({x}, {y})")
    print(" " * len(langkah) + f"fpb_rekursif({langkah[-1][1] if langkah else a}, 0)  basis, kembalikan {g2}")


def baca_bilangan(pesan):
    while True:
        teks = input(pesan).strip()
        if teks.isdigit() and int(teks) >= 1:
            return int(teks)
        print("  Masukkan bilangan bulat positif (1, 2, 3, ...).")


# ===================== MAIN =====================
def main():
    if len(sys.argv) == 3:
        try:
            a, b = int(sys.argv[1]), int(sys.argv[2])
            if a < 1 or b < 1:
                raise ValueError
        except ValueError:
            sys.exit("a dan b harus bilangan bulat positif. Contoh: python fpb.py 130 105")
        tampilkan(a, b)
        return

    print("FPB Euclidean: iteratif vs rekursif")
    while True:
        print("\n1. Hitung FPB dari dua bilangan (iteratif dan rekursif)")
        print("2. Studi kasus Amazon Delivery (interval pengiriman, FPB semua rute)")
        print("3. Benchmark running time (hasil disimpan ke hasil/)")
        print("0. Keluar")
        try:
            pilihan = input("Pilih menu: ").strip()
            if pilihan == "1":
                tampilkan(baca_bilangan("a = "), baca_bilangan("b = "))
            elif pilihan == "2":
                import dataset
                d = dataset.analisis(dataset.os.path.join(dataset.BASE, "data", "amazon_delivery.csv"))
                print(f"\n{'Area':<14}{'Data':>8}{'Rata-rata':>11}{'Interval':>10}")
                for r in d["rute"]:
                    print(f"{r['area']:<14}{r['jumlah']:>8}{r['rata']:>11.2f}{r['interval']:>10}")
                for c in d["rantai"]:
                    print(f"FPB({c['a']}, {c['b']}) = {c['hasil']}  ({c['modulo']} modulo)")
                print(f"FPB semua interval = {d['fpb']} menit")
            elif pilihan == "3":
                teks = input("Ukuran n dipisah spasi (kosong = ukuran bawaan 1 sampai 1.000.000.000): ").split()
                if input("Hasil lama di hasil/hasil_python.* akan ditimpa. Lanjut? (y/n): ").strip().lower() == "y":
                    import benchmark
                    benchmark.main([str(int(x)) for x in teks])
            elif pilihan == "0":
                break
            else:
                print("Pilihan tidak dikenal.")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        except ValueError:
            print("  Masukan tidak valid.")


if __name__ == "__main__":
    main()
