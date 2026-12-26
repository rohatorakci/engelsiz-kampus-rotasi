# Ürün Gereksinim Dokümanı (PRD)

## Problem

Harita uygulamaları yaya için çoğunlukla en kısa yolu önerir. Bu yol merdivenden, bozuk
zeminden veya yol çalışmasından geçebilir. Tekerlekli sandalye kullanan bir öğrenci için
merdivenli kısa yol, kullanılamayan bir yoldur ve bunu çoğu zaman merdivenin başına gelince
öğrenir.

Engelsiz Kampüs Rotası, kampüste iki nokta arasındaki yolu kullanıcının hareket durumuna göre
hesaplar. Yeni bir engel bildirildiğinde rotayı buna göre değiştirir.

## Hedef Kitle

- **Tekerlekli sandalye kullananlar:** Merdiven geçilemez, bozuk zemin zorlayıcıdır.
- **Görme engelliler:** Çukur, yol çalışması ve kaldırımdaki araçlar tehlikelidir.
- **Yürüme güçlüğü çekenler:** Merdiven mümkündür ama yorucudur. Yaşlılar ve geçici
  sakatlığı olanlar da bu gruptadır.
- **Engel bildirenler:** Kampüste karşılaştığı engeli haritada işaretlemek isteyen herkes.

İlk sürüm tek bir kampüsü kapsar: **Manisa Celal Bayar Üniversitesi Muradiye Kampüsü**. Neden bu
kampüsün seçildiği ADR-05'te açıklanır.

## Kullanıcı Hikayeleri

1. Tekerlekli sandalye kullanan bir öğrenci olarak, Kütüphane'den İnsan ve Toplum Bilimleri
   Fakültesi'ne merdivensiz yolu görmek istiyorum; böylece yarı yoldan dönmek zorunda kalmam.
2. Yürüme güçlüğü çeken bir ziyaretçi olarak, önerilen yolun en kısa yoldan ne kadar uzun
   olduğunu görmek istiyorum; böylece hangisini seçeceğime karar veririm.
3. Kampüste yürüyen biri olarak, gördüğüm yol çalışmasını haritada işaretlemek istiyorum;
   böylece sonraki kişiler oraya yönlendirilmez.
4. Bir kullanıcı olarak, bana uygun yol yoksa bunu açıkça görmek istiyorum; böylece yanlış
   bir rotaya güvenmem.
5. Kampüs yöneticisi olarak, giderilen engeli kaldırmak istiyorum; böylece harita güncel
   kalır.

## MVP Kapsamı

| No | Özellik | Kabul koşulu | Sorumlu rol |
| --- | --- | --- | --- |
| F1 | Kampüs yol grafı | OpenStreetMap verisinden üretilen graf dosyası repodadır; uygulama açılışta okur. | Algoritma & Backend |
| F2 | Profile göre rota | Aynı iki nokta için tekerlekli sandalye rotası merdivenden geçmez. | Algoritma & Backend |
| F3 | Harita ekranı | Kullanıcı başlangıcı, varışı ve profili seçer; rota, uzunluk ve geçilen engeller görünür. | Frontend |
| F4 | Engel bildirme | Bildirilen engel haritada görünür ve sonraki rota hesabını etkiler. | Veritabanı & API |
| F5 | Engel kaldırma | Yalnızca doğru yönetici anahtarıyla yapılır; yanlış anahtar 401 döner. | Veritabanı & API |
| F6 | Rota yok uyarısı | Uygun yol yoksa rota çizilmez, nedeni Türkçe yazılır. | Frontend + Backend |
| F7 | Algoritma karşılaştırma | Aynı sorguda A* ve Dijkstra'nın gezdiği düğüm sayısı ve süresi yan yana görünür. | Algoritma & Backend |
| F8 | Canlı ürün | Uygulama herkese açık adreste çalışır, `/health` 200 döner, CI yeşildir. | Test, Docker & CI/CD |

### Takvim

| Tarih | Hedef |
| --- | --- |
| 26 Aralık | Konu, PRD, mimari ve çalışan iskelet |
| 27 Aralık | F1, F2, F4 ve ilk canlı sürüm |
| 28 Aralık | F3, F5, F6 ve F7 |
| 29 Aralık | Hata düzeltme, dokümanlar ve demo videosu |
| 30 Aralık | Son kontrol ve teslim |

## Kapsam Dışı

- Adım adım sesli yönlendirme ve telefonun konumunu canlı izleme
- Kamera veya yapay zeka modeliyle engel tanıma
- Mobil uygulama
- Bina içi yol tarifi ve asansör bilgisi
- Üyelik ve kullanıcı hesabı
- Birden fazla kampüs
- Bütün kampüsün zemin ve rampa bilgisinin yerinde toplanması
