# Yapay Zeka Kodlama Asistanı Kuralları

Bu kurallar repoda çalışan herkes için geçerlidir: ekip üyeleri ve YZ araçları.

## Proje

Engelsiz Kampüs Rotası, kampüste kullanıcının profiline göre en uygun yaya yolunu bulur.
Kapsam `docs/01_PRD.md`, mimari `docs/02_ARCHITECTURE.md` dosyasındadır. Kapsam dışı bir
özellik eklemeden önce PRD'yi ekiple güncelleyin.

## Dizin düzeni

- `src/`: tüm kaynak kod. Rota algoritması `src/routing/` altında durur; web ve veritabanı
  kodunu içe aktarmaz, böylece tek başına test edilebilir.
- `tests/`: tüm testler. Dosya adı `test_<modül>.py` biçimindedir.
- `docs/`: ödevin istediği dört doküman. Dosya adları ve zorunlu başlıklar değiştirilmez.

## Kod kuralları

1. En kısa yol algoritmaları (Dijkstra, A*) elle yazılır. `networkx` gibi hazır bir graf
   kütüphanesi eklenmez.
2. Kod ve değişken adları İngilizce, kullanıcının gördüğü metinler Türkçedir.
3. Her yeni özellik veya uç nokta için `tests/` altında en az bir başarılı, bir de hata
   durumu testi yazılır.
4. Şifre ve anahtarlar koda yazılmaz, `.env` üzerinden okunur. Yeni değişken `.env.example`
   dosyasına da eklenir.
5. Dışarıdan alınan kod veya veri README'deki Kaynaklar bölümünde belirtilir.

## Her değişiklikten sonra

```bash
ruff check .
ruff format --check .
pytest
```

## Git

- `main` dalına doğrudan push yapılmaz. Dal adı `feature/<kısa-ad>` biçimindedir.
- Her üye kendi GitHub hesabından commit atar. Commit tarihleri değiştirilmez.
- PR'ı yazan dışında bir üye inceler, CI yeşilse birleştirilir.
- YZ'nin yaptığı hatalar ve nasıl düzeltildiği aynı gün `docs/03_AI_WORKFLOW.md` dosyasına
  yazılır.
