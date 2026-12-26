# Test ve Kalite Güvencesi Raporu

## Test Stratejisi

- **Birim testleri:** Dış bağımlılığı olmayan kod tek başına denenir. En önemli hedef rota
  algoritmasıdır.
- **Entegrasyon testleri:** API adresleri FastAPI'nin test istemcisiyle çağrılır; durum kodu ve
  dönen veri birlikte kontrol edilir.
- **Konteyner denetimi:** CI, uygulamayı Docker Compose ile PostgreSQL'e bağlı başlatır ve
  `/health` yanıtında veritabanının çalıştığını doğrular.

Rota algoritması için yazılacak testler:

1. A* ve Dijkstra rastgele graflarda aynı maliyeti bulur.
2. Tekerlekli sandalye rotası, daha uzun olsa bile merdivenden geçmez.
3. Yeni bir engel bildirilince rota değişir.
4. Uygun yol yoksa rota yerine açık bir hata döner.

## Çalıştırma Komutları

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

## Test Sonuçları

26 Aralık 2026, yerel çalıştırma (Windows 11, Python 3.13):

| Denetim | Sonuç |
| --- | --- |
| `pytest` | 7 testin 7'si geçti |
| `ruff check` | Hata yok |
| GitHub Actions | Henüz çalışmadı, repo açılınca eklenecek |

Yazılan testler ayarları, `/health` adresini (veritabanı açıkken ve kapalıyken) ve ana sayfayı
kapsar. Rota algoritması henüz yazılmadığı için testi de yoktur.

## Bilinen Kısıtlar

- Birim ve entegrasyon testleri SQLite kullanır. PostgreSQL yalnızca CI'daki konteyner
  denetiminde sınanır.
- Docker kurulumu yerelde denenmedi, ilk kez CI'da çalışacak.
- Arayüz için otomatik test yoktur, elle kontrol edilir.
