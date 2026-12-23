# Yakup — Backend (okuma tarafı)

**Klasör:** `backend/` (Rumet ile ortak) · **Yığın:** Python + FastAPI, SQLite

## Sorumluluk

AI sonuçlarını saklayıp panele **göstermek**. Frontend'in veri çektiği uçlar Yakup'ta.
Simülasyon başlatma, kimlik doğrulama, Docker ve otomatik testler Rumet'te ([rumet.md](rumet.md)). Kavşak listesi ucu Atacan'da ([atacan.md](atacan.md)).

İskeleti `routers/` klasörlü kur ki Atacan ve Rumet kendi dosyalarını ayrı ekleyebilsin.

## Görevler

### Sprint 1 — İskelet
- [x] `backend/` içinde FastAPI iskeleti: `main.py`, `requirements.txt`, README'de çalıştırma komutu
- [x] `GET /api/health`
- [x] `GET /api/kavsaklar/{id}/ozet`: önce sabit JSON dön ([mimari.md](mimari.md)'deki örnek)
- [x] Swagger (`/docs`) açık olsun ki Atacan uçları oradan görsün

### Sprint 2 — Gerçek veri
- [x] `/ozet`'i Şuayb'ın `ozet_hesapla()` fonksiyonuna bağla
- [x] WebSocket `/api/ws/kavsaklar/{id}`: `simulasyon_akisi()` çıktısını canlı yayınla
- [x] SQLite: `olcumler` tablosu (`kavsaklar` tablosunu Atacan ekliyor)

### Sprint 3
- [x] Kendi uçların için birer `pytest` testi (otomatik çalıştırmayı Rumet kuruyor)

## Git

Rehber: [git-rehberi.md](git-rehberi.md)

- [x] Git'i kur, `user.name` / `user.email` ayarla, davetini kabul et, repoyu `clone`la
- [x] **İlk PR (ısınma):** `.github/CODEOWNERS` dosyasında Yakup satırının başındaki `#` işaretini sil, `@YAKUP_GITHUB_ADI` yerine kendi GitHub adını yaz, üstündeki eski `/backend/ @rumetsasmaz` satırını sil → dal: `yakup/codeowners` → PR aç
- [ ] Her uç için ayrı dal ve PR: `yakup/health-ucu`, `yakup/ozet-ucu`, `yakup/websocket`
- [ ] `backend/` Rumet ve Atacan ile ortak: başlamadan önce `git pull`, çakışma çıkarsa onlara sor, silme
- [ ] Haftada en az bir PR incele (Rumet ya da Atacan'ın backend PR'ı)

## Bitti sayılır, eğer…

`backend/README.md`'deki komutla ayağa kalkıyor ve [mimari.md](mimari.md)'deki JSON biçimini birebir dönüyor.
