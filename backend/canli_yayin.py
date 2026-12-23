"""Canli yayin: TEK bir simulasyonu butun izleyicilere dagitir.

Her izleyiciye ayri SUMO acsaydik, anahtarsiz bir uctan yuz baglantiyla sunucu kilitlenirdi.
Bunun yerine ilk izleyici gelince bir simulasyon baslar, herkes ayni mesajlari alir, son
izleyici ayrildiktan ``BEKLEME_SN`` sonra durur (sayfa yenilenince bastan baslamasin diye).

    alt surec (SUMO + AI) --boru--> okuyucu thread --> her izleyicinin kuyrugu --> WebSocket

Alt surec: calistirici.py'deki gerekceyle ayni; SUMO cokerse API ayakta kalir, takilirsa oldurulur.
"""

from __future__ import annotations

import asyncio
import logging
import multiprocessing
import os
import sys
import threading
import time
from typing import Callable, Iterator

import calistirici

log = logging.getLogger("akilli_kavsak.canli")

SENARYO = "varsayilan"
BEKLEME_SN = 30.0
ILK_MESAJ_SN = 90.0  # model ve SUMO'nun yuklenmesi icin
SESSIZLIK_SN = 60.0  # iki mesaj arasi bundan uzunsa simulasyon takilmis sayilir
TEKRAR_DENE_SN = 60.0  # acilamayan simulasyon her baglantida yeniden denenmesin


def aralik_sn() -> float:
    """Iki mesaj arasi gercek sure. Mesajlar simulasyonda 10 sn arayladir; 10 = gercek zamanli."""
    return float(os.environ.get("CANLI_ARALIK_SN", "").strip() or 10)


def _ai_akisi() -> Iterator[dict]:
    if str(calistirici.AI_SRC) not in sys.path:
        sys.path.insert(0, str(calistirici.AI_SRC))
    import servis  # type: ignore[import-not-found]

    while True:  # 1 saatlik simulasyon bitince bastan baslar
        yield from servis.simulasyon_akisi(SENARYO)


def _alt_surec_hedefi(baglanti, aralik: float, kaynak: Callable[[], Iterator[dict]]) -> None:
    if os.name == "posix":
        os.setsid()  # SUMO ile ayni grupta ol ki birlikte oldurulebilsin (bkz. calistirici.py)
    try:
        for mesaj in kaynak():
            baglanti.send(mesaj)
            time.sleep(aralik)
    except (BrokenPipeError, ConnectionError):
        pass  # ana surec kapandi
    except Exception:
        log.exception("Canli simulasyon durdu")
    finally:
        baglanti.close()  # ana surec bunu EOF olarak gorur


class CanliYayin:
    def __init__(self, kaynak: Callable[[], Iterator[dict]] = _ai_akisi) -> None:
        self.kaynak = kaynak
        self._izleyiciler: set[asyncio.Queue] = set()
        self._surec = None
        self._ilk_mesaj: asyncio.Future | None = None
        self._son_mesaj: dict | None = None
        self._son_hata = float("-inf")
        self._durdurma: asyncio.TimerHandle | None = None

    # Asagidaki metotlarin hepsi olay dongusunde (tek thread'de) calisir; kilit gerekmez.

    async def katil(self) -> asyncio.Queue | None:
        """Yeni izleyicinin kuyrugu. Gercek simulasyon calistirilamiyorsa None."""
        if self._durdurma:
            self._durdurma.cancel()
            self._durdurma = None
        if self._surec is None:
            if time.monotonic() - self._son_hata < TEKRAR_DENE_SN:
                return None
            self._baslat()

        # Yalnizca en yeni mesaj tutulur: yavas bir izleyici bellegi sisirmesin, eski veri gormesin.
        kuyruk: asyncio.Queue = asyncio.Queue(maxsize=1)
        self._izleyiciler.add(kuyruk)
        try:
            # shield: bir izleyici vazgecerse digerlerinin bekledigi future iptal olmasin.
            acildi = await asyncio.shield(self._ilk_mesaj)
        except asyncio.CancelledError:
            self.ayril(kuyruk)
            raise
        if not acildi:
            self.ayril(kuyruk)
            return None
        if kuyruk.empty() and self._son_mesaj is not None:
            kuyruk.put_nowait(self._son_mesaj)  # siradaki adimi beklemeden ekran dolsun
        return kuyruk

    def ayril(self, kuyruk: asyncio.Queue) -> None:
        self._izleyiciler.discard(kuyruk)
        if not self._izleyiciler and self._surec is not None and self._durdurma is None:
            self._durdurma = asyncio.get_running_loop().call_later(BEKLEME_SN, self.durdur)

    def izleyici_sayisi(self) -> int:
        return len(self._izleyiciler)

    def durdur(self) -> None:
        """Simulasyonu kapatir. Uygulama kapanirken de cagrilir."""
        if self._durdurma:
            self._durdurma.cancel()
            self._durdurma = None
        surec, self._surec = self._surec, None
        self._son_mesaj = None
        if self._ilk_mesaj and not self._ilk_mesaj.done():
            self._ilk_mesaj.set_result(False)
        for kuyruk in self._izleyiciler:
            self._koy(kuyruk, None)  # None = yayin bitti
        if surec is not None:
            # Oldurmek birkac saniye surebilir; olay dongusunu bekletme.
            threading.Thread(target=calistirici._sureci_kapat, args=(surec,)).start()

    def _baslat(self) -> None:
        dongu = asyncio.get_running_loop()
        self._ilk_mesaj = dongu.create_future()
        ctx = multiprocessing.get_context("spawn")
        alici, verici = ctx.Pipe(duplex=False)
        surec = ctx.Process(target=_alt_surec_hedefi, args=(verici, aralik_sn(), self.kaynak), daemon=True)
        surec.start()
        verici.close()
        self._surec = surec
        threading.Thread(target=self._oku, args=(dongu, surec, alici), daemon=True).start()

    def _oku(self, dongu: asyncio.AbstractEventLoop, surec, alici) -> None:
        """Ayri thread: borudan okumak bekletir (blocking), olay dongusunde yapilamaz."""
        sure = ILK_MESAJ_SN
        try:
            while alici.poll(sure):
                dongu.call_soon_threadsafe(self._dagit, surec, alici.recv())
                sure = aralik_sn() + SESSIZLIK_SN
        except (EOFError, OSError):
            pass  # alt surec kapandi
        except RuntimeError:
            pass  # olay dongusu kapandi: uygulama kapaniyor
        finally:
            alici.close()
            try:
                dongu.call_soon_threadsafe(self._bitti, surec)
            except RuntimeError:
                pass  # uygulama kapanmis

    def _dagit(self, surec, mesaj: dict) -> None:
        if surec is not self._surec:
            return  # durdurulmus eski simulasyonun gec kalan mesaji
        self._son_mesaj = mesaj
        if not self._ilk_mesaj.done():
            self._ilk_mesaj.set_result(True)
        for kuyruk in self._izleyiciler:
            self._koy(kuyruk, mesaj)

    def _bitti(self, surec) -> None:
        if surec is not self._surec:
            return  # biz durdurduk, hata degil
        log.error("Canli simulasyon beklenmedik sekilde durdu.")
        self._son_hata = time.monotonic()
        self.durdur()

    @staticmethod
    def _koy(kuyruk: asyncio.Queue, mesaj: dict | None) -> None:
        if kuyruk.full():
            kuyruk.get_nowait()
        kuyruk.put_nowait(mesaj)
