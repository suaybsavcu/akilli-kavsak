# backend/ — API

**Sorumlular:** Yakup (okuma uçları, WebSocket) · Rumet (simülasyon başlatma, kimlik doğrulama, Docker) · Atacan (kavşak listesi)
Görevler: [yakup.md](../docs/ekip/yakup.md) · [rumet.md](../docs/ekip/rumet.md) · [atacan.md](../docs/ekip/atacan.md)

Python + FastAPI. AI sonuçlarını ve canlı kavşak durumunu frontend'e sunar.

Uç listesi ve JSON biçimi: [docs/ekip/mimari.md](../docs/ekip/mimari.md#api-sözleşmesi-v0)

## Çalıştırma

*(İskelet kurulunca buraya yazılacak.)* Beklenen:

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# http://localhost:8000/docs
```
