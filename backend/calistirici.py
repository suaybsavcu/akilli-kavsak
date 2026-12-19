"""Simulasyonu gercekten calistiran parca: AI tarafina (Suayb'in servis.py'si) kopru.

``ai/src/servis.py`` yuklenemezse (dosya yoksa ya da SUMO / model paketleri kurulu
degilse) mimari.md'deki ornek sonucu donen SAHTE bir simulasyon kullanilir. Sonucta
``veri_kaynagi`` alani "sahte" ya da "ai" olur; panel sahte veriyi gercek sanmasin.
``SIMULASYON_KAYNAGI=sahte`` servis.py olsa bile sahte veriyi zorlar (demo ve testler icin).

``ai/`` klasorune dokunmuyoruz; yalnizca oradaki fonksiyonu cagiriyoruz.

Backend simulasyonu ``ayri_surecte_calistir`` ile AYRI BIR SURECTE (process) calistirir:
- Zaman asimi: takilan bir simulasyon suresi dolunca oldurulur. Thread oldurulemez,
  surec oldurulebilir.
- Yalitim: servis.py'nin os.chdir'i yalnizca kendi surecini etkiler; ayni anda
  calisan simulasyonlar birbirinin calisma klasorunu bozamaz.
- Cokme yalitimi: SUMO cokerse API sunucusu ayakta kalir.
"""

from __future__ import annotations

import logging
import multiprocessing
import os
import sys
import threading
import time
from pathlib import Path
from typing import Callable

AI_SRC = Path(__file__).resolve().parent.parent / "ai" / "src"

log = logging.getLogger("akilli_kavsak.calistirici")

_kilit = threading.Lock()
_yuklendi = False
_ai_fonksiyonu: Callable[[str], dict] | None = None


def _sahte_ozet(senaryo: str) -> dict:
    time.sleep(float(os.environ.get("SAHTE_SIMULASYON_SN", "2")))
    return {
        "kavsak_id": 1,
        "ad": "Diyarbakır - prototip kavşak",
        "senaryo": senaryo,
        "sabit": {"ort_bekleme_sn": 52.1, "ort_yolculuk_sn": 106.6, "gecen_arac": 2120},
        "ai": {"ort_bekleme_sn": 22.5, "ort_yolculuk_sn": 74.8, "gecen_arac": 2189},
        "fark_yuzde": {"bekleme": -56.8, "yolculuk": -29.8},
    }


def _ai_servisini_yukle() -> None:
    global _yuklendi, _ai_fonksiyonu
    with _kilit:
        if _yuklendi:
            return
        _yuklendi = True
        if os.environ.get("SIMULASYON_KAYNAGI", "").strip().lower() == "sahte":
            log.warning("SIMULASYON_KAYNAGI=sahte; SAHTE simulasyon kullaniliyor.")
            return
        if not (AI_SRC / "servis.py").exists():
            log.warning("ai/src/servis.py yok; SAHTE simulasyon kullaniliyor.")
            return
        if str(AI_SRC) not in sys.path:
            sys.path.insert(0, str(AI_SRC))
        try:
            import servis  # type: ignore[import-not-found]

            _ai_fonksiyonu = servis.ozet_hesapla
        except Exception:  # SUMO kurulu degilse vb.
            log.exception("ai/src/servis.py yuklenemedi; SAHTE simulasyon kullaniliyor.")


def calistir(senaryo: str) -> tuple[dict, str]:
    """Simulasyonu calistirir. (sonuc, veri_kaynagi) dondurur; veri_kaynagi "ai" ya da "sahte"."""
    _ai_servisini_yukle()
    if _ai_fonksiyonu is not None:
        return _ai_fonksiyonu(senaryo), "ai"
    return _sahte_ozet(senaryo), "sahte"


# ---------------------------------------------------------------- ayri surec + zaman asimi


class ZamanAsimi(Exception):
    """Simulasyon izin verilen surede bitmedi; alt surec olduruldu."""


class AltSurecHatasi(Exception):
    """Simulasyon alt surecinde bir hata oldu (ayrinti alt surecin loglarinda)."""


def _alt_surec_hedefi(senaryo: str, baglanti, hedef: Callable[[str], tuple[dict, str]] | None = None) -> None:
    """Alt surecte calisir. Sonucu boruyla (pipe) ana surece yollar.

    ``hedef`` yalnizca testler icin: ``calistir`` yerine baska bir fonksiyon.
    """
    if os.name == "posix":
        # Bu sureci yeni bir surec grubunun lideri yap. SUMO gibi bu surecin baslattigi
        # programlar da bu gruba girer; zaman asiminda grubun tamamini tek seferde oldururuz.
        os.setsid()
    try:
        sonuc, kaynak = (hedef or calistir)(senaryo)
        baglanti.send(("tamam", sonuc, kaynak))
    except Exception as hata:
        # Ayrinti bu surecin loguna; ana surece yalnizca hatanin turu gider.
        log.exception("Alt surecte simulasyon hatasi")
        baglanti.send(("hata", type(hata).__name__, None))
    finally:
        baglanti.close()


def _surec_agacini_oldur(pid: int) -> None:
    """Alt sureci VE onun baslattigi her seyi (ornegin SUMO) oldurur.

    Yalnizca alt sureci oldurmek yetmez: SUMO ayri bir program olarak calisir, ebeveyni
    olunce oksuz kalir ve CPU yemeye devam eder. Bu da zaman asimini (DoS korumasini) bosa cikarir.
    """
    if os.name == "posix":
        import signal

        for sinyal in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(pid, sinyal)  # alt surec setsid yaptigi icin grup kimligi = pid
            except (ProcessLookupError, PermissionError):
                return
            time.sleep(0.5)
    else:
        # Windows: /T alt surecin baslattigi tum surecleri de kapatir, /F zorla.
        import subprocess

        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, check=False)


def _sureci_kapat(surec) -> None:
    if surec.is_alive() and surec.pid is not None:
        _surec_agacini_oldur(surec.pid)
    if surec.is_alive():
        surec.kill()  # son care
    surec.join(5)
    if os.name == "posix" and surec.pid is not None:
        # Alt surec kendisi bitmis olsa bile grubunda geride kalan (oksuz) bir program varsa temizle.
        _surec_agacini_oldur(surec.pid)


def ayri_surecte_calistir(
    senaryo: str,
    zaman_asimi_sn: float,
    hedef: Callable[[str], tuple[dict, str]] | None = None,
) -> tuple[dict, str]:
    """``calistir``'i ayri bir surecte calistirir. Sure dolarsa sureci oldurup ZamanAsimi firlatir."""
    # "spawn": temiz bir Python sureci baslatir. Linux'taki varsayilan "fork", thread'li bir
    # programi (bizim sunucu) kopyalarken kilitlenmelere yol acabilir. Her isletim sisteminde
    # ayni davranis icin spawn kullaniyoruz.
    ctx = multiprocessing.get_context("spawn")
    alici, verici = ctx.Pipe(duplex=False)
    surec = ctx.Process(target=_alt_surec_hedefi, args=(senaryo, verici, hedef), daemon=True)
    surec.start()
    verici.close()  # ana surecte yazma ucunu kapat; alt surec olurse recv EOF alsin
    try:
        if not alici.poll(zaman_asimi_sn):
            raise ZamanAsimi(f"{zaman_asimi_sn} sn icinde bitmedi")
        try:
            durum, a, b = alici.recv()
        except EOFError as hata:
            raise AltSurecHatasi("Alt surec sonuc gondermeden kapandi") from hata
    finally:
        _sureci_kapat(surec)
        alici.close()

    if durum != "tamam":
        raise AltSurecHatasi(f"Alt surecte hata: {a}")
    return a, b
