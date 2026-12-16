"""auth.py testleri.

Yakup'un iskeleti henuz olmadigi icin burada kucuk bir deneme uygulamasi kuruyoruz:
bir acik uc (/acik) ve bir korumali uc (/korumali).
"""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

import auth

ANAHTAR = "test-anahtari-1"
IKINCI_ANAHTAR = "test-anahtari-2"


@pytest.fixture
def istemci(monkeypatch):
    monkeypatch.setenv(auth.ORTAM_DEGISKENI, f"{ANAHTAR}, {IKINCI_ANAHTAR}")

    app = FastAPI()

    @app.get("/acik")
    def acik():
        return {"durum": "herkese acik"}

    @app.post("/korumali")
    def korumali(anahtar_id: str = Depends(auth.api_anahtari_gerekli)):
        return {"durum": "girdin", "anahtar_id": anahtar_id}

    return TestClient(app)


def test_acik_uc_anahtarsiz_calisir(istemci):
    assert istemci.get("/acik").status_code == 200


def test_anahtarsiz_istek_401_alir(istemci):
    cevap = istemci.post("/korumali")
    assert cevap.status_code == 401
    assert cevap.headers["WWW-Authenticate"] == "ApiKey"


def test_yanlis_anahtar_401_alir(istemci):
    cevap = istemci.post("/korumali", headers={"X-API-Key": "yanlis"})
    assert cevap.status_code == 401


def test_bos_anahtar_401_alir(istemci):
    cevap = istemci.post("/korumali", headers={"X-API-Key": ""})
    assert cevap.status_code == 401


def test_eksik_ve_yanlis_anahtar_ayni_mesaji_alir(istemci):
    """Saldirgan, anahtarin eksik mi yanlis mi oldugunu ayirt edememeli."""
    eksik = istemci.post("/korumali").json()
    yanlis = istemci.post("/korumali", headers={"X-API-Key": "yanlis"}).json()
    assert eksik == yanlis


def test_dogru_anahtar_gecer(istemci):
    cevap = istemci.post("/korumali", headers={"X-API-Key": ANAHTAR})
    assert cevap.status_code == 200
    assert cevap.json()["durum"] == "girdin"


def test_ikinci_anahtar_da_gecer_rotasyon(istemci):
    cevap = istemci.post("/korumali", headers={"X-API-Key": IKINCI_ANAHTAR})
    assert cevap.status_code == 200


def test_anahtarin_parcasi_gecmez(istemci):
    cevap = istemci.post("/korumali", headers={"X-API-Key": ANAHTAR[:-1]})
    assert cevap.status_code == 401


def test_cevap_anahtarin_kendisini_degil_parmak_izini_doner(istemci):
    cevap = istemci.post("/korumali", headers={"X-API-Key": ANAHTAR})
    anahtar_id = cevap.json()["anahtar_id"]
    assert ANAHTAR not in anahtar_id
    assert anahtar_id == auth.anahtar_kimligi(ANAHTAR)


def test_anahtar_tanimli_degilse_herkes_reddedilir(istemci, monkeypatch):
    """Guvenli varsayilan: API_KEYS bos unutulursa kapi acik kalmamali."""
    monkeypatch.setenv(auth.ORTAM_DEGISKENI, "")
    cevap = istemci.post("/korumali", headers={"X-API-Key": ""})
    assert cevap.status_code == 401


def test_sadece_virgul_ve_bosluk_da_tanimsiz_sayilir(monkeypatch):
    monkeypatch.setenv(auth.ORTAM_DEGISKENI, " , ,")
    assert auth.gecerli_anahtarlar() == []
