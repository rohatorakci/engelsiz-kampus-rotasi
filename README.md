# Engelsiz Kampüs Rotası

[![CI](https://github.com/rohatorakci/engelsiz-kampus-rotasi/actions/workflows/ci.yml/badge.svg)](https://github.com/rohatorakci/engelsiz-kampus-rotasi/actions/workflows/ci.yml)

## Proje Özeti

Kampüste iki nokta arasındaki en uygun yaya yolunu, kullanıcının hareket durumuna göre bulan web
uygulamasıdır. Tekerlekli sandalye, görme engelli ve yürüme güçlüğü profilleri vardır. Merdiven
ve yol çalışması gibi engeller, kendi yazdığımız A* algoritmasında yol maliyetine katılır.

**Neler yapılabilir?** Profile göre rota bulma, haritadan engel bildirme, giderilen engeli yönetici
anahtarıyla kaldırma ve A* ile Dijkstra'nın gezdiği noktaları karşılaştırma.

## Canlı Erişim

- **Canlı Uygulama:** https://engelsiz-kampus-rotasi.onrender.com
- **Health Check:** https://engelsiz-kampus-rotasi.onrender.com/health
- **Demo Videosu:** https://youtu.be/ddK0NLmcMJM

Ücretsiz sunucu uyku modundaysa ilk açılış yaklaşık bir dakika sürebilir.

## Kurulum ve Çalıştırma

Önce `.env.example` dosyasını `.env` adıyla kopyalayın. Engel kaldırmayı deneyecekseniz `ADMIN_KEY`
değerini doldurun, diğer değerler boş kalabilir.

### Docker ile

```bash
docker compose up --build
```

### Docker olmadan (Python 3.13)

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS ve Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn src.main:app --reload --env-file .env
```

Uygulama iki durumda da http://localhost:8000 adresinde açılır. API adresleri
http://localhost:8000/docs sayfasından denenebilir. `DATABASE_URL` verilmezse yerel SQLite dosyası
kullanılır.

### Testler

```bash
ruff check .
ruff format --check .
pytest
```

## Dokümanlar

- [Ürün gereksinimleri](docs/01_PRD.md)
- [Mimari ve kararlar](docs/02_ARCHITECTURE.md)
- [YZ kullanım günlüğü](docs/03_AI_WORKFLOW.md)
- [Test raporu](docs/04_TEST_REPORT.md)
- [Çalışma kuralları](AGENTS.md)

## Ekip

| Üye | GitHub |
| --- | --- |
| Süleyman Rohat Orakçı | [@rohatorakci](https://github.com/rohatorakci) |
| Murat Durmuş Erol | [@Qwnstriker](https://github.com/Qwnstriker) |
| Didem Deniz Demiralp | [@ddenizdemiralp](https://github.com/ddenizdemiralp) |
| Tuncay Per | [@tuncayper](https://github.com/tuncayper) |
| Burak Arap | [@nijelouss](https://github.com/nijelouss) |

## Katkı Akışı

Bir kez yapılacaklar: GitHub'dan gelen daveti kabul edin, repoyu kendi bilgisayarınıza indirin ve
commit'lerin sizin adınıza yazılması için kimliğinizi girin. E-posta, GitHub hesabınıza kayıtlı
adres olmalıdır. Adresiniz görünmesin isterseniz GitHub'da Settings > Emails sayfasındaki
`noreply` adresini kullanın.

```bash
git clone https://github.com/rohatorakci/engelsiz-kampus-rotasi.git
cd engelsiz-kampus-rotasi
git config user.name "Ad Soyad"
git config user.email "github-hesabinizdaki-adres"
```

Her iş için:

```bash
git switch main
git pull
git switch -c feature/kisa-ad
# değişikliği yapın, testleri çalıştırın
git add .
git commit -m "Ne yapıldığını anlatan kısa mesaj"
git push -u origin HEAD
```

Ardından GitHub'da Pull Request açın. Başka bir üye inceler, CI yeşilse **Create a merge commit**
ile birleştirilir. Squash seçilirse küçük commit'ler tek commit'e iner ve geçmiş kaybolur.

## Kaynaklar

- **Yol verisi:** © OpenStreetMap katkıcıları, Open Database License (ODbL).
