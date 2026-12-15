"""Studi kasus Amazon Delivery: interval tiap Area -> FPB seluruh interval (iteratif dan rekursif)."""
import csv, json, os, sys

import fpb_iteratif as it
import fpb_rekursif as rek

BASE = os.path.dirname(os.path.abspath(__file__))


def analisis(path):
    total, jumlah = {}, {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            area, w = r["Area"].strip(), r["Delivery_Time"].strip()
            try:
                total[area] = total.get(area, 0.0) + float(w)
            except ValueError:
                continue
            jumlah[area] = jumlah.get(area, 0) + 1
    rute = []
    for area in sorted(total):
        rata = total[area] / jumlah[area]
        rute.append({"area": area, "jumlah": jumlah[area], "rata": round(rata, 2),
                     "interval": int(rata / 5 + 0.5) * 5})      # pembulatan ke kelipatan 5
    rantai, g = [], rute[0]["interval"]
    for r in rute[1:]:
        it.jumlah_modulo = rek.jumlah_modulo = 0
        it.catat_langkah = True; it.langkah.clear()
        h1, h2 = it.fpb(g, r["interval"]), rek.fpb(g, r["interval"])
        it.catat_langkah = False
        assert h1 == h2 and it.jumlah_modulo == rek.jumlah_modulo
        rantai.append({"a": g, "b": r["interval"], "hasil": h1, "modulo": it.jumlah_modulo,
                       "langkah": [list(x) for x in it.langkah]})
        g = h1
    return {"baris": sum(jumlah.values()), "rute": rute, "rantai": rantai, "fpb": g}


if __name__ == "__main__":
    d = analisis(os.path.join(BASE, "data", "amazon_delivery.csv"))
    os.makedirs(os.path.join(BASE, "hasil"), exist_ok=True)
    json.dump(d, open(os.path.join(BASE, "hasil", "dataset.json"), "w"), indent=1)
    for r in d["rute"]: print(f"{r['area']:<14}{r['jumlah']:>7}{r['rata']:>9.2f}{r['interval']:>6}")
    for c in d["rantai"]: print(f"FPB({c['a']}, {c['b']}) = {c['hasil']}  ({c['modulo']} modulo)  {c['langkah']}")
    print("FPB semua interval =", d["fpb"], "menit")
