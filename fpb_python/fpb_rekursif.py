"""FPB (Euclidean) REKURSIF.  Operasi dasar: modulo (a % b).  Waktu O(log(min(a,b))), ruang O(log(min(a,b))) call stack."""

jumlah_modulo = 0      # penghitung operasi dasar (modulo)
catat_langkah = False  # True -> simpan tiap langkah modulo ke daftar langkah
langkah = []


# Basis    : b == 0  -> FPB = a
# Rekurens : FPB(a, b) = FPB(b, a mod b)
def fpb(a, b):
    global jumlah_modulo
    if b == 0:
        return a
    else: 
        jumlah_modulo += 1

        if catat_langkah:
            langkah.append((a, b, a % b))
        return fpb(b, a % b)
