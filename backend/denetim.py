"""Denetim logu (audit log): kim, ne zaman, ne yapti.

Her olay ``logs/denetim.log`` dosyasina tek satirlik JSON olarak eklenir (JSON Lines).

Neden JSON?
- Makine okuyabilir: ``grep``, ``jq`` ya da ileride bir log sistemiyle aranabilir.
- Log enjeksiyonunu onler: bir alanin icinde satir sonu (\\n) olsa bile JSON onu
  ``\\n`` olarak kacirir. Saldirgan sahte bir log satiri uyduramaz.

Kural: loga ASLA anahtar, sifre ya da token yazilmaz. Anahtar yerine ``anahtar_id``
(auth.anahtar_kimligi ile uretilen parmak izi) yazilir. Bu kural asagida kodla da korunur.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

ORTAM_DEGISKENI = "DENETIM_LOG_DOSYASI"
VARSAYILAN_DOSYA = Path(__file__).resolve().parent / "logs" / "denetim.log"

# Yanlislikla gizli deger yazilmasin diye bu adlarla alan kabul edilmez.
YASAK_ALANLAR = {"anahtar", "api_key", "x_api_key", "sifre", "parola", "token", "secret"}

log = logging.getLogger("akilli_kavsak.denetim")
_kilit = threading.Lock()  # ayni anda iki istek ayni dosyaya yazarsa satirlar karismasin


def _dosya_yolu() -> Path:
    return Path(os.environ.get(ORTAM_DEGISKENI) or VARSAYILAN_DOSYA)


def kaydet(olay: str, **alanlar: object) -> None:
    """Bir olayi denetim loguna ekler.

    Ornek: ``kaydet("simulasyon_baslatildi", anahtar_id="ab12...", ip="1.2.3.4", run_id="...")``
    """
    yasak = YASAK_ALANLAR.intersection(alanlar)
    if yasak:
        raise ValueError(f"Denetim loguna gizli deger yazilamaz: {sorted(yasak)}")

    satir = {
        "zaman": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "olay": olay,
        **alanlar,
    }
    metin = json.dumps(satir, ensure_ascii=False, default=str)

    yol = _dosya_yolu()
    try:
        with _kilit:
            yol.parent.mkdir(parents=True, exist_ok=True)
            with yol.open("a", encoding="utf-8") as dosya:
                dosya.write(metin + "\n")
    except OSError:
        # Log yazilamadi diye kullanicinin istegi cokmesin; ama sunucu sahibi mutlaka gormeli.
        log.exception("Denetim logu yazilamadi: %s", yol)
