"""Kavsak bilgileri: SQLite'ta ``kavsaklar`` tablosu.

Tablo panelin kendi ihtiyaci (kavsak adi, ilcesi, konumu, serit sayisi). Olcumler Yakup'un
``olcumler`` tablosunda; bu tablo yalnizca "hangi kavsaklar var" sorusuna cevap verir.

Dosya yolu KAVSAK_DB ortam degiskeninden okunur; bos ise ``backend/veri/kavsaklar.db``.
Tablo yoksa ilk kullanimda kurulur ve prototip kavsagin kaydi eklenir.
"""

from __future__ import annotations

import os
import sqlite3
import threading
from pathlib import Path

ORTAM_DEGISKENI = "KAVSAK_DB"
VARSAYILAN_YOL = Path(__file__).resolve().parent / "veri" / "kavsaklar.db"

SEMA = """
CREATE TABLE IF NOT EXISTS kavsaklar (
    id           INTEGER PRIMARY KEY,
    ad           TEXT    NOT NULL,
    ilce         TEXT    NOT NULL,
    enlem        REAL    NOT NULL CHECK (enlem  BETWEEN -90  AND 90),
    boylam       REAL    NOT NULL CHECK (boylam BETWEEN -180 AND 180),
    serit_sayisi INTEGER NOT NULL CHECK (serit_sayisi > 0)
)
"""

# Prototip kavsak. Ad, ai/src/servis.py'deki KAVSAK_AD ile ayni (panel /ozet'te de bunu gosteriyor).
# Konum: ai/data/kavsak.osm'deki dort trafik isiginin (Turgut Ozal Bulvari x Dicle Kent Bulvari)
# ortasi. Serit sayisi: simulasyon modelindeki giris seritleri (ai/data/sade.edg.xml):
# dogu ve bati 2'ser, kuzey ve guney 1'er = 6.
# Ilce: haritada Baglar-Kayapinar ilce siniri kavsagin yanindan geciyor; kesinlesince duzeltilir.
PROTOTIP = {
    "id": 1,
    "ad": "Diyarbakır - prototip kavşak",
    "ilce": "Bağlar / Kayapınar",
    "enlem": 37.933664,
    "boylam": 40.195836,
    "serit_sayisi": 6,
}

_kilit = threading.Lock()


def db_yolu() -> Path:
    deger = os.environ.get(ORTAM_DEGISKENI, "").strip()
    return Path(deger) if deger else VARSAYILAN_YOL


def _baglan() -> sqlite3.Connection:
    yol = db_yolu()
    yol.parent.mkdir(parents=True, exist_ok=True)
    baglanti = sqlite3.connect(yol)
    baglanti.row_factory = sqlite3.Row
    return baglanti


def kur(baglanti: sqlite3.Connection) -> None:
    """Tabloyu kurar; bossa prototip kavsagi ekler. Tekrar cagrilmasi zararsizdir."""
    with _kilit, baglanti:
        baglanti.execute(SEMA)
        bos = baglanti.execute("SELECT COUNT(*) FROM kavsaklar").fetchone()[0] == 0
        if bos:
            baglanti.execute(
                "INSERT INTO kavsaklar (id, ad, ilce, enlem, boylam, serit_sayisi)"
                " VALUES (:id, :ad, :ilce, :enlem, :boylam, :serit_sayisi)",
                PROTOTIP,
            )


def kavsaklari_getir() -> list[dict]:
    """Kayitli butun kavsaklar, id sirasiyla."""
    baglanti = _baglan()
    try:
        kur(baglanti)
        satirlar = baglanti.execute(
            "SELECT id, ad, ilce, enlem, boylam, serit_sayisi FROM kavsaklar ORDER BY id"
        ).fetchall()
        return [dict(s) for s in satirlar]
    finally:
        baglanti.close()
