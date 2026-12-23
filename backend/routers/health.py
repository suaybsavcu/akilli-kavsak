"""Servis ayakta mi?

    GET /api/health  -> {"durum": "ayakta"}

Docker'in HEALTHCHECK'i bu ucu 30 saniyede bir cagirir. Bu yuzden veritabanina ya da
AI'a dokunmaz ve istek siniri yoktur: yalnizca "sunucu cevap verebiliyor mu" sorusunu cevaplar.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel


class Saglik(BaseModel):
    durum: Literal["ayakta"] = "ayakta"


router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("", response_model=Saglik, summary="Servis ayakta mi")
def health() -> Saglik:
    return Saglik()
