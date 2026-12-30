"""GET /api/kavsaklar/{id}/ozet ve olcumler tablosu testleri."""

import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

import calistirici
import kavsak_db
import olcum_db
from main import app
from routers import ozet as ozet_router
from routers.simulasyonlar import SimulasyonDeposu

# docs/ekip/mimari.md'deki ornek, birebir.
SOZLESME = {
    "kavsak_id": 1,
    "ad": "Diyarbakır - prototip kavşak",
    "senaryo": "varsayilan",
    "sabit": {"ort_bekleme_sn": 77.2, "ort_yolculuk_sn": 135.8, "gecen_arac": 2120},
    "ai": {"ort_bekleme_sn": 7.8, "ort_yolculuk_sn": 52.9, "gecen_arac": 2212},
    "fark_yuzde": {"bekleme": -89.9, "yolculuk": -61.0},
}
YENI = {**SOZLESME, "ai": {"ort_bekleme_sn": 10.0, "ort_yolculuk_sn": 60.0, "gecen_arac": 2200}}


@pytest.fixture
def sonuclar(tmp_path, monkeypatch):
    """ai/results yerine gecici klasor: test, repodaki dosyalarin degismesinden etkilenmesin."""
    monkeypatch.setattr(calistirici, "AI_SRC", tmp_path / "ai" / "src")
    klasor = tmp_path / "ai" / "results"
    klasor.mkdir(parents=True)
    return klasor


@pytest.fixture
def istemci(sonuclar):
    ozet_router.ip_siniri.sifirla()
    return TestClient(app)


def _dosya_yaz(klasor, ozet):
    (klasor / f"ozet_{ozet['senaryo']}.json").write_text(json.dumps(ozet), encoding="utf-8")


def test_hazir_dosyadan_sozlesme_bicimi(istemci, sonuclar):
    _dosya_yaz(sonuclar, SOZLESME)
    cevap = istemci.get("/api/kavsaklar/1/ozet")
    assert cevap.status_code == 200
    assert cevap.json() == SOZLESME


def test_tablodan_sozlesme_bicimi(istemci):
    olcum_db.kaydet(SOZLESME)
    assert istemci.get("/api/kavsaklar/1/ozet").json() == SOZLESME


def test_en_yeni_olcum_dosyadan_once_gelir(istemci, sonuclar):
    _dosya_yaz(sonuclar, SOZLESME)
    olcum_db.kaydet(SOZLESME)
    olcum_db.kaydet(YENI)
    assert istemci.get("/api/kavsaklar/1/ozet").json() == YENI


def test_eski_tablodaki_dqn_olcumu_gosterilmez(istemci, sonuclar, gecici_veritabani):
    """yontem sutunu olmayan eski tablo: satirlari DQN'in, Max Pressure sonucu diye sunulmamali."""
    b = sqlite3.connect(gecici_veritabani)
    with b:
        b.execute(
            "CREATE TABLE olcumler (id INTEGER PRIMARY KEY, kavsak_id INTEGER, senaryo TEXT, zaman TEXT,"
            " sabit_bekleme REAL, sabit_yolculuk REAL, sabit_gecen INTEGER, ai_bekleme REAL, ai_yolculuk REAL,"
            " ai_gecen INTEGER, fark_bekleme REAL, fark_yolculuk REAL)"
        )
        b.execute("INSERT INTO olcumler VALUES (1, 1, 'varsayilan', '', 77.2, 135.8, 2120, 23.9, 76.2, 2189, -69.1, -43.9)")
    b.close()
    _dosya_yaz(sonuclar, SOZLESME)
    assert istemci.get("/api/kavsaklar/1/ozet").json() == SOZLESME
    olcum_db.kaydet(YENI)
    assert istemci.get("/api/kavsaklar/1/ozet").json() == YENI


def test_senaryolar_karismiyor(istemci):
    olcum_db.kaydet(SOZLESME)
    olcum_db.kaydet({**YENI, "senaryo": "gece"})
    assert istemci.get("/api/kavsaklar/1/ozet").json() == SOZLESME
    assert istemci.get("/api/kavsaklar/1/ozet?senaryo=gece").json()["senaryo"] == "gece"


def test_olcum_yoksa_404_ve_simulasyon_baslamaz(istemci, monkeypatch):
    def cagrilmamali(*_):
        raise AssertionError("GET /ozet simulasyon baslatti")

    monkeypatch.setattr(calistirici, "calistir", cagrilmamali)
    monkeypatch.setattr(calistirici, "ayri_surecte_calistir", cagrilmamali)
    assert istemci.get("/api/kavsaklar/1/ozet").status_code == 404


def test_olmayan_kavsak_404(istemci, sonuclar):
    _dosya_yaz(sonuclar, SOZLESME)
    assert istemci.get("/api/kavsaklar/99/ozet").status_code == 404


def test_baska_kavsaga_prototipin_sonucu_verilmez(istemci, sonuclar, gecici_veritabani):
    _dosya_yaz(sonuclar, SOZLESME)
    kavsak_db.kavsaklari_getir()  # tabloyu kur
    b = sqlite3.connect(gecici_veritabani)
    with b:
        b.execute(
            "INSERT INTO kavsaklar (id, ad, ilce, enlem, boylam, serit_sayisi) VALUES (2, 'X', 'Sur', 37.9, 40.2, 4)"
        )
    b.close()
    assert istemci.get("/api/kavsaklar/2/ozet").status_code == 404


@pytest.mark.parametrize("adres", ["/api/kavsaklar/1/ozet?senaryo=../../.env", "/api/kavsaklar/abc/ozet"])
def test_gecersiz_girdi_422(istemci, adres):
    assert istemci.get(adres).status_code == 422


def test_istek_siniri_429(istemci, monkeypatch):
    monkeypatch.setattr(ozet_router.ip_siniri, "limit", 1)
    istemci.get("/api/kavsaklar/1/ozet")
    assert istemci.get("/api/kavsaklar/1/ozet").status_code == 429


@pytest.mark.parametrize("kaynak, kayitli", [("ai", True), ("sahte", False)])
def test_yalnizca_gercek_simulasyon_kaydedilir(monkeypatch, kaynak, kayitli):
    monkeypatch.setattr(calistirici, "calistir", lambda senaryo: (SOZLESME, kaynak))
    depo = SimulasyonDeposu(max_eszamanli=1, ayri_surec=False)
    run_id = depo.olustur("varsayilan", "test")["run_id"]
    depo._havuz.shutdown(wait=True)
    assert depo.getir(run_id)["durum"] == "bitti"
    assert (olcum_db.son_olcum(1, "varsayilan") is not None) == kayitli


def test_kayit_hatasi_sonucu_kaybettirmez(monkeypatch):
    monkeypatch.setattr(calistirici, "calistir", lambda senaryo: ({"eksik": True}, "ai"))
    depo = SimulasyonDeposu(max_eszamanli=1, ayri_surec=False)
    run_id = depo.olustur("varsayilan", "test")["run_id"]
    depo._havuz.shutdown(wait=True)
    assert depo.getir(run_id)["durum"] == "bitti"
