# Sistem Mimarisi ve Tasarım

Uygulama Render'da, veritabanı Neon'da çalışır. `main` dalına birleşen kod canlı siteye
kendiliğinden kurulur.

## Sistem Mimarisi

```mermaid
flowchart LR
    Browser["Tarayıcı: HTML, JavaScript, Leaflet"] -->|"JSON"| API["FastAPI"]
    API --> Router["Rota modülü: A* ve Dijkstra"]
    API --> Obstacles["Engel modülü"]
    Router --> Graph[("Kampüs grafı: JSON dosyası")]
    Obstacles --> DB[("PostgreSQL")]
    Obstacles -->|"etkin engeller"| Router
    OSM["OpenStreetMap"] -.->|"bir kez indirilir"| Graph
    Browser -->|"harita görselleri"| Tiles["OpenStreetMap karo sunucusu"]
```

Arayüz ve API tek konteynerde çalışır. Rota modülü web ve veritabanı kodunu tanımaz; grafı,
engelleri ve profili parametre olarak alır.

### Rota hesabı

Yol üzerindeki noktalar düğüm, aralarındaki yol parçaları kenardır. Uzun yollar en fazla 20
metrelik kenarlara bölünür; böylece seçilen nokta ve bildirilen engel yolun doğru yerine düşer.
Merdiven bölünmez, yoksa cezası birden çok kez sayılırdı. Bir kenarın maliyeti metre
cinsindendir:

```text
maliyet = uzunluk + engel cezaları
```

Ceza, kullanıcının o engelden kaçmak için fazladan yürümeyi kabul edeceği mesafedir. Aşağıdaki
değerler başlangıç varsayımıdır, kullanıcılarla ölçülmemiştir.

| Durum | Tekerlekli sandalye | Görme engelli | Yürüme güçlüğü |
| --- | --- | --- | --- |
| Merdiven | geçilemez | +30 m | +150 m |
| Yol çalışması (bildirim) | geçilemez | +200 m | +150 m |
| Çukur (bildirim) | +80 m | +80 m | +50 m |
| Bozuk zemin (bildirim) | +100 m | +30 m | +50 m |
| Kaldırımı kapatan araç (bildirim) | geçilemez | +60 m | +40 m |

**A\* neden doğru sonuç verir?** Sezgisel değer, düğümün varışa kuş uçuşu uzaklığıdır. Cezalar
en az 0 olduğu için bir kenarın maliyeti iki ucu arasındaki kuş uçuşu uzaklıktan küçük olamaz. Sezgisel değer gerçek maliyeti hiç aşmaz ve A\*, Dijkstra ile aynı
maliyette yol bulur. Testler bunu rastgele graflarda Floyd-Warshall ile karşılaştırarak doğrular.

**Karmaşıklık:** İkili yığınla iki algoritmanın da en kötü durumu O((V + E) log V) olur. A\*
varışa doğru ilerlediği için genellikle daha az düğüm gezer.

26 Aralık 2026'da Muradiye grafında (1519 düğüm, 1596 kenar) 500 rastgele nokta çifti denendi.
Tablo, yol bulunan çiftlerde gezilen ortalama düğüm sayısını gösterir:

| Maliyet | Dijkstra | A\* | Azalma |
| --- | --- | --- | --- |
| Yalnızca uzunluk | 734 | 246 | %66 |
| Merdiven geçilemez | 727 | 273 | %62 |
| Merdiven geçilemez, 60 kenar kapalı | 644 | 488 | %24 |

Yol kapandıkça kuş uçuşu tahmin yanıltıcı olur ve A\*'ın üstünlüğü azalır. Bu büyüklükte bir
grafta iki algoritma da bir milisaniyenin altında sonuç verir; fark daha büyük haritalarda
önem kazanır.

Fark seçilen yola da bağlıdır. Tekerlekli sandalye profiliyle bütün bina çiftleri denendiğinde A\*
ortalama %61 daha az düğüm gezdi ve hiçbir çiftte Dijkstra'dan çok gezmedi. Ekrandaki
**Algoritmaları karşılaştır** düğmesi bunu her rota için gösterir. En belirgin örneklerden biri
Rektörlük ile CBÜ Manisa Teknokent arasıdır: Dijkstra 1097, A\* 115 düğüm gezer.

## Veritabanı Şeması (ERD)

```mermaid
erDiagram
    NODES ||--o{ EDGES : "baslangic veya bitis"
    EDGES ||--o{ OBSTACLES : "en yakin kenar"

    NODES {
        int id PK
        float lat
        float lon
    }
    EDGES {
        int id PK
        int from_node FK
        int to_node FK
        float length_m
        boolean is_steps
    }
    OBSTACLES {
        int id PK
        string type
        float lat
        float lon
        string note
        datetime created_at
        datetime resolved_at
    }
```

`OBSTACLES` PostgreSQL tablosudur. `NODES` ve `EDGES` graf dosyasından belleğe okunur (ADR-02).
`resolved_at` boşsa engel
hâlâ yerindedir. Engelin hangi kenara düştüğü kaydedilmez, konumundan hesaplanır. Böylece graf yeniden
üretildiğinde eski bildirimler bozulmaz.

## API Özeti

| Yöntem ve adres | İş | Başarılı | Hata | Durum |
| --- | --- | --- | --- | --- |
| `GET /health` | Uygulama ve veritabanı durumu | 200 | | Çalışıyor |
| `GET /api/campus` | Kampüs adı, sınırları ve binalar | 200 | | Çalışıyor |
| `GET /api/obstacles` | Etkin engeller | 200 | | Çalışıyor |
| `POST /api/obstacles` | Engel bildirme | 201 | 409: 10 m içinde aynı türde engel var, 422: yola 30 m'den uzak veya hatalı veri | Çalışıyor |
| `DELETE /api/obstacles/{id}` | Engeli giderildi olarak işaretleme | 204 | 401: yanlış anahtar, 404: kayıt yok | Çalışıyor |
| `POST /api/routes` | Profile göre rota | 200 | 404: uygun yol yok (nedeniyle), 422: nokta yola 60 m'den uzak, iki nokta aynı veya hatalı veri | Çalışıyor |
| `POST /api/routes/compare` | A\* ve Dijkstra karşılaştırması: gezilen düğümler, 5 ölçümün ortanca süresi | 200 | `POST /api/routes` ile aynı | Çalışıyor |

Veritabanına ulaşılamazsa engel adresleri 503 döner. Rota yine hesaplanır, ancak yanıttaki
`obstacles_available` alanı `false` olur ve ekran bunu kullanıcıya söyler. Engel kaldırma, `X-Admin-Key` başlığındaki
anahtarı `ADMIN_KEY` ortam değişkeniyle karşılaştırır; değişken boşsa kaldırma kapalıdır.

`/health`, veritabanı kapalıyken de 200 döner ve `database` alanında `error` yazar. Harita ve
rota hesabı veritabanı olmadan da çalışabileceği için uygulama bu durumda kapalı sayılmaz.

## Mimari Kararlar (ADR)

### ADR-01: En kısa yolu hazır servis yerine kendimiz hesaplıyoruz

- **Bağlam:** OSRM gibi hazır servisler yaya rotası verebilir. Ancak bildirilen engelleri ve
  bizim profillerimizi bilmezler.
- **Karar:** Dijkstra ve A\* `src/routing/` altında elle yazılır.
- **Gerekçe:** Hazır servisin birkaç adayını puanlamak, adaylar arasında olmayan daha uygun yolu
  kaçırır. Engelleri doğrudan kenar maliyetine katınca graf içindeki en uygun yol bulunur. Ders
  konusu da algoritma tasarımıdır.
- **Bedeli:** Yol verisini kendimiz hazırlarız ve sonuç OpenStreetMap verisinin doğruluğuna
  bağlıdır.

### ADR-02: Yol grafı veritabanında değil, repodaki dosyada durur

- **Bağlam:** Kampüs yolları nadiren değişir ve her rota sorgusunda grafın tamamı gerekebilir.
- **Karar:** Graf `python -m src.routing.build` komutuyla OpenStreetMap'ten bir kez üretilir,
  `src/data/muradiye.json` olarak repoya konur ve açılışta belleğe okunur.
- **Gerekçe:** Uygulama çalışırken dış servise ihtiyaç duymaz, testler hep aynı veriyi kullanır.
- **Bedeli:** Yol değişirse dosyanın yeniden üretilmesi ve yeni sürüm çıkılması gerekir.

### ADR-03: Canlıda Neon PostgreSQL, yerelde isteğe bağlı SQLite

- **Bağlam:** Render'ın ücretsiz web servisi uykuya geçince yerel dosyalar silinir, ücretsiz
  PostgreSQL veritabanı da 30 gün sonra kapanır. Değerlendirme teslimden sonra yapılacaktır.
- **Karar:** Uygulama Render'da, veritabanı Neon'un ücretsiz planında çalışır. `DATABASE_URL`
  boşsa SQLite kullanılır.
- **Gerekçe:** Bildirilen engeller uygulama yeniden başlayınca kaybolmaz. Bilgisayarında Docker
  olmayan üye de projeyi çalıştırabilir.
- **Bedeli:** İki veritabanı arasında fark olabilir. Bu yüzden CI, uygulamayı PostgreSQL ile de
  başlatıp denetler.

### ADR-04: Arayüz ayrı bir React projesi değil, FastAPI'nin sunduğu sade sayfadır

- **Bağlam:** Tek ekran var ve geliştirme süresi beş gündür.
- **Karar:** HTML, CSS, JavaScript ve Leaflet kullanılır; derleme adımı yoktur. Leaflet, unpkg
  adresinden bütünlük koduyla (SRI) yüklenir.
- **Gerekçe:** Tek konteyner, tek canlı adres ve daha basit bir CI yeterlidir.
- **Bedeli:** Ekran sayısı artarsa kod düzeni zorlaşır ve bu karar yeniden değerlendirilir.

### ADR-05: İlk kampüs Muradiye

- **Bağlam:** Muradiye Kampüsü ile Hasan Ferdi Turgutlu Teknoloji Fakültesi arasında seçim
  yapılacaktı. Rota kalitesi OpenStreetMap'teki yol verisine bağlıdır. 26 Aralık 2026'da iki
  bölgenin verisi sayıldı:

| Ölçüm | Muradiye | Turgutlu |
| --- | --- | --- |
| Yaya yolu (`footway`) | 7,6 km | 0 |
| Merdiven (`steps`) | 11 | 0 |
| Kavşak | 219 | 28 |
| Yol ağı | Tek parça | 4 kopuk parça |

- **Karar:** Muradiye Kampüsü kullanılır.
- **Gerekçe:** Merdivenli ve merdivensiz seçeneklerin birlikte bulunması, profiller arasındaki
  farkı gösterebilmek için gereklidir. Turgutlu verisinde ayrı yaya yolu ve merdiven yoktur.
- **Bedeli:** Muradiye'de de 175 yoldan yalnızca birinde zemin bilgisi vardır, rampa bilgisi hiç
  yoktur. Bu yüzden bozuk zemin haritadan okunmaz, kullanıcı bildirimiyle eklenir. Arayüz bu
  bilginin eksik olabileceğini kullanıcıya söyler.
