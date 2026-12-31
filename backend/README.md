# backend/ — API

**Sorumlular:** Yakup (okuma uçları, WebSocket) · Rumet (simülasyon başlatma, kimlik doğrulama, Docker) · Atacan (kavşak listesi)
Görevler: [yakup.md](../docs/ekip/yakup.md) · [rumet.md](../docs/ekip/rumet.md) · [atacan.md](../docs/ekip/atacan.md)

Python + FastAPI. AI sonuçlarını ve canlı kavşak durumunu frontend'e sunar.

Uç listesi ve JSON biçimi: [docs/ekip/mimari.md](../docs/ekip/mimari.md#api-sözleşmesi-v0)

## Gizli değerler

`.env.example` dosyasını `.env` olarak kopyalayıp içini doldurun. `.env` repoya girmez.

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"   # güçlü bir API anahtarı üretir
```

## Kimlik doğrulama

Yazma uçları `auth.py` içindeki `api_anahtari_gerekli` dependency'si ile korunur. İstemci anahtarı `X-API-Key` başlığında gönderir. Anahtar eksik ya da yanlışsa cevap `401` olur. Kullanım örneği `auth.py` dosyasının başında.

## Dosyalar (Rumet'in parçası)

| Dosya | Ne yapar |
|---|---|
| `auth.py` | API anahtarı kontrolü (`X-API-Key`) |
| `routers/simulasyonlar.py` | `POST /api/simulasyonlar` ve `GET /api/simulasyonlar/{run_id}` |
| `calistirici.py` | Şuayb'ın `ai/src/servis.py` dosyasına köprü. O dosya gelene kadar sahte simülasyon çalıştırır (`veri_kaynagi: "sahte"`) |
| `istek_siniri.py` | Rate limit: IP başına ve anahtar başına (`429`) |
| `guvenlik.py` | CORS: yalnızca `FRONTEND_ORIGIN` adresine izin verir |
| `denetim.py` | Denetim logu, `logs/denetim.log` (JSON Lines). Anahtarın kendisi asla yazılmaz |

### Atacan'ın parçası

| Dosya | Ne yapar |
|---|---|
| `routers/kavsaklar.py` | `GET /api/kavsaklar`: kayıtlı kavşak listesi (salt okunur, IP başına istek sınırı) |
| `kavsak_db.py` | SQLite `kavsaklar` tablosu (`id, ad, ilce, enlem, boylam, serit_sayisi`). Yoksa ilk istekte kurulur ve prototip kavşak eklenir. Dosya: `KAVSAK_DB`, boşsa `backend/veri/kavsaklar.db` |

### Yakup'un parçası

| Dosya | Ne yapar |
|---|---|
| `main.py` | Giriş noktası: uygulamayı kurar, CORS'u ekler, bütün router'ları bağlar |
| `routers/health.py` | `GET /api/health`: servis ayakta mı (Docker HEALTHCHECK bunu kullanır) |
| `routers/ozet.py` | `GET /api/kavsaklar/{id}/ozet`: hazır kıyas sonucu. Simülasyon başlatmaz |
| `olcum_db.py` | SQLite `olcumler` tablosu (`kavsaklar` ile aynı dosyada). Biten gerçek simülasyonlar buraya yazılır, sahte sonuçlar yazılmaz |
| `routers/canli.py` | `WS /api/ws/kavsaklar/{id}`: canlı durum. `Origin` kontrolü ve bağlantı sınırları burada (IP başına aynı anda en fazla 5, toplam 100) |
| `canli_yayin.py` | Tek bir simülasyonu ayrı süreçte çalıştırıp bütün izleyicilere dağıtır |
| `routers/bekci.py` (Rumet) | Fail-safe bekçisinin durumu ve insan onayı: `GET /api/kavsaklar/{id}/bekci`, `POST .../bekci/onay` (anahtarla) |

`/ozet` önce `olcumler` tablosundaki güncel yöntemin (Max Pressure) ölçümlerine, yoksa `ai/results/ozet_<senaryo>.json` dosyasına bakar. İkisi de yoksa `404` döner. Docker imajında `ai/` yoktur; `docker-compose.yml` yalnızca `ai/results/` klasörünü salt okunur bağlar.

Canlı yayın gerçek SUMO ister (`pip install -r ../ai/requirements.txt` ve SUMO kurulumu). Yoksa bağlantı `403` ile reddedilir ve panel örnek akışı oynatır. Tarayıcıdan bağlanmak için `FRONTEND_ORIGIN` dolu olmalıdır.

Yeni bir uç eklemek için `routers/` altına dosya açın, `main.py`'ye bir `app.include_router(...)` satırı ekleyin.

## Testler

`tests/test_ai_gercek.py` gerçek SUMO ve modelle çalışır, paketleri kurulu değilse atlanır. CI'da `ai/` değişince `ai-testi.yml` çalıştırır.

```bash
pip install -r requirements-dev.txt
pytest
```

### Paket sürümü değişince

Docker imajı `requirements.txt`'den değil `requirements.lock`'tan kurulur. `requirements.txt` değiştiyse (Dependabot PR'ları dahil) kilidi yenileyin, yoksa `test_kilit.py` kırmızı olur. `backend/` içinde:

```bash
pip install uv
uv pip compile requirements.txt -o requirements.lock --generate-hashes --python-platform linux --python-version 3.12 --no-annotate --custom-compile-command "backend/README.md"
```

## Çalıştırma

### Docker ile (önerilen): backend + panel birlikte

Repo kökünde:

```bash
cp backend/.env.example backend/.env    # API_KEYS ve FRONTEND_ORIGIN=http://localhost:3000 doldurun
docker compose up --build
# Backend: http://localhost:8000/docs   Panel: http://localhost:3000
```

- Portlar yalnızca bu bilgisayara açık (`127.0.0.1`).
- `.env` imaja girmez, compose çalışırken okur.
- Denetim logu ve SQLite, `backend-loglar` ve `backend-veri` volume'lerinde durur. Konteyner silinse de kalırlar, `docker compose down -v` ile silinirler.
- Konteyner root olmayan bir kullanıcıyla ve salt okunur dosya sistemiyle çalışır.
- **Simülasyon imajda sahte veriyle çalışır.** İmajda SUMO ve AI paketleri yok (`veri_kaynagi: "sahte"`). Gerçek simülasyon için aşağıdaki yerel kurulumu kullanın.

### Yerel (Docker'sız)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000 --env-file .env
# http://localhost:8000/docs
```

`--env-file .env` **şart**. Olmazsa `API_KEYS` boş kalır ve korumalı her istek `401` alır.
