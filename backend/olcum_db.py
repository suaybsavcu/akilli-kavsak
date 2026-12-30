"""Olcumler: SQLite'ta ``olcumler`` tablosu. Biten her gercek simulasyonun sonucu bir satirdir.

``kavsaklar`` tablosuyla ayni dosyada durur (KAVSAK_DB, bkz. kavsak_db.py).

Yalnizca GERCEK (veri_kaynagi "ai") sonuclar yazilir. /ozet cevabinda "bu veri sahte" diyen
bir alan yok; sahte sonuc buraya girerse panel onu gercek olcum gibi gosterir.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone

import kavsak_db

# ai/src/servis.py'deki ozet_hesapla'nin olctugu yontem. Yontem degisirse burasi da degismeli:
# baska yontemin eski olcumleri tabloda kalir ama /ozet'te gosterilmez.
YONTEM = "max_pressure"

SEMA = """
CREATE TABLE IF NOT EXISTS olcumler (
    id              INTEGER PRIMARY KEY,
    kavsak_id       INTEGER NOT NULL,
    senaryo         TEXT    NOT NULL,
    zaman           TEXT    NOT NULL,
    sabit_bekleme   REAL    NOT NULL,
    sabit_yolculuk  REAL    NOT NULL,
    sabit_gecen     INTEGER NOT NULL,
    ai_bekleme      REAL    NOT NULL,
    ai_yolculuk     REAL    NOT NULL,
    ai_gecen        INTEGER NOT NULL,
    fark_bekleme    REAL    NOT NULL,
    fark_yolculuk   REAL    NOT NULL,
    yontem          TEXT    NOT NULL DEFAULT 'dqn'
)
"""


def _baglan() -> sqlite3.Connection:
    yol = kavsak_db.db_yolu()
    yol.parent.mkdir(parents=True, exist_ok=True)
    baglanti = sqlite3.connect(yol)
    baglanti.row_factory = sqlite3.Row
    baglanti.execute(SEMA)
    if "yontem" not in {s["name"] for s in baglanti.execute("PRAGMA table_info(olcumler)")}:
        # Bu sutundan once acilmis tablo: icindeki butun olcumler DQN'indi
        try:
            baglanti.execute("ALTER TABLE olcumler ADD COLUMN yontem TEXT NOT NULL DEFAULT 'dqn'")
        except sqlite3.OperationalError as hata:
            if "duplicate column" not in str(hata):   # ayni anda baska bir istek ekledi
                raise
    return baglanti


def kaydet(ozet: dict) -> None:
    """Bir /ozet sonucunu yeni satir olarak ekler. Eskiler silinmez: gecmis de kalsin."""
    # Degerler SQL metnine yapistirilmaz, ? ile ayri gonderilir (SQL enjeksiyonuna karsi).
    with closing(_baglan()) as baglanti, baglanti:
        baglanti.execute(
            "INSERT INTO olcumler (kavsak_id, senaryo, zaman, sabit_bekleme, sabit_yolculuk, sabit_gecen,"
            " ai_bekleme, ai_yolculuk, ai_gecen, fark_bekleme, fark_yolculuk, yontem)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                ozet["kavsak_id"],
                ozet["senaryo"],
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                ozet["sabit"]["ort_bekleme_sn"],
                ozet["sabit"]["ort_yolculuk_sn"],
                ozet["sabit"]["gecen_arac"],
                ozet["ai"]["ort_bekleme_sn"],
                ozet["ai"]["ort_yolculuk_sn"],
                ozet["ai"]["gecen_arac"],
                ozet["fark_yuzde"]["bekleme"],
                ozet["fark_yuzde"]["yolculuk"],
                YONTEM,
            ),
        )


def son_olcum(kavsak_id: int, senaryo: str) -> dict | None:
    """Guncel yontemin en yeni olcumu, /ozet JSON'u biciminde (``ad`` haric). Yoksa None."""
    with closing(_baglan()) as baglanti:
        s = baglanti.execute(
            "SELECT * FROM olcumler WHERE kavsak_id = ? AND senaryo = ? AND yontem = ? ORDER BY id DESC LIMIT 1",
            (kavsak_id, senaryo, YONTEM),
        ).fetchone()
    if s is None:
        return None
    return {
        "kavsak_id": s["kavsak_id"],
        "senaryo": s["senaryo"],
        "sabit": {
            "ort_bekleme_sn": s["sabit_bekleme"],
            "ort_yolculuk_sn": s["sabit_yolculuk"],
            "gecen_arac": s["sabit_gecen"],
        },
        "ai": {
            "ort_bekleme_sn": s["ai_bekleme"],
            "ort_yolculuk_sn": s["ai_yolculuk"],
            "gecen_arac": s["ai_gecen"],
        },
        "fark_yuzde": {"bekleme": s["fark_bekleme"], "yolculuk": s["fark_yolculuk"]},
    }
