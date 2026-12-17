"""Membuat figures/*.png untuk laporan: grafik dari hasil/hasil_python.json dan screenshot website (butuh playwright, opsional)."""
import json, math, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

B = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(B, "figures"); os.makedirs(F, exist_ok=True)
rows = json.load(open(os.path.join(B, "hasil", "hasil_python.json")))["baris"]
IT, RE = "#2447C8", "#D9621A"
ser = lambda k, f: tuple(zip(*sorted((r["n"], r[f]) for r in rows if r["kasus"] == k)))

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8), dpi=170)
for a, k, t in zip(ax, ["best", "average", "worst"], ["Kasus terbaik", "Kasus rata-rata", "Kasus terburuk"]):
    x, y = ser(k, "waktu_iteratif_ns"); a.plot(x, y, "o-", color=IT, label="Iteratif", ms=4)
    x, y = ser(k, "waktu_rekursif_ns"); a.plot(x, y, "s-", color=RE, label="Rekursif", ms=4)
    a.set_xscale("log"); a.set_yscale("log"); a.set_title(t); a.set_xlabel("Ukuran input n"); a.grid(alpha=.3, which="both"); a.legend()
    if k == "best": a.set_ylabel("Running time (ns)")
plt.tight_layout(); plt.savefig(os.path.join(F, "runtime_3kasus.png")); plt.close()

fig, a = plt.subplots(figsize=(6.4, 4), dpi=200)
x, y = ser("worst", "waktu_iteratif_ns"); a.plot(x, y, "o-", color=IT, label="Iteratif", ms=4)
x, y = ser("worst", "waktu_rekursif_ns"); a.plot(x, y, "s-", color=RE, label="Rekursif", ms=4)
a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel("Ukuran input n"); a.set_ylabel("Running time (ns)"); a.grid(alpha=.3, which="both"); a.legend(); a.set_title("Kasus terburuk (pasangan Fibonacci)")
plt.tight_layout(); plt.savefig(os.path.join(F, "runtime_worst.png")); plt.close()

phi = (1 + 5 ** .5) / 2
fig, a = plt.subplots(figsize=(6.4, 4), dpi=200)
for k, c, m, l in [("worst", RE, "s", "terburuk"), ("average", IT, "o", "rata-rata"), ("best", "#2E8B57", "^", "terbaik")]:
    x, y = ser(k, "modulo_iteratif"); a.plot(x, y, m + "-", color=c, label=f"{l} (terukur)", ms=4)
xs = [10 ** (i / 10) for i in range(0, 91)]
a.plot(xs, [math.ceil(math.log(v) / math.log(phi)) + 2 for v in xs], "k--", lw=1, label=r"batas teori: ceil($\log_\varphi n$) + 2")
a.set_xscale("log"); a.set_xlabel("Ukuran input n"); a.set_ylabel("Jumlah operasi modulo"); a.grid(alpha=.3); a.legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(F, "modulo_vs_n.png")); plt.close()

try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1360, "height": 900}, device_scale_factor=1.5)
        pg.goto("file://" + os.path.join(B, "situs", "index.html")); pg.wait_for_timeout(300)
        pg.click("[data-p=worst]"); pg.mouse.move(5, 5)
        pg.locator("#mulai").screenshot(path=os.path.join(F, "web_simulasi.png"))
        pg.locator("#uji .row2").screenshot(path=os.path.join(F, "web_grafik.png")); b.close()
except Exception as e:
    print("screenshot website dilewati:", e)
print("figures selesai")
