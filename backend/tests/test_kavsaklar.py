"""GET /api/kavsaklar ve kavsaklar tablosu testleri."""

import sqlite3

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import kavsak_db
from routers import kavsaklar


@pytest.fixture
def db(tmp_path, monkeypatch):
    """Her test kendi gecici veritabanini kullanir; gercek backend/veri/ dosyasina dokunulmaz."""
    yol = tmp_path / "kavsaklar.db"
    monkeypatch.setenv(kavsak_db.ORTAM_DEGISKENI, str(yol))
    return yol


@pytest.fixture
def istemci(db, monkeypatch):
    kavsaklar.ip_siniri.sifirla()
    monkeypatch.setattr(kavsaklar.ip_siniri, "limit", 60)
    app = FastAPI()
    app.include_router(kavsaklar.router)
    return TestClient(app)


def test_prototip_kavsak_donuyor(istemci):
    cevap = istemci.get("/api/kavsaklar")
    assert cevap.status_code == 200
    assert cevap.json() == [kavsak_db.PROTOTIP]


def test_ad_ozet_ile_ayni(istemci):
    # Panel /ozet'teki adla bu listeyi eslestiriyor; ai/src/servis.py'deki KAVSAK_AD ile ayni olmali.
    assert istemci.get("/api/kavsaklar").json()[0]["ad"] == "Diyarbakır - prototip kavşak"


def test_tablo_ilk_istekte_kuruluyor(istemci, db):
    assert not db.exists()
    istemci.get("/api/kavsaklar")
    with sqlite3.connect(db) as b:
        assert b.execute("SELECT COUNT(*) FROM kavsaklar").fetchone()[0] == 1


def test_tekrar_kurulum_kaydi_cogaltmiyor(istemci):
    for _ in range(3):
        istemci.get("/api/kavsaklar")
    assert len(istemci.get("/api/kavsaklar").json()) == 1


def test_eklenen_kavsak_listede_sirayla(istemci, db):
    istemci.get("/api/kavsaklar")  # tabloyu kur
    with sqlite3.connect(db) as b:
        b.execute(
            "INSERT INTO kavsaklar (id, ad, ilce, enlem, boylam, serit_sayisi) VALUES (2, 'Deneme', 'Sur', 37.91, 40.23, 4)"
        )
    liste = istemci.get("/api/kavsaklar").json()
    assert [k["id"] for k in liste] == [1, 2]
    assert liste[1]["ad"] == "Deneme"


def test_gecersiz_konum_tabloya_girmiyor(istemci, db):
    istemci.get("/api/kavsaklar")
    with sqlite3.connect(db) as b, pytest.raises(sqlite3.IntegrityError):
        b.execute(
            "INSERT INTO kavsaklar (id, ad, ilce, enlem, boylam, serit_sayisi) VALUES (3, 'X', 'Y', 120, 40, 2)"
        )


def test_yazma_yontemleri_yok(istemci):
    # Liste salt okunur: POST/PUT/DELETE tanimli degil.
    assert istemci.post("/api/kavsaklar", json={}).status_code == 405
    assert istemci.delete("/api/kavsaklar").status_code == 405


def test_istek_siniri_429(istemci, monkeypatch):
    monkeypatch.setattr(kavsaklar.ip_siniri, "limit", 2)
    assert istemci.get("/api/kavsaklar").status_code == 200
    assert istemci.get("/api/kavsaklar").status_code == 200
    cevap = istemci.get("/api/kavsaklar")
    assert cevap.status_code == 429
    assert "Retry-After" in cevap.headers
