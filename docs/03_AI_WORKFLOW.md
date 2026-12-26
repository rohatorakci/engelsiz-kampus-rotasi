# Yapay Zeka Kullanım ve Hata Günlüğü

Bu dosya yaşanan olaylardan yazılır. Her üye kendi deneyimini aynı gün ekler, olmamış bir hata
veya sonuç yazılmaz.

## Kullanılan YZ Araçları

| Araç | Kullanan | Ne için |
| --- | --- | --- |
| Claude Code | Süleyman Rohat Orakçı | Ödev analizi, konu seçimi, proje iskeleti ve ilk dokümanlar |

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
