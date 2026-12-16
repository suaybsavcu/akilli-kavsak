"""API anahtari ile kimlik dogrulama.

Kullanim (Yakup'un iskeletindeki herhangi bir router'da):

    from fastapi import APIRouter, Depends
    from auth import api_anahtari_gerekli

    router = APIRouter()

    @router.post("/api/simulasyonlar")
    def simulasyon_baslat(anahtar_id: str = Depends(api_anahtari_gerekli)):
        ...  # buraya yalnizca gecerli anahtarla gelinir

Kurallar:
- Anahtar istek basliginda gelir: ``X-API-Key: ...``
- Gecerli anahtarlar ``API_KEYS`` ortam degiskeninden okunur (virgulle ayrilmis).
  Kod icinde ya da repoda anahtar yoktur.
- ``API_KEYS`` bossa her istek reddedilir (guvenli varsayilan / fail-closed).
- Anahtarsiz ya da yanlis anahtarli istek ``401`` alir. Hata mesaji, anahtarin
  eksik mi yanlis mi oldugunu soylemez: saldirgana ipucu verilmez.
- Karsilastirma sabit zamanlidir (``hmac.compare_digest``): cevap suresinden
  anahtarin kac karakterinin dogru oldugu anlasilamaz.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os

from fastapi import HTTPException, Request, Security, status
from fastapi.security import APIKeyHeader

import denetim
from istek_siniri import ip_adresi

BASLIK_ADI = "X-API-Key"
ORTAM_DEGISKENI = "API_KEYS"

log = logging.getLogger("akilli_kavsak.auth")

# auto_error=False: baslik yoksa FastAPI kendi 403'unu donmesin, 401'i biz donelim.
# Ayrica Swagger (/docs) sayfasinda "Authorize" dugmesi cikar.
_api_key_basligi = APIKeyHeader(name=BASLIK_ADI, auto_error=False)


def gecerli_anahtarlar() -> list[str]:
    """Ortam degiskenindeki anahtarlari dondurur. Bos parcalari atar.

    Her istekte yeniden okunur: anahtar degistirmek icin kod degisikligi gerekmez,
    testler de ortami kolayca degistirebilir.
    """
    ham = os.environ.get(ORTAM_DEGISKENI, "")
    return [parca.strip() for parca in ham.split(",") if parca.strip()]


def anahtar_kimligi(anahtar: str) -> str:
    """Anahtarin kendisini degil, kisa bir parmak izini dondurur.

    Denetim logunda (Sprint 2) "hangi anahtar kullanildi" bilgisini
    anahtari ifsa etmeden tutmak icin.
    """
    return hashlib.sha256(anahtar.encode("utf-8")).hexdigest()[:12]


def _eslesiyor_mu(gelen: str, anahtarlar: list[str]) -> bool:
    gelen_b = gelen.encode("utf-8")
    eslesti = False
    # Ilk eslesmede durmuyoruz: hangi siradaki anahtarin tuttugu da zamandan anlasilmasin.
    for anahtar in anahtarlar:
        if hmac.compare_digest(gelen_b, anahtar.encode("utf-8")):
            eslesti = True
    return eslesti


def _reddet() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Gecersiz ya da eksik API anahtari.",
        headers={"WWW-Authenticate": "ApiKey"},
    )


def api_anahtari_gerekli(
    request: Request,
    gelen: str | None = Security(_api_key_basligi),
) -> str:
    """FastAPI dependency'si. Gecerliyse anahtarin kimligini (parmak izini) dondurur."""
    anahtarlar = gecerli_anahtarlar()

    if not anahtarlar:
        # Yapilandirma hatasi: sunucu sahibine log, istemciye yine sade 401.
        log.error("%s tanimli degil; tum korumali istekler reddediliyor.", ORTAM_DEGISKENI)
        raise _reddet()

    if not gelen or not _eslesiyor_mu(gelen, anahtarlar):
        log.warning("Reddedilen istek: gecersiz ya da eksik API anahtari.")
        # Denetim loguna: kim (IP) hangi uca anahtarsiz/yanlis anahtarla girmeye calisti.
        # Gelen yanlis anahtarin kendisini YAZMIYORUZ: belki gercek anahtarin yazim hatalisidir.
        denetim.kaydet(
            "yetkisiz_istek",
            ip=ip_adresi(request),
            yol=request.url.path,
            neden="eksik" if not gelen else "gecersiz",
        )
        raise _reddet()

    return anahtar_kimligi(gelen)
