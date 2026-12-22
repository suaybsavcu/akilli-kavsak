"""Denetim logu (audit log): kim, ne zaman, ne yapti.

Her olay ``logs/denetim.log`` dosyasina tek satirlik JSON olarak eklenir (JSON Lines).

Neden JSON?
- Makine okuyabilir: ``grep``, ``jq`` ya da ileride bir log sistemiyle aranabilir.
- Log enjeksiyonunu onler: bir alanin icinde satir sonu (\\n) olsa bile JSON onu
  ``\\n`` olarak kacirir. Saldirgan sahte bir log satiri uyduramaz.

Kural: loga ASLA anahtar, sifre ya da token yazilmaz. Anahtar yerine ``anahtar_id``
(auth.anahtar_kimligi ile uretilen parmak izi) yazilir. Bu kural asagida kodla da korunur.

Saklama: log IP adresi (kisisel veri) icerdigi icin sonsuza kadar tutulmaz. Her gunun ilk
kaydinda onceki gunun dosyasi ``denetim.log.YYYY-AA-GG`` adiyla ayrilir, ``DENETIM_SAKLAMA_GUN``
(varsayilan 90) gunden eski arsivler silinir. Silme yeni bir kayit yazilirken yapilir; sunucu
kapaliyken eski dosyalar durur.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ORTAM_DEGISKENI = "DENETIM_LOG_DOSYASI"
VARSAYILAN_DOSYA = Path(__file__).resolve().parent / "logs" / "denetim.log"
SAKLAMA_DEGISKENI = "DENETIM_SAKLAMA_GUN"
VARSAYILAN_SAKLAMA_GUN = 90

# Yanlislikla gizli deger yazilmasin diye bu adlarla alan kabul edilmez.
YASAK_ALANLAR = {"anahtar", "api_key", "x_api_key", "sifre", "parola", "token", "secret"}

log = logging.getLogger("akilli_kavsak.denetim")
_kilit = threading.Lock()  # ayni anda iki istek ayni dosyaya yazarsa satirlar karismasin
_son_bakim: tuple[Path, date] | None = None  # bakim gunde bir kez yeter


def _dosya_yolu() -> Path:
    return Path(os.environ.get(ORTAM_DEGISKENI) or VARSAYILAN_DOSYA)


def _bugun() -> date:
    return datetime.now(timezone.utc).date()


def _saklama_gunu() -> int:
    ham = os.environ.get(SAKLAMA_DEGISKENI, "").strip()
    if not ham:
        return VARSAYILAN_SAKLAMA_GUN
    if ham.isascii() and ham.isdigit() and 1 <= int(ham) <= 3650:
        return int(ham)
    log.error("%s gecersiz (%r); %d gun kullaniliyor.", SAKLAMA_DEGISKENI, ham, VARSAYILAN_SAKLAMA_GUN)
    return VARSAYILAN_SAKLAMA_GUN


def _gunluk_bakim(yol: Path) -> None:
    """Onceki gunun dosyasini ayirir, suresi dolan arsivleri siler. ``_kilit`` altinda cagrilir."""
    global _son_bakim
    bugun = _bugun()
    if _son_bakim == (yol, bugun):
        return

    if yol.exists():
        son_yazma = datetime.fromtimestamp(yol.stat().st_mtime, timezone.utc).date()
        if son_yazma < bugun:
            yol.replace(yol.with_name(f"{yol.name}.{son_yazma.isoformat()}"))

    en_eski = bugun - timedelta(days=_saklama_gunu())
    for arsiv in yol.parent.glob(f"{yol.name}.*"):
        try:
            gun = date.fromisoformat(arsiv.name[len(yol.name) + 1 :])
        except ValueError:
            continue  # bizim olusturdugumuz bir arsiv degil, dokunma
        if gun < en_eski:
            arsiv.unlink(missing_ok=True)

    _son_bakim = (yol, bugun)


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
            try:
                _gunluk_bakim(yol)
            except OSError:
                # Bakim basarisiz olsa da olay mutlaka yazilsin.
                log.exception("Denetim logu bakimi yapilamadi: %s", yol)
            with yol.open("a", encoding="utf-8") as dosya:
                dosya.write(metin + "\n")
    except OSError:
        # Log yazilamadi diye kullanicinin istegi cokmesin; ama sunucu sahibi mutlaka gormeli.
        log.exception("Denetim logu yazilamadi: %s", yol)
