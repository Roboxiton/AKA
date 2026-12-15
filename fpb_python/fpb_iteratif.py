"""FPB (Euclidean) ITERATIF.  Operasi dasar: modulo (a % b).  Waktu O(log(min(a,b))), ruang O(1)."""

jumlah_modulo = 0      # penghitung operasi dasar (modulo)
catat_langkah = False  # True -> simpan tiap langkah modulo ke daftar langkah
langkah = []


def fpb(a, b):
    global jumlah_modulo
    while b != 0:
        jumlah_modulo += 1

        if catat_langkah:
            langkah.append((a, b, a % b))

        sisa = a % b
        a = b
        b = sisa

    return a
