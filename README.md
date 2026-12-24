# Kesit

Excel, SQL, Power BI, Python ve istatistiği Türkçe, kurulum ve hesap olmadan tarayıcıda öğreten ücretsiz uygulamaların ana sayfası: https://kesit.ysfdurak.com/

- [Kesit SQL](https://github.com/ysfdurak/kesit-sql)
- [Kesit Power BI](https://github.com/ysfdurak/kesit-powerbi)
- [Kesit Python](https://github.com/ysfdurak/kesit-python)
- [Kesit İstatistik](https://github.com/ysfdurak/kesit-istatistik)
- [Kesit Excel](https://github.com/ysfdurak/kesit-excel)

**Telefonda tek uygulama:** ana sayfa telefona yüklenir (PWA). Kartlar her uygulamadaki son dersi gösterir, "Devam et" doğrudan o dersi açar; bir kez açılan uygulama internetsiz de çalışır. Uçtan uca denetim: `python3 tests/gezinme/gezinme.py <altı deponun klasörü>`.

**Uçtan uca vaka:** ana sayfadaki "Bir depo vakasını baştan sona çöz" bölümü dört uygulamayı tek bir depo sorusunda birleştirir (SQL → Python → Power BI → İstatistik). Veri, beklenen sonuçlar ve sayfa üreteci: [vaka/depo-kaynak](vaka/depo-kaynak/README.md).

Tek sayfalık statik site; `main` dalından Cloudflare Workers'ta yayınlanır. GitHub Pages eski adresten yönlendirme ve ilerleme aktarımı için açık kalır. Yazı tipleri SIL Open Font License ile dağıtılır (`vendor/fonts`).


**Projeyi anlatırken:** Mülakatta sorulabilecek 10 soru, kısa cevaplar ve verilen kararlar (sorun → karar → bedel): [docs/MULAKAT.md](docs/MULAKAT.md).

## Lisans

Bu proje [PolyForm Shield 1.0.0](LICENSE.md) lisansıyla yayınlanır. Kaynak kodu açıktır, ancak resmi anlamda bir "açık kaynak" lisansı değildir.

- **Serbest:** Kişiler, okullar ve şirketler kendi işlerinde ücretsiz kullanabilir, değiştirebilir ve kendi bilgisayarlarına ya da sunucularına kurabilir. İzin almak gerekmez.
- **Yazılı izin gerekir:** Yazılımı satmak, adını değiştirip ürün gibi sunmak ya da bununla (ücretsiz olsa bile) rakip bir ürün veya hizmet sunmak.
- **Garanti yok:** Yazılım olduğu gibi sunulur. Bağlayıcı olan İngilizce lisans metnidir.
- Üçüncü taraf bileşenler kendi lisanslarına tabidir.
- `projeler/teslimat/kaynak/` klasörü kendi lisansıyla gelir (kod MIT; rapor ve özet sonuçlar, verinin lisansına uygun olarak CC BY-NC-SA 4.0).

Kurumunuzda kullanıyorsanız haber verirseniz sevinirim: kurulumda yardımcı olabilir, kurumunuza özel ihtiyaçları birlikte değerlendirebiliriz. İletişim: iletisim@ysfdurak.com

### License (English)

Released under [PolyForm Shield 1.0.0](LICENSE.md). The source is available, but this is not an OSI "open source" licence.

- **Free:** individuals, schools and companies may use it in their own work, change it and run it on their own computers or servers. No permission needed.
- **Needs written permission:** selling it, rebranding it as a product, or providing a product or service that competes with it (even free of charge).
- **No warranty:** provided as is. The English licence text is binding.
- Third-party components keep their own licences.
- The `projeler/teslimat/kaynak/` folder keeps its own licence (code MIT; report and summary results CC BY-NC-SA 4.0, following the data's licence).

Using it in your organisation? I'd be glad to hear from you: I can help with setup and look at your organisation's needs together. Contact: contact@ysfdurak.com
