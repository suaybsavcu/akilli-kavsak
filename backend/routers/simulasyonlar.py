"""Simulasyon baslatma ve durum sorgulama uclari.

    POST /api/simulasyonlar            -> simulasyonu arka planda baslatir, hemen 202 + run_id doner
    GET  /api/simulasyonlar/{run_id}   -> durum: bekliyor / calisiyor / bitti / hata (+ sonuc)

Yakup'un ``main.py`` iskeletine baglamak icin:

    from routers import simulasyonlar
    app.include_router(simulasyonlar.router)

Koruma katmanlari (siraniyla):
1. IP basina istek siniri (her iki uc)       -> 429
2. Govde boyutu siniri                        -> 413
3. JSON bicimi (bozuk JSON)                   -> 422
4. API anahtari (yalnizca POST)               -> 401
5. Girdi dogrulama (yalnizca bilinen senaryolar, fazladan alan yok) -> 422
6. Anahtar basina istek siniri (yalnizca POST)-> 429
7. Ayni anda calisan simulasyon siniri        -> 503

1 ve 2 ``KorumaliRota`` icinde, govde okunmadan ONCE calisir. FastAPI govdeyi ``Depends``
kontrollerinden once okur; sinir orada olsaydi bozuk JSON gonderen biri ona hic takilmazdi.
"""

from __future__ import annotations

import logging
import os
import threading
import uuid
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Callable, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Request, Response, status
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict

import calistirici
import denetim
import olcum_db
from auth import api_anahtari_gerekli
from istek_siniri import IstekSiniri, ip_adresi

log = logging.getLogger("akilli_kavsak.simulasyonlar")

Senaryo = Literal["varsayilan", "sabah_pik", "aksam_pik", "gece"]
Durum = Literal["bekliyor", "calisiyor", "bitti", "hata"]


def _ortam_sayisi(ad: str, varsayilan: int) -> int:
    deger = os.environ.get(ad, "").strip()
    if not deger:
        return varsayilan
    sayi = int(deger)
    if sayi < 1:
        raise ValueError(f"{ad} en az 1 olmali.")
    return sayi


def _simdi() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- veri bicimleri


class SimulasyonIstegi(BaseModel):
    # extra="forbid": beklenmeyen bir alan gelirse 422. Sessizce yok saymak, hatalari ve
    # saldiri denemelerini gizler.
    model_config = ConfigDict(extra="forbid")

    senaryo: Senaryo = "varsayilan"


class SimulasyonKabul(BaseModel):
    run_id: str
    durum: Durum
    senaryo: Senaryo
    durum_adresi: str


class SimulasyonDurumu(BaseModel):
    run_id: str
    senaryo: Senaryo
    durum: Durum
    olusturma_zamani: str
    baslama_zamani: str | None = None
    bitis_zamani: str | None = None
    veri_kaynagi: Literal["ai", "sahte"] | None = None
    sonuc: dict | None = None
    hata: str | None = None


# ---------------------------------------------------------------- calisma deposu


class SimulasyonDeposu:
    """Calismalari bellekte tutar ve arka planda calistirir.

    Bellekte oldugu icin sunucu yeniden baslayinca calisma kayitlari silinir. Gercek (sahte
    olmayan) sonuclar ayrica SQLite'taki ``olcumler`` tablosuna yazilir (olcum_db.py) ve kalir.
    """

    def __init__(
        self,
        max_eszamanli: int,
        zaman_asimi_sn: float = 600,
        max_kayit: int = 1000,
        ayri_surec: bool = True,
    ) -> None:
        self.max_eszamanli = max_eszamanli
        self.zaman_asimi_sn = zaman_asimi_sn
        self.max_kayit = max_kayit
        # True: her simulasyon ayri surecte, zaman asimli (calistirici.ayri_surecte_calistir).
        # Testler hiz icin False yapar; o zaman ayni surecte, zaman asimisiz calisir.
        self.ayri_surec = ayri_surec
        self._kayitlar: OrderedDict[str, dict] = OrderedDict()
        self._kilit = threading.Lock()
        self._havuz = ThreadPoolExecutor(max_workers=max_eszamanli, thread_name_prefix="simulasyon")

    def _aktif_sayisi(self) -> int:
        return sum(1 for k in self._kayitlar.values() if k["durum"] in ("bekliyor", "calisiyor"))

    def _eskileri_sil(self) -> None:
        """Kayit sayisi sinira gelince en eski BITMIS kayitlari siler (bellek dolmasin)."""
        while len(self._kayitlar) >= self.max_kayit:
            eski = next((rid for rid, k in self._kayitlar.items() if k["durum"] in ("bitti", "hata")), None)
            if eski is None:
                return
            del self._kayitlar[eski]

    def olustur(self, senaryo: str, anahtar_id: str) -> dict | None:
        """Yeni calisma kaydi acar. Kapasite doluysa None dondurur."""
        with self._kilit:
            if self._aktif_sayisi() >= self.max_eszamanli:
                return None
            self._eskileri_sil()
            # uuid4: 122 bit rastgele. Tahmin edilemez; biri sirayla 1, 2, 3 deneyerek
            # baskalarinin calismalarini goremez.
            run_id = uuid.uuid4().hex
            kayit = {
                "run_id": run_id,
                "senaryo": senaryo,
                "durum": "bekliyor",
                "olusturma_zamani": _simdi(),
                "anahtar_id": anahtar_id,  # yalnizca denetim icin; disariya verilmez
            }
            self._kayitlar[run_id] = kayit
        self._havuz.submit(self._calistir, run_id)
        return dict(kayit)

    def getir(self, run_id: str) -> dict | None:
        with self._kilit:
            kayit = self._kayitlar.get(run_id)
            return dict(kayit) if kayit else None

    def _guncelle(self, run_id: str, **alanlar: object) -> None:
        with self._kilit:
            if run_id in self._kayitlar:
                self._kayitlar[run_id].update(alanlar)

    def _calistir(self, run_id: str) -> None:
        kayit = self.getir(run_id)
        if kayit is None:
            return
        self._guncelle(run_id, durum="calisiyor", baslama_zamani=_simdi())
        try:
            if self.ayri_surec:
                sonuc, kaynak = calistirici.ayri_surecte_calistir(kayit["senaryo"], self.zaman_asimi_sn)
            else:
                sonuc, kaynak = calistirici.calistir(kayit["senaryo"])
        except calistirici.ZamanAsimi:
            log.error("Simulasyon zaman asimina ugradi ve durduruldu: %s", run_id)
            self._guncelle(
                run_id, durum="hata", hata="Simulasyon zaman asimina ugradi.", bitis_zamani=_simdi()
            )
            denetim.kaydet(
                "simulasyon_zaman_asimi",
                run_id=run_id,
                anahtar_id=kayit["anahtar_id"],
                sure_sn=self.zaman_asimi_sn,
            )
            return
        except Exception:
            # Ayrintili hata yalnizca sunucu loguna. Istemciye ic detay (dosya yolu,
            # yigin izi) gostermiyoruz: saldirgana sistem hakkinda ipucu verir.
            log.exception("Simulasyon basarisiz: %s", run_id)
            self._guncelle(run_id, durum="hata", hata="Simulasyon basarisiz oldu.", bitis_zamani=_simdi())
            denetim.kaydet("simulasyon_hata", run_id=run_id, anahtar_id=kayit["anahtar_id"])
            return
        if kaynak == "ai":
            try:
                olcum_db.kaydet(sonuc)
            except Exception:
                # Kayit yazilamadi diye biten simulasyonun sonucu kaybolmasin.
                log.exception("Olcum kaydedilemedi: %s", run_id)
        self._guncelle(run_id, durum="bitti", sonuc=sonuc, veri_kaynagi=kaynak, bitis_zamani=_simdi())
        denetim.kaydet("simulasyon_bitti", run_id=run_id, anahtar_id=kayit["anahtar_id"], veri_kaynagi=kaynak)

    def sifirla(self) -> None:
        with self._kilit:
            self._kayitlar.clear()


def _disa_ac(kayit: dict) -> SimulasyonDurumu:
    return SimulasyonDurumu(**{k: v for k, v in kayit.items() if k != "anahtar_id"})


# ---------------------------------------------------------------- ayarlar ve uclar

# Varsayilan 1. Ayri surec os.chdir sorununu cozdu, ama ai/ tarafi her calismada AYNI
# dosyalara yaziyor (results/sabit_trip.xml, results/ajan_trip.xml). Iki simulasyon ayni anda
# calisirsa birbirinin sonuc dosyasini ezer ve YANLIS sonuc cikar. Suayb her calisma icin
# ayri cikti yolu verince (issue #15) 2'ye cikarilabilir.
depo = SimulasyonDeposu(
    max_eszamanli=_ortam_sayisi("MAX_ESZAMANLI_SIMULASYON", 1),
    zaman_asimi_sn=_ortam_sayisi("SIMULASYON_ZAMAN_ASIMI_SN", 600),
)
ip_siniri = IstekSiniri("ip", limit=_ortam_sayisi("IP_SINIRI_DAKIKA", 60))
anahtar_siniri = IstekSiniri("anahtar_baslatma", limit=_ortam_sayisi("BASLATMA_SINIRI_DAKIKA", 5))


# En uzun gecerli istek 30 bayt civarinda; 4 KB fazlasiyla yeter.
MAX_GOVDE_BAYT = 4096


async def _sinirli_govde(request: Request) -> bytes:
    """Govdeyi okur; sinir asilir asilmaz okumayi birakip 413 firlatir.

    Content-Length basligina guvenmiyoruz: parcali (chunked) istekte hic yoktur.
    """
    govde = bytearray()
    async for parca in request.stream():
        govde += parca
        if len(govde) > MAX_GOVDE_BAYT:
            raise HTTPException(status_code=413, detail="Istek govdesi cok buyuk.")
    return bytes(govde)


class KorumaliRota(APIRoute):
    """IP siniri ve govde siniri: FastAPI govdeyi okuyup JSON'a cevirmeden once calisir."""

    def get_route_handler(self) -> Callable:
        asil = super().get_route_handler()

        async def korumali(request: Request) -> Response:
            ip = ip_adresi(request)
            ip_siniri.kontrol(ip, ip=ip)
            govde = await _sinirli_govde(request)

            # Govdeyi tukettik; FastAPI'ye okudugumuz kopyayi verecek yeni bir istek kur.
            async def tekrar_ver() -> dict:
                return {"type": "http.request", "body": govde, "more_body": False}

            return await asil(Request(request.scope, tekrar_ver))

        return korumali


router = APIRouter(
    prefix="/api/simulasyonlar",
    tags=["simulasyonlar"],
    route_class=KorumaliRota,
)


@router.post(
    "",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=SimulasyonKabul,
    responses={401: {"description": "Anahtar yok ya da yanlis"}, 413: {"description": "Govde cok buyuk"},
               429: {"description": "Istek siniri"},
               503: {"description": "Cok fazla simulasyon calisiyor"}},
)
def simulasyon_baslat(
    istek: SimulasyonIstegi,
    request: Request,
    response: Response,
    anahtar_id: str = Depends(api_anahtari_gerekli),
) -> SimulasyonKabul:
    ip = ip_adresi(request)
    anahtar_siniri.kontrol(anahtar_id, ip=ip)

    kayit = depo.olustur(istek.senaryo, anahtar_id)
    if kayit is None:
        denetim.kaydet("simulasyon_reddedildi_kapasite", anahtar_id=anahtar_id, ip=ip, senaryo=istek.senaryo)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Su an cok fazla simulasyon calisiyor. Biraz sonra tekrar deneyin.",
            headers={"Retry-After": "30"},
        )

    denetim.kaydet(
        "simulasyon_baslatildi", run_id=kayit["run_id"], anahtar_id=anahtar_id, ip=ip, senaryo=istek.senaryo
    )
    adres = f"{router.prefix}/{kayit['run_id']}"
    response.headers["Location"] = adres
    return SimulasyonKabul(run_id=kayit["run_id"], durum=kayit["durum"], senaryo=istek.senaryo, durum_adresi=adres)


@router.get("/{run_id}", response_model=SimulasyonDurumu, responses={404: {"description": "Boyle bir calisma yok"}})
def simulasyon_durumu(run_id: str = Path(pattern=r"^[0-9a-f]{32}$")) -> SimulasyonDurumu:
    kayit = depo.getir(run_id)
    if kayit is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Boyle bir simulasyon yok.")
    return _disa_ac(kayit)
