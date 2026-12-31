"""Fail-safe bekcisinin durumu ve insan onayi (security/FAIL_SAFE.md, K6).

    GET  /api/kavsaklar/{id}/bekci        -> {"kilitli": true/false}
    POST /api/kavsaklar/{id}/bekci/onay   -> kilidi acar, kontrol akilli yonteme doner (anahtarla)

Bekci 5 dakikada 3 kural ihlali gorurse kilitlenir ve isigi sabit program yonetir. Kontrolu geri
vermek bir insanin karari olmali; bu yuzden uc anahtar ister ve her onay denetim loguna yazilir.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

import denetim
import kavsak_db
from auth import api_anahtari_gerekli
from istek_siniri import IstekSiniri, ip_adresi
from routers import canli
from routers.simulasyonlar import KorumaliRota

anahtar_siniri = IstekSiniri("anahtar_onay", limit=5)


class BekciDurumu(BaseModel):
    kilitli: bool


class OnayKabul(BaseModel):
    durum: str


def _canli_kavsak(kavsak_id: int) -> None:
    # Canli yayin yalnizca prototip kavsagin (bkz. routers/canli.py).
    if kavsak_id != kavsak_db.PROTOTIP["id"]:
        raise HTTPException(status_code=404, detail="Bu kavsagin canli yayini yok.")


router = APIRouter(prefix="/api/kavsaklar/{kavsak_id}/bekci", tags=["bekci"], route_class=KorumaliRota)


# async: CanliYayin'in metotlari olay dongusunde calismali (kilit kullanmiyor).
@router.get("", response_model=BekciDurumu, responses={404: {"description": "Canli yayin yok"}})
async def bekci_durumu(kavsak_id: int) -> BekciDurumu:
    _canli_kavsak(kavsak_id)
    return BekciDurumu(kilitli=canli.yayin.kilitli)


@router.post(
    "/onay",
    status_code=202,
    response_model=OnayKabul,
    responses={401: {"description": "Anahtar yok ya da yanlis"}, 404: {"description": "Canli yayin yok"},
               409: {"description": "Bekci kilitli degil"}, 429: {"description": "Istek siniri"}},
)
async def insan_onayi(
    kavsak_id: int, request: Request, anahtar_id: str = Depends(api_anahtari_gerekli)
) -> OnayKabul:
    ip = ip_adresi(request)
    anahtar_siniri.kontrol(anahtar_id, ip=ip)
    _canli_kavsak(kavsak_id)
    if not canli.yayin.insan_onayi():
        raise HTTPException(status_code=409, detail="Bekci kilitli degil, onay gerekmiyor.")
    denetim.kaydet("bekci_insan_onayi", anahtar_id=anahtar_id, ip=ip, kavsak_id=kavsak_id)
    return OnayKabul(durum="iletildi")
