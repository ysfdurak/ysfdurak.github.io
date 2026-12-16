#!/usr/bin/env python3
"""Ana sayfadaki uygulama kartlarının küçük görselleri: kardeş depolardaki ekran görüntülerinden kart/*.webp üretir.

Neden: kartlar 1280 px'lik PNG'leri (100-160 KB) doğrudan gösteriyordu; telefonda en geç çizilen öğe ilk karttı
(gece istemci ölçümü, 16 Aralık 2026: LCP 4384 ms, bütçe 4000 ms).

  python3 tools/kart-gorseli.py <kök>            üret (depolar <kök> altında yan yana; Pillow ister)
  python3 tools/kart-gorseli.py <kök> --kontrol  kaynak ekran görüntüsü değişmiş ama kart yenilenmemişse düşer (CI)
"""
import hashlib
import json
import sys
from pathlib import Path

KART = Path(__file__).resolve().parent.parent / "kart"
KAYNAK = {"sql": "kesit-sql/ekran/alistirma.png", "powerbi": "kesit-powerbi/ekran/rapor.png",
          "python": "kesit-python/ekran/alistirma.png", "istatistik": "kesit-istatistik/ekran/vaka.png",
          "excel": "kesit-excel/docs/ekran/karsilama.png"}
EN, BOY = 800, 500   # kart 16:10, sol üstten kırpılır (.shot: object-fit:cover; object-position:top left)


def uret(kok: Path) -> None:
    from PIL import Image
    KART.mkdir(exist_ok=True)
    for ad, yol in KAYNAK.items():
        g = Image.open(kok / yol).convert("RGB")
        en = min(g.width, round(g.height * EN / BOY))
        g.crop((0, 0, en, round(en * BOY / EN))).resize((EN, BOY), Image.LANCZOS).save(KART / f"{ad}.webp", quality=78, method=6)
        print(ad, (KART / f"{ad}.webp").stat().st_size // 1024, "KB")


def main() -> int:
    kok = Path(sys.argv[1])
    ozet = {ad: hashlib.sha256((kok / yol).read_bytes()).hexdigest() for ad, yol in KAYNAK.items()}
    kayit = KART / "kaynak.json"
    if "--kontrol" in sys.argv:
        eski = json.loads(kayit.read_text())
        fark = [ad for ad in KAYNAK if eski.get(ad) != ozet[ad] or not (KART / f"{ad}.webp").exists()]
        if fark:
            print("Kart görseli eski: " + ", ".join(fark) + " → python3 tools/kart-gorseli.py <kök>")
        else:
            print("Kart görselleri güncel")
        return 1 if fark else 0
    uret(kok)
    kayit.write_text(json.dumps(ozet, indent=1) + "\n")
    return 0


sys.exit(main())
