# Yapay Zeka Kullanım ve Hata Günlüğü

Bu dosya yaşanan olaylardan yazılır. Her üye kendi deneyimini aynı gün ekler, olmamış bir hata
veya sonuç yazılmaz.

## Kullanılan YZ Araçları

| Araç | Kullanan | Ne için |
| --- | --- | --- |
| Claude Code | Süleyman Rohat Orakçı | Ödev analizi, konu seçimi, proje iskeleti ve ilk dokümanlar |
| Antigravity (Gemini) | Murat Durmuş Erol | Görev takibi, PR inceleme, profil ceza modülü ve birim testleri |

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

### 2. Görev, PR ve güncel kod durumunu birlikte kontrol ettirmek (26 Aralık 2026)

- **Prompt:** "bu projede bana düşen görevler ve istekler neler"
- **Sonuç:** Antigravity (Gemini) yalnızca repodaki dokümanlara bakmakla kalmayıp açık GitHub
  issue ve PR'larını da taradı. Önce PR #6, sonra PR #7'nin birleştirilmesi gerektiğini ve
  Issue #1'de istenen `src/routing/__init__.py` dosyasının PR #6 ile zaten eklendiğini fark
  ederek gereksiz değişiklik yapmadan `src/routing/profiles.py` ile 15 ceza değerinin tamamını
  kapsayan 24 birim testi (`tests/test_profiles.py`) yazdı; `ruff`, `pytest` ve CI ilk denemede
  yeşil geçti.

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
