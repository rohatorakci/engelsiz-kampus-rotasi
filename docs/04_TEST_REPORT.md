# Test ve Kalite Güvencesi Raporu

## Test Stratejisi

- **Birim testleri:** Dış bağımlılığı olmayan kod tek başına denenir. En önemli hedef rota
  algoritmasıdır.
- **Entegrasyon testleri:** API adresleri FastAPI'nin test istemcisiyle çağrılır; durum kodu ve
  dönen veri birlikte kontrol edilir.
- **Konteyner denetimi:** CI, uygulamayı Docker Compose ile PostgreSQL'e bağlı başlatır ve
  `/health` yanıtında veritabanının çalıştığını doğrular.

Rota algoritması testleri (`tests/test_search.py`):

1. Rastgele graflarda A* ve Dijkstra sonuçları Floyd-Warshall ile karşılaştırılır.
2. Merdiven geçilemezse uzun yol seçilir. Ceza uygulanırsa rota ancak ceza dolanmanın
   ek maliyetini aştığında değişir.
3. Yol yoksa `None`, başlangıç ve hedef aynıysa boş rota beklenir. Kenar uzunluğundan
   düşük maliyetler reddedilir.
4. Kampüs grafında A* aynı maliyete daha az düğüm gezerek ulaşır. Testler ayrıca
   rota kenarlarının ardışık düğümleri bağladığını doğrular.

## Çalıştırma Komutları

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

## Test Sonuçları

28 Aralık 2026, beş üyenin işi birleştikten sonra yerel çalıştırma (Windows 11, Python 3.13):

| Denetim | Sonuç |
| --- | --- |
| `pytest` | 116 testin tamamı geçti, 1 uyarı |
| `ruff check` | Hata yok |
| `ruff format --check` | 34 dosyanın biçimi uygun |
| GitHub Actions | [İlk başarılı koşu](https://github.com/rohatorakci/engelsiz-kampus-rotasi/actions/runs/51955925303) |

Toplama `SUBMISSION.json` içindeki zorunlu alanları, ekip bilgilerini ve adresleri
denetleyen 7 test dahildir. Uyarı, Starlette test istemcisinin `httpx` desteğini
gelecekte kaldıracak olmasından kaynaklanır.

## Bilinen Kısıtlar

- Birim ve entegrasyon testleri SQLite kullanır. PostgreSQL yalnızca CI'daki konteyner
  denetiminde sınanır.
- Docker Compose kurulumu CI'da başarıyla denendi. Bu yerel çalıştırmada Docker sınanmadı.
- Arayüz için otomatik test yoktur, elle kontrol edilir.
