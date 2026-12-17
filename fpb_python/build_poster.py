"""Membuat poster/poster_FPB_Euclidean.pptx (A3 landscape) - versi 2: panel analisis bergaya contoh (rumus LaTeX).
Teks, bentuk, tabel, dan grafik NATIVE (bisa diedit). Rumus berupa gambar PNG transparan (dibuat dengan matplotlib mathtext);
sumber LaTeX tiap rumus disimpan pada 'Alt text' gambar dan pada poster/rumus/*.png.
Perlu: pip install python-pptx matplotlib pillow"""
import json, math, os, statistics
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

matplotlib.rcParams["mathtext.fontset"] = "cm"
B = os.path.dirname(os.path.abspath(__file__))
HASIL = json.load(open(os.path.join(B, "hasil", "hasil_python.json")))
DS = json.load(open(os.path.join(B, "hasil", "dataset.json")))
rows = HASIL["baris"]
RUMUS = os.path.join(B, "poster", "rumus"); os.makedirs(RUMUS, exist_ok=True)

C = lambda h: RGBColor.from_string(h)
BG, INK, SOFT, IT, RE, WHITE, YEL, GRAY = "F3F5F9", "182033", "566078", "2447C8", "D9621A", "FFFFFF", "FFD94A", "E6E9F0"
FONT, MONO = "Arial", "Courier New"

prs = Presentation(); prs.slide_width, prs.slide_height = Inches(16.54), Inches(11.69)
s = prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb = C(BG)


def box(x, y, w, h, fill, name, radius=0.06):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius: sh.adjustments[0] = min(0.5, radius / min(w, h))
    sh.fill.solid(); sh.fill.fore_color.rgb = C(fill); sh.line.fill.background(); sh.shadow.inherit = False; sh.name = name
    return sh


def text(x, y, w, h, paras, name, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tb.name = name
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, pa in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = pa.get("align", PP_ALIGN.LEFT); p.space_after = Pt(pa.get("after", 3)); p.line_spacing = pa.get("ls", 1.05)
        for (t, sz, bold, col, fnt) in pa["runs"]:
            r = p.add_run(); r.text = t; r.font.size = Pt(sz); r.font.bold = bold; r.font.color.rgb = C(col); r.font.name = fnt or FONT
    return tb


P = lambda t, sz=11, bold=False, col=INK, fnt=None, **kw: dict(runs=[(t, sz, bold, col, fnt)], **kw)
PR = lambda runs, **kw: dict(runs=runs, **kw)


def chip(x, y, label, size=12, name="label"):
    w = 0.1 * len(label) * size / 12 + 0.32
    box(x, y, w, 0.3, YEL, name + " (label)", radius=0.15)
    text(x, y, w, 0.3, [P(label, size, True, INK, align=PP_ALIGN.CENTER)], name, MSO_ANCHOR.MIDDLE)
    return w


def panel(x, y, w, h, judul, name):
    box(x, y, w, h, WHITE, name + " (panel)")
    wd = 0.1 * len(judul) * 1.18 + 0.4
    box(x + 0.18, y + 0.16, wd, 0.4, YEL, name + " (label)", radius=0.2)
    text(x + 0.18, y + 0.16, wd, 0.4, [P(judul, 14, True, INK, align=PP_ALIGN.CENTER)], name + " (judul)", MSO_ANCHOR.MIDDLE)


_cache = {}
def rumus(latex, fs):
    key = (latex, fs)
    if key not in _cache:
        fig = plt.figure(figsize=(0.1, 0.1)); fig.text(0, 0, f"${latex}$", fontsize=fs, color="#" + INK)
        path = os.path.join(RUMUS, f"r{len(_cache) + 1:02d}.png")
        fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.02, transparent=True); plt.close(fig)
        w, h = Image.open(path).size; _cache[key] = (path, w / 300, h / 300)
    return _cache[key]


class Flow:
    """Menaruh blok dari atas ke bawah pada satu kolom (x, lebar w) mulai dari y."""
    def __init__(self, x, y, w, tag): self.x, self.y, self.w, self.tag = x, y, w, tag

    def gap(self, g): self.y += g

    def chip(self, label, size=12):
        chip(self.x, self.y, label, size, f"{self.tag}: {label}"); self.y += 0.37

    def txt(self, t, size=10.5, bold=False, col=INK, after=0.04, align=PP_ALIGN.LEFT):
        cpl = self.w * 72 / (size * 0.50)
        lines = sum(max(1, math.ceil(len(p) / cpl)) for p in t.split("\n"))
        h = lines * size * 1.22 / 72
        text(self.x, self.y, self.w, h, [P(l, size, bold, col, align=align, after=0, ls=1.0) for l in t.split("\n")], f"{self.tag}: teks")
        self.y += h + after

    def fml(self, latex, fs=11.5, align="c", after=0.06):
        path, w, h = rumus(latex, fs)
        if w > self.w: h *= self.w / w; w = self.w
        left = self.x + (self.w - w) / 2 if align == "c" else self.x
        pic = s.shapes.add_picture(path, Inches(left), Inches(self.y), Inches(w), Inches(h)); pic.name = f"{self.tag}: rumus"
        pic._element.nvPicPr.cNvPr.set("descr", latex)
        self.y += h + after


# ================= angka dari data =================
def baris(k, n): return next(r for r in rows if r["kasus"] == k and r["n"] == n)
w1, w9, w4, w6 = baris("worst", 1), baris("worst", 10**9), baris("worst", 10**4), baris("worst", 10**6)
cepat = sum(r["waktu_iteratif_ns"] < r["waktu_rekursif_ns"] for r in rows)
med = statistics.median(r["waktu_rekursif_ns"] / r["waktu_iteratif_ns"] for r in rows)
sama = all(r["hasil_sama"] and r["modulo_iteratif"] == r["modulo_rekursif"] for r in rows)
id1 = lambda v: f"{v:.2f}".replace(".", ",")

# ================= header =================
text(0.4, 0.3, 9.9, 1.2, [PR([("Euclid mencari FPB:", 34, True, INK, None)], after=0, ls=0.95),
                          PR([("iteratif lawan rekursif", 34, True, IT, None)], after=0, ls=0.95)], "Judul")
box(0.4, 1.38, 3.6, 0.08, YEL, "Garis judul", radius=0)
text(0.4, 1.52, 10.0, 0.35, [P("Analisis perbandingan kompleksitas waktu algoritma Euclidean pada dataset Amazon Delivery", 14, False, SOFT)], "Subjudul")
box(10.6, 0.3, 3.45, 1.5, WHITE, "Identitas (panel)")
text(10.75, 0.38, 3.2, 1.4, [P("Analisis Kompleksitas Algoritma", 11.5, True, INK, after=4),
                             P("Rafi Ahmad Muzzaki  103012500280", 10.5, False, INK, after=1),
                             P("Muhammad Rafi Hazimulfikri  103012530059", 10.5, False, INK, after=0)], "Identitas")
sc, ox, oy = 0.118, 14.5, 0.32
for col, (px, py, sd) in zip(["1B2F86", "2447C8", "4163D6", "6A86E0", "93A9EA", "BCC9F3"], [(0, 0, 8), (8, 0, 5), (8, 5, 3), (11, 5, 2), (11, 7, 1), (12, 7, 1)]):
    box(ox + px * sc, oy + py * sc, sd * sc, sd * sc, col, f"Persegi {sd}", radius=0).line.color.rgb = C(BG)
text(14.5, 1.3, 1.7, 0.3, [P("tiap persegi = satu modulo", 8.5, False, SOFT)], "Keterangan motif")

# ================= tata letak =================
c1, c2, c3 = 0.4, 6.22, 11.84
w1c, w2c, w3c = 5.6, 5.6, 4.3
Y0, YB = 2.0, 10.42
FS, TS = 11, 9.8          # badan kolom
IN = 0.2

# ---------- kolom 1: iteratif ----------
panel(c1, Y0, w1c, 2.2, "Algoritma Iteratif", "Iteratif")
text(c1 + IN, Y0 + 0.62, w1c - 0.4, 0.4, [P("Selama b ≠ 0: hitung sisa a mod b, lalu geser a ← b dan b ← sisa. Ruang tambahan konstan.", 10.5)], "Iteratif (uraian)")
box(c1 + IN, Y0 + 1.02, w1c - 0.4, 1.12, GRAY, "Iteratif (panel kode)", radius=0.05)
# pseudocode: teks sesuai hasil suntingan pengguna pada poster__2.pptx
text(c1 + IN + 0.1, Y0 + 1.06, w1c - 0.6, 1.05, [P(l, 9, False, INK, MONO, after=0, ls=0.98) for l in [
    "fpb_iteratif(a, b)", "  while b != 0 do", "    jumlah_modulo += 1", "    sisa ← a mod b", "    a ← b ", "    b ← sisa", "  return a"]], "Iteratif (pseudocode)")

ya = Y0 + 2.35; ha = YB - ya
box(c1, ya, w1c, ha, WHITE, "Analisis iteratif (panel)")
text(c1, ya + 0.1, w1c, 0.35, [P("Analisis Algoritma Iteratif", 14.5, True, INK, align=PP_ALIGN.CENTER)], "Analisis iteratif (judul)")
f = Flow(c1 + IN, ya + 0.48, w1c - 0.4, "Iteratif")
f.fml(r"T_{iter}(a,b)=\sum_{i=1}^{k}C(i)", 13)
f.txt("k = banyaknya iterasi,  n = min(a, b)", 9.5, col=SOFT, align=PP_ALIGN.CENTER, after=0.08)
f.chip("Operasi Dasar")
f.txt("•  Operasi modulo: sisa ← a mod b (yang dihitung)\n•  Penugasan a ← b dan b ← sisa: konstan, ikut dalam C(i)\n•  Jumlah operasi dasar dalam 1 iterasi: C(i) = 1", TS)
f.fml(r"T_{iter}(a,b)=\sum_{i=1}^{k}1=k", 12, after=0.1)
yy = f.y; half = (f.w - 0.15) / 2
L = Flow(f.x, yy, half, "Iteratif kiri"); R = Flow(f.x + half + 0.15, yy, half, "Iteratif kanan")
L.chip("Best Case"); L.txt("a = 2n, b = n  →  k = 1", TS)
L.fml(r"T^{best}_{iter}(n)=\sum_{i=1}^{1}1=1", FS); L.fml(r"T^{best}_{iter}(n)=\Theta(1)", FS, after=0.12)
L.chip("Average Case"); L.txt("Rata-rata untuk a acak (Knuth, 4.5.3):", TS)
L.fml(r"T^{avg}_{iter}(n)\approx\frac{12\ln 2}{\pi^{2}}\ln n", FS); L.fml(r"\approx 0{,}843\,\ln n=\Theta(\log n)", FS)
R.chip("Worst Case"); R.txt("Fibonacci (F(m+1), F(m)),\nn = F(m) ≈ φ^m/√5  →  k = m − 1", TS)
R.fml(r"T^{worst}_{iter}(n)=\sum_{i=1}^{m-1}1=m-1", FS); R.fml(r"m=\log_{\varphi}(\sqrt{5}\,n)", FS)
R.fml(r"T^{worst}_{iter}(n)=\log_{\varphi}n+0{,}67", FS); R.fml(r"T^{worst}_{iter}(n)=\Theta(\log n)", FS, after=0.12)
R.chip("Batas umum"); R.fml(r"a_{i+2}<\frac{a_i}{2}\ \Rightarrow\ k\leq 2\log_{2}a", FS)
R.txt("Ruang: a, b, sisa saja, jadi S(n) = O(1)", TS)
print("iter bottom", max(L.y, R.y), "panel bottom", YB)

# ---------- kolom 2: rekursif ----------
panel(c2, Y0, w2c, 2.2, "Algoritma Rekursif", "Rekursif")
text(c2 + IN, Y0 + 0.62, w2c - 0.4, 0.4, [P("Memakai FPB(a, b) = FPB(b, a mod b); berhenti saat b = 0. Tiap pemanggilan menambah satu frame call stack.", 10.5)], "Rekursif (uraian)")
box(c2 + IN, Y0 + 1.02, w2c - 0.4, 1.12, GRAY, "Rekursif (panel kode)", radius=0.05)
text(c2 + IN + 0.1, Y0 + 1.06, w2c - 0.6, 1.05, [P(l, 9, False, INK, MONO, after=0, ls=0.98) for l in [
    "fpb_rekursif(a, b)", "  if b = 0 then", "    return a", "  jumlah_modulo += 1", "  return fpb_rekursif(b, a mod b)"]], "Rekursif (pseudocode)")

box(c2, ya, w2c, ha, WHITE, "Analisis rekursif (panel)")
text(c2, ya + 0.1, w2c, 0.35, [P("Analisis Algoritma Rekursif", 14.5, True, INK, align=PP_ALIGN.CENTER)], "Analisis rekursif (judul)")
g = Flow(c2 + IN, ya + 0.5, w2c - 0.4, "Rekursif")
g.fml(r"T_{rec}(a,b)=T_{rec}(b,\ a\ \mathrm{mod}\ b)+1\ ,\qquad T_{rec}(a,0)=0", 12, after=0.1)
g.txt("Base case: b = 0, berhenti tanpa modulo (T = 0).  Recursive case: 1 modulo, lalu memanggil (b, a mod b).", TS, col=SOFT, align=PP_ALIGN.CENTER, after=0.1)
yy = g.y
L2 = Flow(g.x, yy, half, "Rekursif kiri"); R2 = Flow(g.x + half + 0.15, yy, half, "Rekursif kanan")
L2.chip("Best Case"); L2.txt("b membagi a:", TS)
L2.fml(r"T^{best}_{rec}=T_{rec}(b,0)+1", FS); L2.fml(r"=0+1=1=\Theta(1)", FS, after=0.1)
L2.chip("Worst Case"); L2.txt("Fibonacci, indeks m: tiap pemanggilan mengurangi m sebanyak 1.", TS)
L2.fml(r"T(m)=T(m-1)+1\ ,\ \ T(2)=1", FS)
L2.txt("Homogen:  T(m) − T(m−1) = 0", TS, bold=True, after=0.02)
L2.fml(r"r-1=0\Rightarrow r=1,\ \ T_h(m)=c", FS)
L2.txt("Non-homogen: g(m) = 1, r = 1 akar tunggal, maka solusi khusus A·m", TS, bold=True, after=0.02)
L2.fml(r"Am=A(m-1)+1\ \Rightarrow\ A=1", FS)
L2.txt("Solusi umum, T(2) = 1:", TS, bold=True, after=0.02)
L2.fml(r"T(m)=c+m\ \Rightarrow\ c=-1,\ \ T(m)=m-1", FS)
L2.fml(r"n=F_m\approx\frac{\varphi^{m}}{\sqrt{5}}", FS, after=0.02)
L2.fml(r"T^{worst}_{rec}(n)=\log_{\varphi}n+0{,}67", FS, after=0.02); L2.fml(r"=\Theta(\log n)", FS)

R2.chip("Teorema Master"); R2.txt("Kasus terburuk: tiap pemanggilan memperkecil n dengan faktor φ ≈ 1,618.", TS)
R2.fml(r"T(n)=T\left(\frac{n}{\varphi}\right)+1", 12)
R2.fml(r"a=1,\ b=\varphi,\ f(n)=1", FS, after=0.02); R2.fml(r"n^{\log_b a}=n^{0}=1", FS)
R2.fml(r"f(n)=\Theta\left(n^{\log_b a}\right)\Rightarrow\ \mathrm{Kasus\ 2}", FS)
R2.fml(r"T(n)=\Theta(n^{\log_b a}\log n)=\Theta(\log n)", FS, after=0.12)
R2.txt("Batas umum, semua pasangan: setelah 2 pemanggilan, n menyusut minimal separuh.", TS, after=0.02)
R2.fml(r"T(n)\leq T\left(\frac{n}{2}\right)+2\ \Rightarrow\ O(\log n)", FS, after=0.02); R2.txt("(a = 1, b = 2, f(n) = Θ(1): Kasus 2)", TS, col=SOFT, after=0.1)
R2.chip("Average Case"); R2.fml(r"T^{avg}_{rec}(n)\approx 0{,}843\ln n=\Theta(\log n)", FS, after=0.1)
R2.chip("Ruang"); R2.fml(r"S_{rec}(n)=T_{rec}(n)+1=O(\log n)", FS)
print("rek bottom", L2.y, R2.y, "panel bottom", YB)

# ---------- kolom 3 ----------
panel(c3, Y0, w3c, 1.75, "Deskripsi studi kasus", "Studi kasus")
text(c3 + IN, Y0 + 0.65, w3c - 0.4, 1.3, [
    P("Dari dataset Amazon Delivery (43.739 pesanan), rata-rata waktu kirim tiap Area dibulatkan ke kelipatan 5 menit:", 10, after=3),
    PR([("Metropolitian 130, Other 105, Semi-Urban 240, Urban 110.", 10, True, IT, None)], after=3),
    P("FPB seluruh interval = 5 menit, satuan jadwal terbesar yang cocok untuk semua rute.", 10)], "Studi kasus (isi)")

yg = Y0 + 1.9
panel(c3, yg, w3c, 3.85, "Grafik running time", "Grafik")
cd = XyChartData()
for nm, key in (("Iteratif", "waktu_iteratif_ns"), ("Rekursif", "waktu_rekursif_ns")):
    se = cd.add_series(nm)
    for r in sorted((r for r in rows if r["kasus"] == "worst"), key=lambda r: r["n"]): se.add_data_point(r["n"], r[key])
gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(c3 + 0.1), Inches(yg + 0.6), Inches(w3c - 0.2), Inches(3.0), cd); gf.name = "Grafik running time (kasus terburuk)"
ch = gf.chart; ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(10); ch.font.name = FONT; ch.font.size = Pt(9)
for se, col in zip(ch.plots[0].series, (IT, RE)):
    se.format.line.color.rgb = C(col); se.format.line.width = Pt(2.25); se.smooth = False
    se.marker.style = XL_MARKER_STYLE.CIRCLE; se.marker.size = 6
    se.marker.format.fill.solid(); se.marker.format.fill.fore_color.rgb = C(col); se.marker.format.line.color.rgb = C(col)
for ax, mn, mx, tl, nf in ((ch.category_axis, 1, 1e10, "Ukuran input n (log)", "#,##0"), (ch.value_axis, 10, 10000, "Waktu (ns, log)", "#,##0")):
    ax.minimum_scale, ax.maximum_scale = mn, mx; ax.has_title = True; ax.axis_title.text_frame.text = tl
    rr = ax.axis_title.text_frame.paragraphs[0].runs[0]; rr.font.size = Pt(9.5); rr.font.bold = False
    ax.tick_labels.number_format = nf; ax.tick_labels.number_format_is_linked = False; ax.tick_labels.font.size = Pt(8.5)
    ax.has_major_gridlines = True; ax.major_gridlines.format.line.color.rgb = C("D5DAE5")
    sc_ = ax._element.find(qn("c:scaling")); lb = etree.SubElement(sc_, qn("c:logBase")); lb.set("val", "10"); sc_.remove(lb); sc_.insert(0, lb)
text(c3 + IN, yg + 3.58, w3c - 0.4, 0.25, [P(f"Kasus terburuk (Fibonacci). {HASIL['meta']['implementasi']} {HASIL['meta']['python']}, median {HASIL['meta']['batch']} batch.", 8.5, False, SOFT)], "Grafik (keterangan)")

ym = yg + 4.0
panel(c3, ym, w3c, YB - ym, "Hitung manual", "Manual")
man = [PR([("FPB(13, 8), n = 10 (terburuk): ", 10, True, IT, None), ("13 mod 8 = 5 → 8 mod 5 = 3 → 5 mod 3 = 2 → 3 mod 2 = 1 → 2 mod 1 = 0 ⇒ FPB 1, 5 modulo", 10, False, INK, None)], after=4)]
for c in DS["rantai"]:
    man.append(PR([(f"FPB({c['a']}, {c['b']}): ", 10, True, IT, None), (" → ".join(f"{a} mod {b} = {r}" for a, b, r in c["langkah"]) + f" ⇒ {c['hasil']} ({c['modulo']} modulo)", 10, False, INK, None)], after=4))
man.append(P(f"FPB seluruh interval = {DS['fpb']} menit, total {sum(c['modulo'] for c in DS['rantai'])} modulo.", 10, True, INK))
text(c3 + IN, ym + 0.65, w3c - 0.4, YB - ym - 0.7, man, "Hitung manual (isi)")

# ---------- kesimpulan ----------
yk = YB + 0.13
box(c1, yk, 15.74, 11.3 - yk, INK, "Kesimpulan (panel)")
chip(c1 + 0.2, yk + 0.2, "Kesimpulan", 12, "Kesimpulan")
text(c1 + 1.85, yk + 0.06, 6.9, 0.7, [P("Teori: iteratif dan rekursif sama-sama Θ(1) pada kasus terbaik serta Θ(log n) pada kasus rata-rata dan terburuk (operasi dasar: modulo). Beda pastinya ruang: iteratif O(1), rekursif O(log n) untuk call stack.", 10.5, False, WHITE)], "Kesimpulan teori", MSO_ANCHOR.MIDDLE)
text(c1 + 8.95, yk + 0.06, 6.6, 0.7, [P(f"Uji ({HASIL['meta']['implementasi']} {HASIL['meta']['python']}, {len(rows)} pasangan): FPB dan jumlah modulo {'identik' if sama else 'BERBEDA'}; iteratif lebih cepat di {cepat} dari {len(rows)} pasangan, median rekursif {id1(med)}× iteratif (overhead pemanggilan fungsi). Berlaku untuk Python di mesin ini.", 10.5, False, WHITE)], "Kesimpulan uji", MSO_ANCHOR.MIDDLE)

prs.core_properties.title = "Poster: FPB Euclidean iteratif vs rekursif"; prs.core_properties.author = "Rafi Ahmad Muzzaki, Muhammad Rafi Hazimulfikri"
prs.save(os.path.join(B, "poster", "poster_FPB_Euclidean.pptx")); print("poster tersimpan")
