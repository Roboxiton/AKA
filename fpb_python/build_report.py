"""Membuat laporan/Laporan_Tugas_Besar_AKA_FPB_Python.docx dari hasil/hasil_python.json dan hasil/dataset.json.
Perlu: pip install python-docx"""
import json, os, statistics
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

B = os.path.dirname(os.path.abspath(__file__))
H = json.load(open(os.path.join(B, "hasil", "hasil_python.json")))
DS = json.load(open(os.path.join(B, "hasil", "dataset.json")))
rows, meta = H["baris"], H["meta"]
nf = lambda v: f"{int(v):,}".replace(",", ".")
f2 = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
d1 = lambda v: f"{v:.2f}".replace(".", ",")
get = lambda k, n: next(r for r in rows if r["kasus"] == k and r["n"] == n)

# ---------- statistik dari data ----------
sama = all(r["hasil_sama"] and r["modulo_iteratif"] == r["modulo_rekursif"] for r in rows)
cepat = sum(r["waktu_iteratif_ns"] < r["waktu_rekursif_ns"] for r in rows)
rasio = [r["waktu_rekursif_ns"] / r["waktu_iteratif_ns"] for r in rows]
rk = lambda k: [r["waktu_rekursif_ns"] / r["waktu_iteratif_ns"] for r in rows if r["kasus"] == k]
w1, w9 = get("worst", 1), get("worst", 10**9)
a9 = get("average", 10**9)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.54); sec.top_margin = sec.bottom_margin = Cm(2.54)
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.25
for nm, sz in (("Heading 1", 15), ("Heading 2", 13)):
    h = doc.styles[nm]; h.font.name = "Times New Roman"; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman"); h.element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman"); h.element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    h.paragraph_format.space_before = Pt(14 if nm == "Heading 1" else 10); h.paragraph_format.space_after = Pt(6); h.paragraph_format.keep_with_next = True

# nomor halaman
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if t: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
    else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
    r._r.append(e)


def para(t="", bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, after=None, before=None):
    p = doc.add_paragraph(); p.alignment = align
    if t:
        r = p.add_run(t); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if before is not None: p.paragraph_format.space_before = Pt(before)
    return p


def bullet(t, lead=None):
    p = doc.add_paragraph(style="List Bullet"); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if lead: p.add_run(lead + " ").bold = True
    p.add_run(t); return p


def caption(t): return para(t, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=10, after=10)


def shade(cell, hexcol):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tcPr.append(sh)


def table(head, data, widths_cm, size=10, left=(), hdr="F5D300"):
    t = doc.add_table(rows=1 + len(data), cols=len(head)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for j, wcm in enumerate(widths_cm): t.columns[j].width = Cm(wcm)
    for i, row in enumerate([head] + data):
        tr = t.rows[i]
        trPr = tr._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        if i == 0: th = OxmlElement("w:tblHeader"); trPr.append(th)
        for j, v in enumerate(row):
            c = tr.cells[j]; c.width = Cm(widths_cm[j]); p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else (WD_ALIGN_PARAGRAPH.LEFT if j in left else WD_ALIGN_PARAGRAPH.RIGHT)
            r = p.add_run(str(v)); r.font.size = Pt(size); r.bold = (i == 0)
            if i == 0: shade(c, hdr)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def pic(path, w_cm):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(B, path), width=Cm(w_cm))


def code(lines, size=8.5, bg="EEEEEE"):
    for ln in lines:
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        r = p.add_run(ln.replace("\t", "    ") or " "); r.font.name = "Courier New"; r.font.size = Pt(size)
        r._r.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        pPr = p._p.get_or_add_pPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), bg); pPr.append(sh)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def pagebreak(): doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ================= sampul =================
para("TUGAS BESAR", True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, before=90)
para("ANALISIS KOMPLEKSITAS ALGORITMA", True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, after=40)
para("Analisis Perbandingan Kompleksitas Waktu Algoritma Euclidean untuk Menghitung Faktor Persekutuan Terbesar (FPB) secara Rekursif dan Iteratif pada Dataset Amazon Delivery (Implementasi Python)", True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16, after=50)
para("Disusun oleh:", align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Rafi Ahmad Muzzaki (103012500280)", align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
para("Muhammad Rafi Hazimulfikri (103012530059)", align=WD_ALIGN_PARAGRAPH.CENTER, after=40)
para("Semester Ganjil 2026/2027", align=WD_ALIGN_PARAGRAPH.CENTER)
pagebreak()

# ================= 1-2 =================
doc.add_heading("1. Identitas Anggota Kelompok", 1)
table(["No", "Nama", "NIM"], [["1", "Rafi Ahmad Muzzaki", "103012500280"], ["2", "Muhammad Rafi Hazimulfikri", "103012530059"]], [1.2, 9, 5], 11, left=(1, 2))

doc.add_heading("2. Deskripsi Studi Kasus", 1)
para("Sebuah layanan pengiriman ingin menjadwalkan seluruh rute dalam satu irama bersama. Setiap rute (Area) memiliki rata-rata waktu pengiriman yang berbeda. Agar jadwal dapat diselaraskan, rata-rata waktu pengiriman tiap Area dibulatkan ke kelipatan 5 menit sebagai interval rute, kemudian dicari satuan jadwal terbesar yang membagi habis semua interval, yaitu FPB dari seluruh interval. FPB dihitung dengan algoritma Euclidean, sehingga masalah ini sesuai untuk membandingkan implementasi iteratif dan rekursif.")
para(f"Data yang dipakai adalah dataset Amazon Delivery (amazon_delivery.csv) sebanyak {nf(DS['baris'])} pesanan, dengan kolom Area dan Delivery_Time. Hasil pengolahan oleh dataset.py ditunjukkan pada Tabel 1.")
table(["Rute (Area)", "Jumlah data", "Rata-rata (menit)", "Interval (menit)"], [[r["area"], nf(r["jumlah"]), d1(r["rata"]), r["interval"]] for r in DS["rute"]], [4.5, 3.5, 4, 3.5], 11, left=(0,))
caption("Tabel 1. Interval pengiriman tiap Area")
para("FPB dihitung berantai (Tabel 2). Hasilnya 5 menit, yaitu satuan jadwal terbesar yang cocok untuk semua rute. Area Semi-Urban hanya memiliki 152 data sehingga rata-ratanya kurang stabil dibanding Area lain, tetapi hal ini tidak memengaruhi analisis algoritma.")
table(["Langkah", "Perhitungan modulo", "FPB", "Modulo"], [[f"FPB({c['a']}, {c['b']})", " ; ".join(f"{a} mod {b} = {r}" for a, b, r in c["langkah"]), c["hasil"], c["modulo"]] for c in DS["rantai"]], [3.2, 8.2, 1.6, 2], 10, left=(0, 1))
caption(f"Tabel 2. Perhitungan manual FPB seluruh interval = {DS['fpb']} menit (total {sum(c['modulo'] for c in DS['rantai'])} modulo; iteratif dan rekursif sama)")

# ================= 3 =================
doc.add_heading("3. Deskripsi Algoritma", 1)
doc.add_heading("3.1 Alasan pemilihan", 2)
para("Algoritma Euclidean dipilih karena hanya memakai satu operasi dasar yang jelas (modulo a % b), memiliki bentuk iteratif dan rekursif yang alami, dan kompleksitas waktunya O(log(min(a,b))) sudah dikenal. Karena orde waktunya sama, perbandingan kedua versi berfokus pada konstanta, overhead pemanggilan fungsi, dan penggunaan ruang.")
doc.add_heading("3.2 Algoritma iteratif", 2)
para("Selama b tidak nol, algoritma menghitung sisa a mod b, lalu mengganti a dengan b dan b dengan sisa tersebut. Ketika b menjadi nol, nilai a adalah FPB. Hanya variabel a, b, dan sisa yang dipakai, sehingga ruang tambahannya konstan.")
doc.add_heading("3.3 Algoritma rekursif", 2)
para("Algoritma rekursif memakai sifat FPB(a, b) = FPB(b, a mod b). Basis rekursi adalah b = 0 dengan hasil a. Setiap pemanggilan dengan b tidak nol melakukan satu modulo lalu memanggil dirinya dengan pasangan (b, a mod b). Setiap pemanggilan menambah satu frame pada call stack.")

doc.add_heading("4. Pseudocode", 1)
doc.add_heading("4.1 Iteratif", 2)
code(["function fpb_iteratif(a, b: integer) -> integer", "   while b != 0 do", "      jumlah_modulo <- jumlah_modulo + 1", "      sisa <- a mod b", "      a <- b", "      b <- sisa", "   endwhile", "   return a", "endfunction"], 10)
doc.add_heading("4.2 Rekursif", 2)
code(["function fpb_rekursif(a, b: integer) -> integer", "   if b = 0 then", "      return a", "   endif", "   jumlah_modulo <- jumlah_modulo + 1", "   return fpb_rekursif(b, a mod b)", "endfunction"], 10)
para("Variabel jumlah_modulo hanya penghitung operasi dasar dan tidak memengaruhi logika algoritma. Kode Python lengkap ada pada Lampiran.")

# ================= 5 =================
doc.add_heading("5. Analisis Kompleksitas", 1)
doc.add_heading("5.1 Operasi dasar dan ukuran input", 2)
para("Operasi dasar adalah modulo (a % b). Ukuran input n didefinisikan sebagai nilai bilangan, yaitu n = min(a, b), bukan banyaknya data pada dataset. Waktu algoritma dinyatakan sebagai T(a, b), yaitu banyaknya operasi modulo sampai sisa bernilai 0.")
doc.add_heading("5.2 Kasus terbaik, rata-rata, dan terburuk", 2)
bullet("Jika b membagi a (misalnya a = 2n, b = n), sisa langsung 0 sehingga hanya ada satu modulo: T = 1, yaitu Θ(1).", "Terbaik.")
bullet("Terjadi pada dua bilangan Fibonacci berurutan, a = F(k+1) dan b = F(k), karena hasil bagi selalu 1 sehingga sisa menyusut selambat mungkin. Menurut Teorema Lamé, jika algoritma membutuhkan k langkah maka b ≥ F(k+1), sehingga k = O(log n). Pada pasangan Fibonacci batas ini tercapai, jadi T = Θ(log n). Batas yang dipakai pada pengujian adalah ⌈log_φ n⌉ + 2 dengan φ ≈ 1,618.", "Terburuk.")
bullet("Untuk bilangan acak, rata-rata banyak langkah mendekati (12 ln 2 / π²) ln n ≈ 0,843 ln n (Knuth), sehingga T = Θ(log n).", "Rata-rata.")
para("Alasan umum O(log n): setelah dua langkah berturut-turut, nilai a paling sedikit berkurang separuh (a mod b < a/2), sehingga langkah paling banyak sekitar 2 log₂ a.")
table(["Kasus", "Big O", "Big Omega", "Big Theta"], [["Terbaik", "O(1)", "Ω(1)", "Θ(1)"], ["Rata-rata", "O(log n)", "Ω(log n)", "Θ(log n)"], ["Terburuk", "O(log n)", "Ω(log n)", "Θ(log n)"], ["Algoritma secara umum", "O(log n)", "Ω(1)", "tidak ada"]], [4.5, 3.5, 3.5, 4], 11, left=(0,))
caption("Tabel 3. Kompleksitas waktu (iteratif dan rekursif sama)")
doc.add_heading("5.3 Hitung manual kasus terburuk", 2)
para("Untuk n = 10, pasangan terburuk adalah Fibonacci berurutan (13, 8). Tabel 4 menunjukkan seluruh langkah.")
table(["Iterasi", "a", "b", "a mod b"], [[i + 1, a, b, r] for i, (a, b, r) in enumerate([(13, 8, 5), (8, 5, 3), (5, 3, 2), (3, 2, 1), (2, 1, 0)])], [2.5, 3, 3, 3.5], 11)
caption("Tabel 4. Langkah FPB(13, 8) = 1 dengan 5 modulo")
para("Versi rekursifnya melakukan 6 pemanggilan (5 modulo ditambah satu pemanggilan basis fpb(1, 0)). Batas teori ⌈log_φ 10⌉ + 2 = 5 + 2 = 7, sehingga 5 modulo masih di bawah batas.")
doc.add_heading("5.4 Persamaan rekurens dan ruang", 2)
para("Versi rekursif memenuhi T(a, 0) = 0 dan T(a, b) = T(b, a mod b) + 1 untuk b > 0, sehingga T(a, b) = O(log min(a, b)). Versi iteratif memakai ruang tambahan konstan, O(1). Versi rekursif membuat satu frame untuk setiap pemanggilan sehingga kedalaman rekursi sama dengan jumlah modulo ditambah satu, yaitu O(log min(a, b)) untuk call stack. Pada kasus terburuk n = 1.000.000.000 terdapat 43 modulo, berarti 44 pemanggilan.")
para("Kedua algoritma memiliki kompleksitas waktu asimtotik yang sama. Perbedaan eksekusi hanya terletak pada overhead, yaitu pemanggilan fungsi pada versi rekursif. Tidak ada klaim bahwa salah satu selalu lebih cepat tanpa hasil eksperimen.")

# ================= 6 =================
doc.add_heading("6. Metode Pengujian", 1)
para("Seluruh angka pada laporan berasal dari eksekusi program yang sebenarnya (benchmark.py), bukan hasil perkiraan atau simulasi.")
bullet("Ukuran input n: 1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 1000000, dan 1000000000. Ukuran lain atau pasangan (a, b) manual dapat dijalankan dengan benchmark.py. Python memakai bilangan bulat tak terbatas sehingga pembentukan pasangan aman dari overflow.")
bullet("Pasangan input: terbaik (2n, n); terburuk (F(k+1), F(k)) dengan F(k) bilangan Fibonacci terbesar ≤ n; rata-rata berupa 101 pasangan acak (seed tetap) dengan b = n dan n < a < 2n, diambil pasangan dengan jumlah modulo median.")
bullet("Pengujian adil: kedua algoritma menerima pasangan (a, b) yang sama persis, pada interpreter dan mesin yang sama. Hasil FPB dan jumlah modulo dibandingkan pada setiap pasangan, dan program berhenti dengan galat jika berbeda.")
bullet(f"Pengukuran dengan time.perf_counter_ns: pemanasan {nf(3000)} pemanggilan, kemudian {meta['batch']} batch masing-masing {nf(meta['ulang'])} pemanggilan. Batch iteratif dan rekursif dijalankan selang-seling agar terkena kondisi CPU yang sama, dan diambil median waktu per pemanggilan. Pengumpul sampah (gc) dimatikan selama pengukuran, dan pencetakan tidak termasuk waktu.")
para(f"Lingkungan: {meta['implementasi']} {meta['python']}, {meta['sistem']} {meta['mesin']} (lingkungan sandbox, bukan laptop pengguna). Angka waktu mutlak dapat berbeda pada perangkat lain, sehingga pengujian sebaiknya diulang pada perangkat pengumpulan dengan menjalankan benchmark.py.")

# ================= 7 =================
doc.add_heading("7. Aplikasi", 1)
para("Aplikasi berupa website satu berkas (index.html) yang dapat dibuka langsung tanpa server. Fitur: antar muka utama, simulasi langkah (iteratif dan tumpukan pemanggilan rekursif), pemilihan algoritma, input size manual, tabel perbandingan running time, grafik running time, kelas kompleksitas, studi kasus dataset, dan tampilan kode Python. Tombol \"Ukur di browser\" memakai port JavaScript dari kedua algoritma karena browser tidak dapat menjalankan Python tanpa server. Waktu dari tombol itu bukan waktu Python dan diberi label tersendiri.")
pic("figures/web_simulasi.png", 15); caption("Gambar 1. Simulasi pecahan persegi Euclid: setiap blok warna adalah satu operasi modulo")
pic("figures/web_grafik.png", 15); caption("Gambar 2. Grafik dan ringkasan hasil Python pada website")

# ================= 8 =================
doc.add_heading("8. Hasil Benchmark", 1)
para("Tabel 5 memuat seluruh hasil benchmark Python (waktu dalam nanodetik per pemanggilan).")
order = {"best": 0, "average": 1, "worst": 2}; nm = {"best": "terbaik", "average": "rata-rata", "worst": "terburuk"}
data = [[nm[r["kasus"]], nf(r["n"]), nf(r["a"]), nf(r["b"]), nf(r["fpb"]), r["modulo_iteratif"], r["modulo_rekursif"], f2(r["waktu_iteratif_ns"]), f2(r["waktu_rekursif_ns"])]
        for r in sorted(rows, key=lambda r: (order[r["kasus"]], r["n"]))]
table(["Kasus", "n", "a", "b", "FPB", "Mod. It.", "Mod. Rek.", "Waktu It. (ns)", "Waktu Rek. (ns)"], data, [1.6, 2.2, 2.4, 2.2, 2.2, 0.9, 0.9, 1.7, 1.7], 8, left=(0,))
caption("Tabel 5. Hasil benchmark (median; FPB dan jumlah modulo identik pada semua baris)")

doc.add_heading("9. Grafik Perbandingan Running Time", 1)
pic("figures/runtime_3kasus.png", 16); caption("Gambar 3. Running time iteratif dan rekursif untuk tiga kasus (skala logaritmik pada kedua sumbu)")
pic("figures/runtime_worst.png", 11); caption("Gambar 4. Kasus terburuk (pasangan Fibonacci)")
pic("figures/modulo_vs_n.png", 11); caption("Gambar 5. Jumlah operasi modulo terhadap n, dibandingkan dengan batas teori")

# ================= 10 =================
doc.add_heading("10. Analisis Hasil Pengujian", 1)
para(f"Kesesuaian hasil: pada seluruh {len(rows)} pasangan uji, kedua algoritma menghasilkan FPB yang sama dan jumlah modulo yang sama persis ({'terverifikasi' if sama else 'TIDAK SESUAI, periksa data'}). Hal ini wajar karena kedua versi menjalankan urutan modulo yang identik dan hanya berbeda pada cara pengulangan.")
para(f"Jumlah modulo: pada kasus terbaik selalu 1 untuk semua n. Pada kasus terburuk jumlahnya tumbuh dari {w1['modulo_iteratif']} (n = 1) menjadi {get('worst', 10**4)['modulo_iteratif']} (n = 10.000), {get('worst', 10**6)['modulo_iteratif']} (n = 1.000.000), dan {w9['modulo_iteratif']} (n = 1.000.000.000), yaitu bertambah kira-kira sama setiap kali n dikalikan sebuah konstanta, sesuai pertumbuhan log n, dan selalu di bawah batas teori ⌈log_φ n⌉ + 2 (Gambar 5). Pada kasus rata-rata jumlahnya {a9['modulo_iteratif']} untuk n = 10⁹, dekat dengan perkiraan 0,843 ln n ≈ 17,5. Data ini mendukung kelas Θ(log n) untuk kasus rata-rata dan terburuk serta Θ(1) untuk kasus terbaik.")
para(f"Running time: n naik satu miliar kali (dari 1 ke 10⁹) pada kasus terburuk, tetapi waktu iteratif hanya naik sekitar {w9['waktu_iteratif_ns'] / w1['waktu_iteratif_ns']:.0f} kali, yaitu dari {f2(w1['waktu_iteratif_ns'])} ns menjadi {f2(w9['waktu_iteratif_ns'])} ns. Garis pada grafik log-log melandai, ciri pertumbuhan logaritmik, dan kedua garis hampir sejajar.")
para(f"Perbandingan kedua algoritma: iteratif lebih cepat pada {cepat} dari {len(rows)} pasangan pada pengujian ini. Median rasio waktu rekursif terhadap iteratif adalah {d1(statistics.median(rasio))} (terbaik {d1(statistics.median(rk('best')))}, rata-rata {d1(statistics.median(rk('average')))}, terburuk {d1(statistics.median(rk('worst')))}), dengan rentang {d1(min(rasio))} sampai {d1(max(rasio))}. Selisih ini konsisten dengan overhead pembuatan frame pemanggilan fungsi pada {meta['implementasi']}. Karena jumlah modulo sama, selisih tersebut berasal dari konstanta waktu, bukan dari orde kompleksitas.")
para("Batasan: pengukuran dilakukan pada satu mesin sandbox dan satu kali eksekusi penuh. Hasil pada interpreter, versi Python, atau perangkat lain dapat berbeda, termasuk besarnya selisih. Karena itu kesimpulan tentang algoritma yang lebih cepat hanya berlaku untuk kondisi pengujian ini. Pengujian sebaiknya diulang pada perangkat pengumpulan.")
para("Dari sisi ruang, perbedaannya pasti: iteratif O(1) dan rekursif O(log n). Untuk n sampai 10¹⁸ kedalaman rekursi hanya sekitar 90 pemanggilan, jauh di bawah batas rekursi bawaan Python (1000), sehingga RecursionError tidak terjadi pada algoritma ini.")

doc.add_heading("11. Kesimpulan", 1)
bullet("Algoritma Euclidean iteratif dan rekursif memiliki kompleksitas waktu asimtotik yang sama: Θ(1) pada kasus terbaik serta Θ(log(min(a,b))) pada kasus rata-rata dan terburuk, dengan operasi dasar modulo.")
bullet(f"Kasus terburuk terjadi pada bilangan Fibonacci berurutan. Pada n = 10⁹ dibutuhkan {w9['modulo_iteratif']} modulo.")
bullet("Pada seluruh pasangan uji, hasil FPB dan jumlah modulo kedua algoritma identik.")
bullet(f"Pada pengujian dengan {meta['implementasi']} {meta['python']}, iteratif lebih cepat pada {cepat} dari {len(rows)} pasangan, dengan median rekursif sekitar {d1(statistics.median(rasio))} kali waktu iteratif. Ini selisih konstanta akibat overhead pemanggilan fungsi, bukan perbedaan orde, dan dapat berbeda pada lingkungan lain.")
bullet("Perbedaan yang pasti adalah ruang: iteratif O(1) dan rekursif O(log n).")
bullet(f"Pada studi kasus Amazon Delivery, FPB interval seluruh rute adalah {DS['fpb']} menit.")

doc.add_heading("12. Referensi", 1)
for i, t in enumerate([
    "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. Introduction to Algorithms. MIT Press. Bab 31: Number-Theoretic Algorithms, bagian Euclid's algorithm dan Teorema Lamé.",
    "Knuth, D. E. The Art of Computer Programming, Vol. 2: Seminumerical Algorithms. Addison-Wesley. Bagian 4.5.3: Analysis of Euclid's Algorithm.",
    "Levitin, A. Introduction to the Design and Analysis of Algorithms. Pearson. Bagian tentang algoritma Euclid dan analisis algoritma rekursif.",
    "Lamé, G. (1844). Note sur la limite du nombre des divisions dans la recherche du plus grand commun diviseur entre deux nombres entiers. Comptes Rendus de l'Académie des Sciences, 19.",
    "Python Software Foundation. Python documentation: time.perf_counter_ns, dan modul statistics. https://docs.python.org/3/",
    "Dataset Amazon Delivery (amazon_delivery.csv), berkas yang diberikan untuk tugas ini.",
    "Deskripsi Tugas Besar Analisis Kompleksitas Algoritma Semester Ganjil 2026/2027."], 1):
    p = para(f"[{i}] {t}", align=WD_ALIGN_PARAGRAPH.LEFT); p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1)

pagebreak()
doc.add_heading("Lampiran A. Kode Python: fpb_iteratif.py", 1)
code(open(os.path.join(B, "fpb_iteratif.py"), encoding="utf-8").read().split("\n"))
doc.add_heading("Lampiran B. Kode Python: fpb_rekursif.py", 1)
code(open(os.path.join(B, "fpb_rekursif.py"), encoding="utf-8").read().split("\n"))
doc.add_heading("Lampiran C. Kode Python: pasangan.py", 1)
code(open(os.path.join(B, "pasangan.py"), encoding="utf-8").read().split("\n"))
doc.add_heading("Lampiran D. Kode Python: benchmark.py", 1)
code(open(os.path.join(B, "benchmark.py"), encoding="utf-8").read().split("\n"))

doc.core_properties.title = "Tugas Besar AKA: FPB Euclidean iteratif vs rekursif (Python)"; doc.core_properties.author = "Rafi Ahmad Muzzaki, Muhammad Rafi Hazimulfikri"
os.makedirs(os.path.join(B, "laporan"), exist_ok=True)
doc.save(os.path.join(B, "laporan", "Laporan_Tugas_Besar_AKA_FPB_Python.docx")); print("laporan tersimpan")
