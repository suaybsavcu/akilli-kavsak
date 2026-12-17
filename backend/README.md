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

Yakup'un `main.py` iskeletine bağlamak:

```python
from fastapi import FastAPI
from guvenlik import cors_ekle
from routers import kavsaklar, simulasyonlar

app = FastAPI()
cors_ekle(app)
app.include_router(simulasyonlar.router)
app.include_router(kavsaklar.router)
```

## Testler

```bash
pip install -r requirements-dev.txt
pytest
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
- `main.py` (Yakup) gelene kadar backend konteyneri açılamaz, çünkü `uvicorn main:app` çalıştırılıyor.

### Yerel (Docker'sız)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000 --env-file .env
# http://localhost:8000/docs
```

`--env-file .env` **şart**. Olmazsa `API_KEYS` boş kalır ve korumalı her istek `401` alır.
