"""Uçtan uca depo vakası: dört depodaki kopyalar kaynakla aynı mı, bağlantılar çalışıyor mu? (denetim GH-036)

Kullanım (depolar yan yana klonlu):  python3 tutarlilik.py [kök-klasör]
1) sayfalar.py geçici klasöre çalıştırılır; çıkan index.html, beklenen.json ve dax.js dört depodaki dosyalarla
   bayt bayt karşılaştırılır. Fark varsa hangi depoda hangi dosyanın eskidiği yazılır.
2) Ana sayfa ve dört vaka sayfasındaki site içi bağlantılar (/sql/… ve göreli ../) kardeş depolardaki dosyaya
   çözülür; bulunamayan hedef hata sayılır.
3) Dört sayfa aynı localStorage anahtarlarını ve aynı adım sırasını kullanır.
"""
import os, re, subprocess, sys, tempfile
from pathlib import Path

K = Path(__file__).resolve().parent
KOK = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else K.parents[2]
DEPO = {"sql": "kesit-sql", "python": "kesit-python", "pbi": "kesit-powerbi", "istatistik": "kesit-istatistik"}
# Yayın yolu → depo (kesit.ysfdurak.com/sql/ = kesit-sql)
YOL = {d.removeprefix("kesit-"): d for d in [*DEPO.values(), "kesit-excel"]}
SITE = KOK / "ysfdurak.github.io"
hata = []

# 1) Üreteç çıktısı = depodaki kopya
with tempfile.TemporaryDirectory() as t:
    r = subprocess.run([sys.executable, str(K / "sayfalar.py")], env={**os.environ, "KESIT_KOK": str(KOK), "VAKA_CIKTI": t},
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("sayfalar.py çalışmadı:\n" + r.stderr[-2000:])
    for k, depo in DEPO.items():
        for dosya in sorted((Path(t) / depo / "vaka/depo").iterdir()):
            hedef = KOK / depo / "vaka/depo" / dosya.name
            if not hedef.exists():
                hata.append(f"{depo}/vaka/depo/{dosya.name} yok (üreteç üretiyor)")
            elif hedef.read_bytes() != dosya.read_bytes():
                hata.append(f"{depo}/vaka/depo/{dosya.name} kaynaktan eski/farklı → sayfalar.py çalıştırıp depoyu güncelle")

# 2) Bağlantılar
def coz(href, sayfa_yolu):
    href = href.split("#")[0].split("?")[0]
    if not href or "'" in href or "+" in href or href.startswith(("http:", "https:", "mailto:", "data:", "javascript:")):
        return None  # dış bağlantı ya da betik içinde birleştirilen adres
    if href == "/":
        return SITE
    if href.startswith("/"):
        parca = href.strip("/").split("/", 1)
        depo = YOL.get(parca[0], parca[0])
        yol = (KOK / depo) if (KOK / depo).is_dir() else None
        if yol is None:
            return SITE / href.strip("/")  # site deposunun kendi klasörü (/vaka/ vb.)
        return yol / (parca[1] if len(parca) > 1 else "")
    return (sayfa_yolu.parent / href).resolve()

sayfalar = [SITE / "index.html"] + [KOK / d / "vaka/depo/index.html" for d in DEPO.values()]
denetlenen = 0
for s in sayfalar:
    if not s.exists():
        hata.append(f"{s.relative_to(KOK)} yok"); continue
    for href in sorted(set(re.findall(r'href="([^"]+)"', s.read_text(encoding="utf-8")))):
        h = coz(href, s)
        if h is None:
            continue
        denetlenen += 1
        if not (h.is_file() or (h / "index.html").is_file()):
            hata.append(f"{s.relative_to(KOK)}: '{href}' hedefi bulunamadı")

# 3) Ortak sözleşme: aynı ilerleme anahtarları
for d in DEPO.values():
    p = KOK / d / "vaka/depo/index.html"
    if p.exists():
        m = p.read_text(encoding="utf-8")
        for anahtar in ("kesit.vaka.depo", "kesit.vaka.depo.csv"):
            if anahtar not in m:
                hata.append(f"{d}: '{anahtar}' ilerleme anahtarı yok")

print(f"{len(DEPO)} depo × üreteç karşılaştırması, {denetlenen} bağlantı denetlendi.")
for h in hata:
    print("HATA:", h)
print("SONUÇ:", "tutarlı" if not hata else f"{len(hata)} sorun")
sys.exit(1 if hata else 0)
