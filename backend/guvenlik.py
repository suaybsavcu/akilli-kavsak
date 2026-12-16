"""Uygulama genelindeki guvenlik ayarlari.

Yakup'un ``main.py`` iskeletinde uygulama olusturulduktan hemen sonra cagrilir:

    from fastapi import FastAPI
    from guvenlik import cors_ekle

    app = FastAPI()
    cors_ekle(app)
"""

from __future__ import annotations

import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

ORTAM_DEGISKENI = "FRONTEND_ORIGIN"

log = logging.getLogger("akilli_kavsak.guvenlik")


def izinli_adresler() -> list[str]:
    ham = os.environ.get(ORTAM_DEGISKENI, "")
    return [a.strip().rstrip("/") for a in ham.split(",") if a.strip()]


def cors_ekle(app: FastAPI) -> None:
    """CORS: tarayicinin, baska bir adresteki sayfanin API'mize istek atmasina izin verip vermeyecegi.

    - Yalnizca ``FRONTEND_ORIGIN`` icindeki adres(ler)e izin verilir.
    - ``*`` (herkes) bilerek YASAK: o zaman herhangi bir site, ziyaretcisinin tarayicisi
      uzerinden API'mize istek atabilirdi.
    - ``FRONTEND_ORIGIN`` bossa CORS hic acilmaz: yalnizca ayni adresten gelen istekler calisir.
    - Cerez (cookie) kullanmiyoruz, anahtar basliktan geliyor; bu yuzden allow_credentials kapali.
    """
    adresler = izinli_adresler()
    if "*" in adresler:
        raise ValueError(f"{ORTAM_DEGISKENI} icinde '*' kullanilamaz; frontend adresini acikca yazin.")
    if not adresler:
        log.warning("%s tanimli degil; CORS kapali.", ORTAM_DEGISKENI)
        return

    app.add_middleware(
        CORSMiddleware,
        allow_origins=adresler,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-API-Key"],
    )
