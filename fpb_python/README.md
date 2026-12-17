# FPB Euclidean: iteratif vs rekursif (Python)

Tugas Besar Analisis Kompleksitas Algoritma 2026/2027.
Rafi Ahmad Muzzaki (103012500280), Muhammad Rafi Hazimulfikri (103012530059)

## Yang perlu dibuka
- `situs/index.html`: website. **Klik dua kali saja**, tanpa server dan tanpa internet.
- `poster/poster_FPB_Euclidean.pptx`: poster A3 landscape. Teks, bentuk, tabel, dan grafik bisa diedit (PowerPoint, Keynote, Google Slides, atau impor ke Canva). Rumus matematika berupa gambar PNG (sumber LaTeX ada di Alt text gambar dan `poster/rumus/`); ubah rumus dengan mengedit `build_poster.py` lalu jalankan ulang.
- `poster/poster_FPB_Euclidean.pdf`: versi cetak.
- `laporan/Laporan_Tugas_Besar_AKA_FPB_Python.docx` (dan `.pdf`): laporan lengkap.

## Isi folder
| Berkas | Fungsi |
|---|---|
| `fpb.py` | Dua algoritma Euclidean (`fpb_iteratif`, `fpb_rekursif`) dalam satu berkas, plus `main()` berupa menu: hitung FPB, studi kasus, benchmark. Jalankan `python fpb.py` atau `python fpb.py 130 105` |
| `pasangan.py` | Pembentuk pasangan (a, b): best (2n, n), worst (Fibonacci berurutan), average (acak, seed tetap) |
| `benchmark.py` | Benchmark: pasangan identik untuk kedua algoritma, warm-up, 15 batch selang-seling, median |
| `dataset.py` | Studi kasus Amazon Delivery: interval tiap Area, lalu FPB-nya |
| `build_website.py` | Menyisipkan hasil Python ke `situs/template.html` menjadi `situs/index.html` |
| `build_poster.py` | Membuat poster `.pptx` dari hasil yang sama |
| `build_figures.py` | Grafik (matplotlib) dan screenshot website (playwright, opsional) untuk laporan |
| `build_report.py` | Membuat laporan `.docx` dari hasil yang sama (`pip install python-docx`, grafik dari `figures/`) |
| `hasil/` | Hasil benchmark dan dataset (CSV dan JSON) |

## Menjalankan ulang (Python 3.9+)
```
python benchmark.py                 # semua kasus, ukuran bawaan (sekitar 1-2 menit)
python benchmark.py 100 5000        # ukuran n sendiri
python benchmark.py --pair 48 18    # satu pasangan (a, b) manual
python dataset.py
python build_website.py             # perbarui situs/index.html
pip install python-pptx             # hanya untuk poster
python build_poster.py
python build_figures.py             # grafik laporan
python build_report.py              # laporan .docx (pip install python-docx)
```
`benchmark`, `dataset`, dan `build_website` hanya memakai pustaka standar Python.

## Catatan
- Tombol "Ukur di browser" pada website memakai port JavaScript dari kedua algoritma, karena browser tidak bisa menjalankan Python tanpa server. Angka pada "Hasil Python" berasal dari `benchmark.py`.
- Angka waktu diukur pada mesin tempat `benchmark.py` dijalankan. Jalankan ulang di laptopmu sebelum mengumpulkan, lalu `build_website.py` dan `build_poster.py`.
