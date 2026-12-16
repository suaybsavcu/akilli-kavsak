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

## Testler

```bash
pip install -r requirements-dev.txt
pytest
```

## Çalıştırma

*(İskelet kurulunca buraya yazılacak.)* Beklenen:

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# http://localhost:8000/docs
```
