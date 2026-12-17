"""Kavsak listesi.

    GET /api/kavsaklar  -> kayitli kavsaklar (ad, ilce, konum, serit sayisi)

Yakup'un ``main.py`` iskeletine baglamak icin:

    from routers import kavsaklar
    app.include_router(kavsaklar.router)

Salt okunur, kimlik istemez (mimari.md). Yine de IP basina istek siniri var (429):
listeyi sonsuz dongude cekip SQLite'i mesgul etmek mumkun olmasin.
"""

from __future__ import annotations

import os

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

import kavsak_db
from istek_siniri import IstekSiniri, ip_adresi


class Kavsak(BaseModel):
    id: int
    ad: str
    ilce: str
    enlem: float
    boylam: float
    serit_sayisi: int


def _sinir() -> int:
    deger = os.environ.get("IP_SINIRI_DAKIKA", "").strip()
    return int(deger) if deger else 60


ip_siniri = IstekSiniri("ip_kavsaklar", limit=_sinir())


def _ip_siniri_kontrol(request: Request) -> None:
    ip = ip_adresi(request)
    ip_siniri.kontrol(ip, ip=ip)


router = APIRouter(
    prefix="/api/kavsaklar",
    tags=["kavsaklar"],
    dependencies=[Depends(_ip_siniri_kontrol)],
)


@router.get("", response_model=list[Kavsak], summary="Kayitli kavsaklar")
def kavsak_listesi() -> list[Kavsak]:
    return [Kavsak(**k) for k in kavsak_db.kavsaklari_getir()]
