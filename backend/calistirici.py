"""Simulasyonu gercekten calistiran parca: AI tarafina (Suayb'in servis.py'si) kopru.

``ai/src/servis.py`` henuz yazilmadi. O gelene kadar burasi mimari.md'deki ornek
sonucu donen SAHTE bir simulasyon kullanir. Sonucta ``veri_kaynagi`` alani
"sahte" ya da "ai" olur; panel sahte veriyi gercek sanmasin.

``ai/`` klasorune dokunmuyoruz; yalnizca oradaki fonksiyonu cagiriyoruz.
"""

from __future__ import annotations

import logging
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
