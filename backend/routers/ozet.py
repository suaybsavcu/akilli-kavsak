"""Sabit isik ile AI'nin kiyas sonucu.

    GET /api/kavsaklar/{id}/ozet?senaryo=varsayilan

Bu uc simulasyon BASLATMAZ, yalnizca hazir sonucu okur:
- Simulasyon dakikalar surer, panel ise 4 saniye bekler.
- Uc anahtarsizdir. Burada simulasyon baslatsaydik POST /api/simulasyonlar'daki API anahtari
  korumasi bosa cikardi: herkes bu adresi acarak sunucuyu yorabilirdi.

Sonuc once ``olcumler`` tablosunda aranir (biten simulasyonlar oraya yazilir). Yoksa
``ozet_hesapla()``'nin repodaki hazir ciktisina bakilir: ai/results/ozet_<senaryo>.json.
Ikisi de yoksa 404 doner; ornek veri uydurulmaz.
"""

from __future__ import annotations

import json
import os
from typing import get_args

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

import calistirici
import kavsak_db
import olcum_db
from istek_siniri import IstekSiniri, ip_adresi
from routers.simulasyonlar import Senaryo


class Olculer(BaseModel):
    ort_bekleme_sn: float
    ort_yolculuk_sn: float
    gecen_arac: int


class Fark(BaseModel):
    bekleme: float
    yolculuk: float


class Ozet(BaseModel):
    kavsak_id: int
    ad: str
    senaryo: Senaryo
    sabit: Olculer
    ai: Olculer
    fark_yuzde: Fark


ip_siniri = IstekSiniri("ip_ozet", limit=int(os.environ.get("IP_SINIRI_DAKIKA", "").strip() or 60))


def _ip_siniri_kontrol(request: Request) -> None:
    ip = ip_adresi(request)
    ip_siniri.kontrol(ip, ip=ip)


# Dosya adi istekten gelen metinle kurulmaz, bu sabit tablodan secilir (path injection'a karsi).
HAZIR_DOSYALAR = {s: f"ozet_{s}.json" for s in get_args(Senaryo)}


def _hazir_dosya(kavsak_id: int, senaryo: str) -> dict | None:
    dosya = calistirici.AI_SRC.parent / "results" / HAZIR_DOSYALAR[senaryo]
    try:
        ozet = json.loads(dosya.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    # Dosya tek bir kavsaga ait; baska kavsagin sonucu diye gosterme.
    return ozet if ozet["kavsak_id"] == kavsak_id else None


router = APIRouter(prefix="/api/kavsaklar", tags=["ozet"], dependencies=[Depends(_ip_siniri_kontrol)])


@router.get(
    "/{kavsak_id}/ozet",
    response_model=Ozet,
    summary="Sabit isik ve AI kiyasi",
    responses={404: {"description": "Kavsak ya da olcum yok"}},
)
def kavsak_ozeti(kavsak_id: int, senaryo: Senaryo = "varsayilan") -> Ozet:
    kavsak = next((k for k in kavsak_db.kavsaklari_getir() if k["id"] == kavsak_id), None)
    if kavsak is None:
        raise HTTPException(status_code=404, detail="Boyle bir kavsak yok.")

    ozet = olcum_db.son_olcum(kavsak_id, senaryo) or _hazir_dosya(kavsak_id, senaryo)
    if ozet is None:
        raise HTTPException(status_code=404, detail="Bu senaryo icin henuz olcum yok.")
    return Ozet(**{**ozet, "ad": kavsak["ad"]})
