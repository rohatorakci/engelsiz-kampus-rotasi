# Demo Videosu Senaryosu

Planlanan süre: **4 dakika 15 saniye**. Çekilen video: [3 dakika 27 saniye](https://youtu.be/ddK0NLmcMJM). Canlı adres: https://engelsiz-kampus-rotasi.onrender.com

## Kayıttan önce

- Siteyi kayıttan birkaç dakika önce açın. Ücretsiz sunucu uykudaysa ilk açılış yaklaşık bir dakika sürer.
- Haritada eski bir engel bildirimi kalmadığını kontrol edin.
- Sol panel küçük ekranda (1366×768) sığmaz; sonucu göstermek için sayfayı kaydırın.
- Ayrı sekmelerde GitHub Actions koşusunu ve proje klasörlerini hazır tutun.
- YZ aracını (Claude Code) bu projenin açık olduğu bir konuşmayla hazır tutun. Ekranda şifre,
  veritabanı adresi, yönetici anahtarı veya başka konuşmalar görünmesin.
- Sahne 3 ve 4'te bildirilen engeller canlı veritabanında kalır. Kayıttan sonra (ve yeniden çekim
  öncesinde) yönetici anahtarıyla kaldırılmalıdır: haritada engele dokunun, anahtarı girin,
  **Haritadan kaldır** deyin. Anahtarı ekranda göstermeyin.

## Senaryo

| Süre | Ekranda gösterilecek | Söylenecek cümle |
| --- | --- | --- |
| **1. Açılış** | | |
| 0:00–0:20 | Adres çubuğunda canlı adres, ardından harita | "Bu, Engelsiz Kampüs Rotası. Muradiye Kampüsü'nde herkese kendi durumuna uygun yolu gösteriyor. Şu an canlı adresteyiz." |
| **2. En kısa yol herkese uygun değil** | | |
| 0:20–0:40 | Nereden: Yurt Yemekhanesi, Nereye: Öğrenci Sosyal Tesisleri, profil: Görme engelli, **Rota bul** | "Yurt Yemekhanesi'nden Sosyal Tesisler'e en kısa yol 545 metre. Ama üzerinde 4 merdiven var." |
| 0:40–1:05 | Profili **Tekerlekli sandalye** yapın, **Rota bul** | "Tekerlekli sandalye için aynı yol kullanılamaz. Uygulama 1214 metrelik, hiç merdiveni olmayan bir rota veriyor." |
| **3. Engel bildirince rota değişiyor** | | |
| 1:05–1:30 | **Engel bildir**, Ne var: Yol çalışması, **Yerini haritadan seç**, rotanın Yurt Yemekhanesi'nden çıktığı ilk parçaya dokunun | "Yolda bir çalışma gördüğümüzü düşünelim. Haritada yerini işaretleyip bildiriyoruz." |
| 1:30–1:50 | **Bildir**; rota kendiliğinden yenilenir (1641 m) | "Rota hemen yeniden hesaplandı. Artık çalışmanın etrafından dolaşıyor: 1641 metre." |
| **4. Uygun yol yoksa** | | |
| 1:50–2:10 | Nereden: E Blok, Nereye: Kütüphane, **Rota bul** | "Şimdi E Blok'tan Kütüphane'ye gidelim. Tekerlekli sandalye rotası hazır." |
| 2:10–2:35 | **Yerini haritadan seç**, haritayı **−** ile bir kez uzaklaştırın (yoksa yolun başı üstteki kutunun altında kalır), A işaretinden çıkan ilk yol parçasına dokunun, **Bildir**; uyarı görünür | "E Blok'un önündeki yol kapanınca uygulama uydurma bir rota çizmiyor, 'bildirilen engel yolu kapatıyor' diyor." |
| **5. Algoritma karşılaştırma** | | |
| 2:35–2:55 | Nereden: Rektörlük, Nereye: CBÜ Manisa Teknokent, **Rota bul**, **Algoritmaları karşılaştır** | "Rotayı kendi yazdığımız A* buluyor. Aynı soruyu Dijkstra'ya da soruyoruz." |
| 2:55–3:10 | **Dijkstra noktaları** düğmesi, ardından haritayı **−** ile bir kez uzaklaştırın | "Dijkstra her yöne bakarak 1097 nokta geziyor." |
| 3:10–3:25 | **A\* noktaları** düğmesi | "A* hedefe doğru ilerliyor ve sadece 115 nokta geziyor. İkisi de aynı uzunlukta yolu buluyor." |
| **6. CI/CD** | | |
| 3:25–3:40 | GitHub Actions'ta yeşil koşu | "Her değişiklikte testler otomatik çalışıyor. Ana dala birleşen kod canlı siteye kendiliğinden kuruluyor." |
| **7. Proje yapısı ve YZ** | | |
| 3:40–3:50 | `src/`, `tests/`, `docs/` klasörleri | "Kod, testler ve dokümanlar ayrı klasörlerde." |
| 3:50–4:05 | Claude Code penceresi: projeyle ilgili bir istek ve aracın yaptığı değişiklik | "Projeyi yapay zeka araçlarıyla geliştirdik: Claude Code, OpenAI Codex ve Antigravity. Burada Claude Code ile çalışırken görüyorsunuz." |
| 4:05–4:15 | `docs/03_AI_WORKFLOW.md` | "Araçların yaptığı hataları ve nasıl düzelttiğimizi de bu günlüğe yazdık." |

## `SUBMISSION.json` zaman damgaları

| Alan | Sahne | Videodaki zaman |
| --- | --- | --- |
| `live_product_walkthrough` | 1. Açılış | 00:00 |
| `core_logic_and_error_case` | 2–4. Rota, engel bildirme, yol yok uyarısı | 00:24 |
| `ci_cd_and_ai_workflow` | 6–7. CI/CD ve YZ kullanımı | 02:15 |

## Çekilen videonun akışı

Çekimde bekleme süreleri kısaldı; problem anlatımı, yardım sayfası, `/health`, mimari doküman ve
kapanış sahneleri eklendi.

| Zaman | Sahne |
| --- | --- |
| 00:00 | Canlı adres ve çözülen problem |
| 00:24 | En kısa yol ve tekerlekli sandalye rotası |
| 00:45 | Engel bildirme ve rotanın değişmesi |
| 01:02 | Uygun yol yoksa çıkan uyarı |
| 01:19 | Yardım sayfası |
| 01:29 | A* ve Dijkstra karşılaştırması |
| 02:06 | `/health` adresi |
| 02:15 | GitHub Actions'ta yeşil koşu ve iki iş |
| 02:38 | Klasörler ve mimari doküman |
| 02:56 | Claude Code penceresi ve YZ günlüğü |
| 03:18 | Kapanış |
