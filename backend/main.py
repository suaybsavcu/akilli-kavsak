"""API'nin giris noktasi. Calistirma:

    uvicorn main:app --reload --port 8000 --env-file .env

Burada is mantigi yok: uygulama kurulur ve herkesin router'i baglanir.
Yeni bir uc icin routers/ altina dosya acip asagiya bir include_router satiri ekleyin.
"""

from __future__ import annotations

from fastapi import FastAPI

from guvenlik import cors_ekle
from routers import health, kavsaklar, ozet, simulasyonlar

app = FastAPI(
    title="Akıllı Kavşak API",
    description="Sözleşme: docs/ekip/mimari.md",
    version="0.1.0",
)
cors_ekle(app)

app.include_router(health.router)
app.include_router(kavsaklar.router)
app.include_router(ozet.router)
app.include_router(simulasyonlar.router)
