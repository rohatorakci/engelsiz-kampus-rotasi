# Yapay Zeka Kullanım ve Hata Günlüğü

Bu dosya yaşanan olaylardan yazılır. Her üye kendi deneyimini aynı gün ekler, olmamış bir hata
veya sonuç yazılmaz.

## Kullanılan YZ Araçları

| Araç | Kullanan | Ne için |
| --- | --- | --- |
| Claude Code | Süleyman Rohat Orakçı | Ödev analizi, konu seçimi, proje iskeleti ve ilk dokümanlar |
| Antigravity (Gemini), Claude | Murat Durmuş Erol | Profil ceza modülü, birim testleri, PR inceleme ve kod kontrolü |
| OpenAI Codex | Tuncay Per | Teslim dosyası testleri, test raporu ve CI rozeti |
| Claude Code | Burak Arap | Demo videosu senaryosu ve senaryodaki rotaların denenmesi |
| Claude | Didem Deniz Demiralp | Yardım sayfası ve testleri |

Diğer üyeler kullandıkları aracı buraya ekler.

## Başarılı Prompt Örnekleri

### 1. Seçimi gerekçesiyle araca bırakmak (26 Aralık 2026)

- **Prompt:** "Ana kampüsü ya da Hasan Ferdi Turgutlu Teknoloji Fakültesi'ni seçebilirsin,
  hangisi daha uygunsa."
- **Sonuç:** Claude Code tahmin yürütmek yerine iki bölgenin OpenStreetMap verisini indirip
  yolları, merdivenleri ve bağlantıları saydı. Turgutlu'da hiç yaya yolu olmadığı görüldü ve
  Muradiye seçildi (ADR-05).
- **Ek kazanç:** Aynı sayım zemin bilgisinin neredeyse hiç girilmediğini gösterdi. Zemin
  katsayısına dayanan ilk maliyet formülü kod yazılmadan düzeltildi.

### 2. Mimari dokümanı ve kural dosyasını birlikte bağlam vermek (26 Aralık 2026)

- **Prompt:** `AGENTS.md` ve `docs/02_ARCHITECTURE.md` dosyalarını referans göstererek
  `src/routing/profiles.py` içinde `penalty(profile, kind)` fonksiyonunu ve
  `tests/test_profiles.py` testlerini yazmasını istemek.
- **Sonuç:** Ceza tablosundaki 15 değerin tamamı, geçilemez durumlar için `math.inf` ve
  bilinmeyen girdiler için `ValueError` kontrolü mimariye birebir uygun üretildi.
  `src/routing/` altında dış bağımlılık (web veya veritabanı) kullanılmadı; 24 birim testi,
  `ruff` ve CI ilk seferde geçti.
- **Ek kazanç:** Kod yazmadan önce `main` dalındaki güncel PR'lar (#6 ve #7) kontrol edildiği
  için zaten eklenmiş olan `src/routing/__init__.py` dosyasında gereksiz çakışma yaşanmadı.

### 3. Teslim dosyasını otomatik denetlemek (Tuncay Per, 27 Aralık 2026)

- **İstek özeti:** GitHub'da bana verilen görevleri bulup tamamlamasını Codex'ten istedim.
  [3 numaralı görev](https://github.com/rohatorakci/engelsiz-kampus-rotasi/issues/3),
  `SUBMISSION.json` için hangi kontrollerin yapılacağını belirtiyordu.
- **Uygulama:** Codex, `tests/test_submission.py` dosyasına yedi test ekledi. İki test
  zorunlu alanları ve beş ekip üyesinin bilgilerini kontrol ediyor. Diğer beş test,
  her adres alanını ayrı ayrı denetliyor. Böylece `localhost` veya `127.0.0.1` içeren
  bir adres testi geçemezken henüz hazır olmayan demo bağlantısı için kullanılan
  `DOLDURULACAK` değeri kabul ediliyor.
- **Sonuç:** Ruff kontrolleri ve 112 testin tamamı geçti. [PR #12'nin CI koşusunda](https://github.com/rohatorakci/engelsiz-kampus-rotasi/actions/runs/52167463982)
  Docker denetimi de başarılı oldu.

## YZ Hataları ve İnsan Müdahalesi

### 1. Konu önerisinde isteği yanlış anlama (26 Aralık 2026)

- **Ne oldu:** Derste EKG işlendiğini söyleyip sağlık alanında bir konu istedik. Araç bunu
  EKG projesi isteği sandı ve ayrıntılı bir EKG uygulaması önerdi.
- **Nasıl fark edildi:** Öneriyi okuyunca konunun derste zaten yapıldığını gördük.
- **Düzeltme:** EKG ve beyin sinyalini elediğimizi açıkça yazdık, yeni seçenekler istedik.
- **Ders:** İstek yazarken ne istemediğimizi de belirtiyoruz.

### 2. Dosyaları yanlış klasöre yazma (26 Aralık 2026)

- **Ne oldu:** Araç iskeleti kurarken Docker, CI ve kural dosyalarını iç içe ikinci bir proje
  klasörüne yazdı. İlk taşıma denemesinde `ci.yml` yine yanlış yerde kaldı.
- **Nasıl fark edildi:** Araç, komutlardan sonra dosya listesini kontrol ederken gördü. Fark
  edilmeseydi GitHub Actions hiç çalışmayacaktı.
- **Düzeltme:** Dosyalar kök dizine taşındı, boş klasör silindi.
- **Ders:** YZ dosya oluşturduktan sonra dizin yapısını kontrol ediyoruz.

### 3. Veriye bakmadan örnek senaryo yazma (26 Aralık 2026)

- **Ne oldu:** Araç, PRD'ye merdivensiz rota örneği olarak Kütüphane ile İnsan ve Toplum
  Bilimleri Fakültesi arasını yazdı. Demo videosu görevine de aynı örneği koydu.
- **Nasıl fark edildi:** Algoritma gerçek harita verisiyle denenince bu iki bina arasında
  merdivenli ve merdivensiz yolun aynı olduğu görüldü (ikisi de 366 m). Videoda profil farkı
  hiç görünmeyecekti.
- **Düzeltme:** Bütün bina çiftleri karşılaştırıldı. Örnek, en kısa yolun 545 m, merdivensiz
  yolun 1214 m olduğu Yurt Yemekhanesi ile Öğrenci Sosyal Tesisleri olarak değiştirildi.
- **Ders:** YZ'nin yazdığı örnek senaryoları gerçek veriyle denemeden dokümana almıyoruz.

### 4. Çalışmayan kurulum adımı (26 Aralık 2026)

- **Ne oldu:** Araç, iskelette `.env.example` dosyasını `.env` olarak kopyalamamızı yazdı. Ancak
  Docker olmadan çalıştırınca uygulama bu dosyayı hiç okumuyordu.
- **Nasıl fark edildi:** Yönetici anahtarı eklenirken ayarın uygulamaya nasıl ulaştığı izlendi.
- **Düzeltme:** Çalıştırma komutuna `--env-file .env` eklendi ve gerçek sunucuda denendi.
- **Ders:** Kurulum adımlarını yazıldığı gibi, baştan sona deniyoruz.

## Burak Arap'ın Deneyimi

### Demodaki engelin yerini önceden denemek (28 Aralık 2026)

- **Prompt:** Ekip mesajındaki görev listesini yapıştırıp "gerekenleri yapıp doğru repoya pushları
  yolla" dedim.
- **Sonuç:** Claude Code senaryoyu yazmadan önce rota sayılarını canlı sitenin API'sinden
  kontrol etti, engel sahnelerini de canlı veriyi kirletmemek için yerel kopyada denedi.
- **Ne fark edildi:** Engelin yeri sonucu çok değiştiriyor. Tekerlekli sandalye rotasının
  ortasına yol çalışması bildirilince yol 1214 m'den yalnızca 1252 m'ye çıkıyor, başlangıcın
  hemen yanına bildirilince 1641 m oluyor.
- **Ders:** Demoda göstereceğimiz adımları kayıttan önce deniyoruz.

## Didem Deniz Demiralp'in Deneyimi

### Eksik istek yüzünden yanlış projeye bakma (28 Aralık 2026)

- **Prompt:** İlk mesajımda yalnızca projemin Git'te olduğunu ve ona bakmasını yazdım, hangi repo
  olduğunu belirtmedim.
- **Ne oldu:** Claude başka bir ders projemin reposunu inceledi ve onun için öneriler hazırladı.
- **Nasıl fark edildi:** Yanıtta bu projeyle ilgisi olmayan ekranlar anlatılıyordu.
- **Düzeltme:** [2 numaralı görevin](https://github.com/rohatorakci/engelsiz-kampus-rotasi/issues/2)
  bağlantısını gönderdim. Claude görevi, `AGENTS.md` ve PRD'yi okuyup yardım sayfasını yazdı.
  Profil açıklamalarını `src/routing/profiles.py` dosyasındaki ceza değerlerine göre hazırladı.
- **Ders:** İlk mesajda repo veya görev bağlantısını veriyoruz.
