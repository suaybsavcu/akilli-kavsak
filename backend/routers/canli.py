"""Canli kavsak durumu.

    WS /api/ws/kavsaklar/{id}  -> her adimda bir JSON mesaji (bicim: docs/ekip/mimari.md)

Salt okunur, kimlik istemez. Gelen mesajlar yok sayilir.

Butun kontroller ``accept()``'ten ONCE yapilir. Reddedilen el sikismasi tarayicida 403 olur ve
panel "ornek akis" etiketiyle devam eder; once kabul edip sonra kapatsaydik panel bir an
"canli" yazardi. Gercek simulasyon yoksa (SUMO kurulu degil) sahte veri de gonderilmez.
"""

from __future__ import annotations

import asyncio
import os
from collections import Counter

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

import kavsak_db
from canli_yayin import CanliYayin
from guvenlik import izinli_adresler
from istek_siniri import IstekSiniri

MAX_IZLEYICI = 100
MAX_IP_BAGLANTI = 5  # tek kisi 100 yerin hepsini dolduramasin

ip_siniri = IstekSiniri("ip_canli", limit=int(os.environ.get("IP_SINIRI_DAKIKA", "").strip() or 60))
yayin = CanliYayin()
acik_baglantilar: Counter[str] = Counter()  # IP -> su an acik baglanti sayisi
router = APIRouter()


def _ip(ws: WebSocket) -> str:
    return ws.client.host if ws.client else "bilinmiyor"


def _kabul_edilebilir(ws: WebSocket, kavsak_id: int) -> bool:
    # CORS, WebSocket'i KORUMAZ: tarayici her siteden baglanti acar. Origin'i kendimiz denetliyoruz.
    # Tarayici disi istemciler Origin gondermez; veri zaten herkese acik, onlara izin var.
    origin = ws.headers.get("origin")
    if origin is not None and origin not in izinli_adresler():
        return False
    # Iki ayri sinir: ip_siniri dakikada kac kez baglanildigini, digeri su an kac baglantinin
    # acik oldugunu sayar. Acik kalan baglanti ilkinde bir dakika sonra unutulur.
    ip = _ip(ws)
    if not ip_siniri.izin_ver(ip)[0] or acik_baglantilar[ip] >= MAX_IP_BAGLANTI:
        return False
    # Simulasyon yalnizca prototip kavsagin modeli; baska kavsagin verisi diye gosterme.
    return kavsak_id == kavsak_db.PROTOTIP["id"] and yayin.izleyici_sayisi() < MAX_IZLEYICI


async def _gonder(ws: WebSocket, kuyruk: asyncio.Queue) -> None:
    try:
        while (mesaj := await kuyruk.get()) is not None:
            await ws.send_json(mesaj)
    except (WebSocketDisconnect, RuntimeError):
        pass  # izleyici tam gonderirken ayrildi


async def _ayrilmayi_bekle(ws: WebSocket) -> None:
    while (await ws.receive())["type"] != "websocket.disconnect":
        pass


@router.websocket("/api/ws/kavsaklar/{kavsak_id}")
async def canli_kavsak(ws: WebSocket, kavsak_id: int) -> None:
    if not _kabul_edilebilir(ws, kavsak_id):
        await ws.close()  # accept'ten once: el sikisma 403 ile reddedilir
        return

    # Kontrol ile sayma arasinda await yok: ayni anda gelen iki istek siniri birlikte asamaz.
    ip = _ip(ws)
    acik_baglantilar[ip] += 1
    try:
        await _izlet(ws)
    finally:
        acik_baglantilar[ip] -= 1
        if not acik_baglantilar[ip]:
            del acik_baglantilar[ip]  # ayrilan IP'ler bellekte birikmesin


async def _izlet(ws: WebSocket) -> None:
    kuyruk = await yayin.katil()
    if kuyruk is None:
        await ws.close()  # simulasyon acilamadi; bu da accept'ten once
        return

    isler: list[asyncio.Task] = []
    try:
        await ws.accept()
        # Gondermek tek basina yetmez: izleyici sayfayi kapatinca bunu receive() soyler.
        isler = [asyncio.create_task(_gonder(ws, kuyruk)), asyncio.create_task(_ayrilmayi_bekle(ws))]
        await asyncio.wait(isler, return_when=asyncio.FIRST_COMPLETED)
        if not isler[1].done():
            await ws.close(code=1011)  # yayin bitti; panel 5 sn sonra yeniden dener
    except (WebSocketDisconnect, RuntimeError):
        pass  # izleyici tam bu sirada ayrildi
    finally:
        # Burada bilerek await yok: gorev iptal edildiyse await yarida kesilir, sonrasi calismaz
        # ve izleyici listede kalir (simulasyon hic durmaz).
        yayin.ayril(kuyruk)
        for i in isler:
            i.cancel()
