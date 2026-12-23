# Durum

Bu tablo projenin şu anki gerçek durumudur; ayrıntı `docs/` altındaki proje rehberindedir.
Her sürümde ya da doğrulamada güncellenir; `tools/durum-kontrol.mjs` CI'da tutarlılığını denetler (şablon: ysfdurak.com/sablonlar/durum).

| Alan | Değer |
|---|---|
| **Sürüm** | sürüm numarası yok, yayın tarihleri sürüm notlarında / commit geçmişinde |
| **Son doğrulama** | 2026-12-24 · ana sayfa telefona yüklenebilir: tek simge, beş kart, "Devam et" doğrudan son dersi açar, açılmış uygulamalar çevrimdışı çalışır (`tests/gezinme`: altı depo tek adres altında, telefon boyutu) · önceki: 2026-12-16 · kart görselleri 800 px WebP: yerel telefon ölçümünde ilk açılış (LCP) 3,90 → 2,25 sn, aktarım 829 → 275 KB · önceki: 2026-12-15 · yeni adrese geçiş: yönlendirme, ilerleme aktarımı ve çevrimdışı açılış Chrome'da denendi · önceki: 2026-12-08 · telefonda (dokunmatik) yol ve vaka bağlantıları en az 44 px dokunma hedefi; 390 px'te yatay taşma yok · önceki: 2026-12-01 · GitHub proje denetim kaydı (GH-001…038) gözden geçirmesi, CI yeşil |
| **Test** | Depo vakası tutarlılık ve bağlantı denetimi (`vaka-tutarlilik.yml`); ortak gezinme uçtan uca (`gezinme.yml`) |
| **Demo** | https://kesit.ysfdurak.com/ |
| **Yayın** | Cloudflare Workers (`wrangler.jsonc`), `main` dalından otomatik. GitHub Pages açık kalır: eski adresten yönlendirme ve ilerleme aktarımı (`tasima.js`) oradan çalışır |
| **Bilinen sınır** | Vaka dört depoya dağılmış; kopyalar haftalık denetlenir. |
| **Sonraki adım** | Belirli bir iş yok; haftalık güncellik taramasında gözden geçirilir. |

Commit bilgisi bilerek bu tabloda yok: belge kendi commit'ini yazamaz; doğrulanan commit, CI çalıştırmasının özetinde görünür.
