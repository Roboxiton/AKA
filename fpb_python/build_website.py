"""Membuat situs/index.html: satu berkas mandiri (data hasil benchmark Python disisipkan), bisa dibuka dengan klik dua kali."""
import json, os
B = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: open(os.path.join(B, *p), encoding="utf-8").read()
data = {"hasil": json.loads(rd("hasil", "hasil_python.json")), "dataset": json.loads(rd("hasil", "dataset.json"))}
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
html = rd("situs", "template.html").replace("__DATA__", js)
open(os.path.join(B, "situs", "index.html"), "w", encoding="utf-8").write(html)
print("situs/index.html", len(html) // 1024, "KB")
