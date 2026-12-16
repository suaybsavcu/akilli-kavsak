# Yakup — Backend

**Klasör:** `backend/` · **Yığın:** Python + FastAPI, SQLite → PostgreSQL

## Sorumluluk

AI'ın ürettiği sonuçları saklamak ve panele sunmak. Frontend'in tek konuştuğu yer backend'dir; frontend AI koduna doğrudan dokunmaz.

## Görevler

### Başlangıç (1. hafta)
- [ ] `backend/` içinde FastAPI iskeleti: `main.py`, `requirements.txt`, README'de çalıştırma komutu
- [ ] `GET /api/health`
- [ ] `GET /api/kavsaklar/{id}/ozet`: önce sabit JSON dön, Şuayb `servis.py`'yi bitirince ona bağla
- [ ] Swagger (`/docs`) açık olsun ki Atacan uçları oradan görsün

### Faz 2
- [ ] Veritabanı: `kavsaklar`, `simulasyonlar`, `olcumler` tabloları
- [ ] `POST /api/simulasyonlar`: simülasyonu arka planda başlat (BackgroundTasks ya da kuyruk), hemen `run_id` dön
- [ ] `GET /api/simulasyonlar/{run_id}`: durum (`bekliyor` / `calisiyor` / `bitti` / `hata`) ve sonuç
- [ ] WebSocket `/api/ws/kavsaklar/{id}`: `simulasyon_akisi()` çıktısını canlı yayınla
- [ ] CORS: yalnızca frontend adresine izin

### Faz 3
- [ ] Docker: `backend/Dockerfile` + kökte `docker-compose.yml` (backend + frontend + db), CommunityHub'daki gibi
- [ ] Testler: her uç için en az bir `pytest` testi
- [ ] GitHub Actions ile testlerin her PR'da otomatik çalışması

### Güvenlik (Rumet ile birlikte)
- [ ] `POST` uçlarına API anahtarı ya da JWT
- [ ] İstek sınırı (rate limit)
- [ ] Gizli bilgiler yalnızca `.env` içinde; repoya `.env.example` konur

## Bitti sayılır, eğer…

`backend/README.md`'deki komutla ayağa kalkıyor, [mimari.md](mimari.md)'deki JSON biçimini birebir dönüyor, testleri geçiyor.
