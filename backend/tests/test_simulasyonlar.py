"""Simulasyon uclari, istek siniri ve denetim logu testleri."""

import json
import threading
import time

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import auth
import calistirici
from routers import simulasyonlar

ANAHTAR = "test-anahtari"
BASLIK = {"X-API-Key": ANAHTAR}


def _hizli_calistir(senaryo):
    return {"senaryo": senaryo, "test": True}, "sahte"


@pytest.fixture
def istemci(monkeypatch):
    monkeypatch.setenv(auth.ORTAM_DEGISKENI, ANAHTAR)
    monkeypatch.setattr(calistirici, "calistir", _hizli_calistir)

    # Her test temiz baslasin
    simulasyonlar.depo.sifirla()
    simulasyonlar.ip_siniri.sifirla()
    simulasyonlar.anahtar_siniri.sifirla()
    monkeypatch.setattr(simulasyonlar.depo, "max_eszamanli", 2)
    # Uc testleri hizli olsun: ayni surecte calistir. Ayri surec calistirici testlerinde.
    monkeypatch.setattr(simulasyonlar.depo, "ayri_surec", False)
    monkeypatch.setattr(simulasyonlar.ip_siniri, "limit", 60)
    monkeypatch.setattr(simulasyonlar.anahtar_siniri, "limit", 5)

    app = FastAPI()
    app.include_router(simulasyonlar.router)
    return TestClient(app)


def _bitmesini_bekle(istemci, run_id, sure=5.0):
    son = time.monotonic() + sure
    while time.monotonic() < son:
        govde = istemci.get(f"/api/simulasyonlar/{run_id}").json()
        if govde["durum"] in ("bitti", "hata"):
            return govde
        time.sleep(0.02)
    raise AssertionError("Simulasyon zamaninda bitmedi")


def _log_olaylari(yol):
    if not yol.exists():
        return []
    return [json.loads(satir) for satir in yol.read_text(encoding="utf-8").splitlines()]


# ---------------------------------------------------------------- kimlik


def test_anahtarsiz_baslatma_401(istemci):
    assert istemci.post("/api/simulasyonlar", json={"senaryo": "gece"}).status_code == 401


def test_durum_sorgusu_anahtar_istemez(istemci):
    run_id = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"]
    assert istemci.get(f"/api/simulasyonlar/{run_id}").status_code == 200


# ---------------------------------------------------------------- akis


def test_baslat_hemen_202_ve_run_id_doner(istemci):
    cevap = istemci.post("/api/simulasyonlar", json={"senaryo": "sabah_pik"}, headers=BASLIK)
    assert cevap.status_code == 202
    govde = cevap.json()
    assert len(govde["run_id"]) == 32
    assert govde["durum"] == "bekliyor"
    assert govde["senaryo"] == "sabah_pik"
    assert cevap.headers["Location"] == govde["durum_adresi"] == f"/api/simulasyonlar/{govde['run_id']}"


def test_simulasyon_biter_ve_sonuc_doner(istemci):
    run_id = istemci.post("/api/simulasyonlar", json={"senaryo": "gece"}, headers=BASLIK).json()["run_id"]
    govde = _bitmesini_bekle(istemci, run_id)
    assert govde["durum"] == "bitti"
    assert govde["sonuc"] == {"senaryo": "gece", "test": True}
    assert govde["veri_kaynagi"] == "sahte"
    assert govde["baslama_zamani"] and govde["bitis_zamani"]


def test_senaryo_verilmezse_varsayilan(istemci):
    govde = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()
    assert govde["senaryo"] == "varsayilan"


def test_durum_cevabi_anahtar_kimligini_sizdirmaz(istemci):
    run_id = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"]
    govde = _bitmesini_bekle(istemci, run_id)
    assert "anahtar_id" not in govde


def test_hata_olursa_durum_hata_ve_ic_detay_sizmaz(istemci, monkeypatch):
    def patlayan(senaryo):
        raise RuntimeError("C:/gizli/yol/sumo.exe bulunamadi")

    monkeypatch.setattr(calistirici, "calistir", patlayan)
    run_id = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"]
    govde = _bitmesini_bekle(istemci, run_id)
    assert govde["durum"] == "hata"
    assert "gizli" not in json.dumps(govde)
    assert govde["sonuc"] is None


# ---------------------------------------------------------------- girdi dogrulama


@pytest.mark.parametrize(
    "govde",
    [
        {"senaryo": "olmayan"},
        {"senaryo": "gece; rm -rf /"},
        {"senaryo": "../../etc/passwd"},
        {"senaryo": 5},
        {"senaryo": "gece", "fazladan": "alan"},
    ],
)
def test_gecersiz_girdi_422(istemci, govde):
    assert istemci.post("/api/simulasyonlar", json=govde, headers=BASLIK).status_code == 422


def test_olmayan_run_id_404(istemci):
    assert istemci.get("/api/simulasyonlar/" + "0" * 32).status_code == 404


def test_bicimsiz_run_id_422(istemci):
    assert istemci.get("/api/simulasyonlar/../../etc").status_code in (404, 422)
    assert istemci.get("/api/simulasyonlar/1").status_code == 422


def test_run_idler_tahmin_edilemez(istemci):
    idler = {istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"] for _ in range(2)}
    assert len(idler) == 2


# ---------------------------------------------------------------- kapasite ve istek siniri


def test_esszamanli_sinir_dolunca_503(istemci, monkeypatch):
    serbest = threading.Event()

    def bekleyen(senaryo):
        serbest.wait(5)
        return {}, "sahte"

    monkeypatch.setattr(calistirici, "calistir", bekleyen)
    monkeypatch.setattr(simulasyonlar.depo, "max_eszamanli", 1)
    try:
        assert istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).status_code == 202
        cevap = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK)
        assert cevap.status_code == 503
        assert "Retry-After" in cevap.headers
    finally:
        serbest.set()


def test_anahtar_basina_baslatma_siniri_429(istemci, monkeypatch):
    monkeypatch.setattr(simulasyonlar.anahtar_siniri, "limit", 3)
    monkeypatch.setattr(simulasyonlar.depo, "max_eszamanli", 100)
    kodlar = [istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).status_code for _ in range(4)]
    assert kodlar == [202, 202, 202, 429]


def test_ip_siniri_anahtar_kontrolunden_once_calisir(istemci, monkeypatch):
    """Anahtari deneme-yanilma ile bulmaya calisan biri de yavaslatilir."""
    monkeypatch.setattr(simulasyonlar.ip_siniri, "limit", 3)
    kodlar = [
        istemci.post("/api/simulasyonlar", json={}, headers={"X-API-Key": f"tahmin-{i}"}).status_code
        for i in range(5)
    ]
    assert kodlar == [401, 401, 401, 429, 429]


def test_429_retry_after_basligi_verir(istemci, monkeypatch):
    monkeypatch.setattr(simulasyonlar.ip_siniri, "limit", 1)
    istemci.get("/api/simulasyonlar/" + "0" * 32)
    cevap = istemci.get("/api/simulasyonlar/" + "0" * 32)
    assert cevap.status_code == 429
    assert 1 <= int(cevap.headers["Retry-After"]) <= 61


# ---------------------------------------------------------------- denetim logu


def test_denetim_logu_baslatma_ve_bitisi_kaydeder(istemci, gecici_denetim_logu):
    run_id = istemci.post("/api/simulasyonlar", json={"senaryo": "gece"}, headers=BASLIK).json()["run_id"]
    _bitmesini_bekle(istemci, run_id)
    olaylar = {o["olay"]: o for o in _log_olaylari(gecici_denetim_logu)}

    baslama = olaylar["simulasyon_baslatildi"]
    assert baslama["run_id"] == run_id
    assert baslama["senaryo"] == "gece"
    assert baslama["anahtar_id"] == auth.anahtar_kimligi(ANAHTAR)
    assert baslama["ip"]
    assert "zaman" in baslama
    assert olaylar["simulasyon_bitti"]["run_id"] == run_id


def test_denetim_logu_anahtarin_kendisini_asla_icermez(istemci, gecici_denetim_logu):
    run_id = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"]
    _bitmesini_bekle(istemci, run_id)
    istemci.post("/api/simulasyonlar", json={}, headers={"X-API-Key": "yanlis-anahtar-denemesi"})
    metin = gecici_denetim_logu.read_text(encoding="utf-8")
    assert ANAHTAR not in metin
    assert "yanlis-anahtar-denemesi" not in metin


def test_denetim_logu_yetkisiz_denemeyi_kaydeder(istemci, gecici_denetim_logu):
    istemci.post("/api/simulasyonlar", json={})
    olay = _log_olaylari(gecici_denetim_logu)[-1]
    assert olay["olay"] == "yetkisiz_istek"
    assert olay["neden"] == "eksik"
    assert olay["yol"] == "/api/simulasyonlar"


def test_istek_siniri_logu_sismez(istemci, monkeypatch, gecici_denetim_logu):
    """Saldirgan 100 istek atsa bile pencere basina tek 'sinir asildi' satiri yazilir."""
    monkeypatch.setattr(simulasyonlar.ip_siniri, "limit", 1)
    for _ in range(20):
        istemci.get("/api/simulasyonlar/" + "0" * 32)
    asimlar = [o for o in _log_olaylari(gecici_denetim_logu) if o["olay"] == "istek_siniri_asildi"]
    assert len(asimlar) == 1


# ---------------------------------------------------------------- zaman asimi


def test_zaman_asimi_durumu_hata_yapar_ve_loglanir(istemci, monkeypatch, gecici_denetim_logu):
    def asan(senaryo, sure):
        raise calistirici.ZamanAsimi("test")

    monkeypatch.setattr(simulasyonlar.depo, "ayri_surec", True)
    monkeypatch.setattr(calistirici, "ayri_surecte_calistir", asan)
    run_id = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"]
    govde = _bitmesini_bekle(istemci, run_id)
    assert govde["durum"] == "hata"
    assert "zaman asimi" in govde["hata"]
    olaylar = [o["olay"] for o in _log_olaylari(gecici_denetim_logu)]
    assert "simulasyon_zaman_asimi" in olaylar


def test_zaman_asimindan_sonra_kapasite_bosalir(istemci, monkeypatch):
    """Takilan simulasyon oldurulunce yeni simulasyon baslatilabilmeli."""

    def asan(senaryo, sure):
        raise calistirici.ZamanAsimi("test")

    monkeypatch.setattr(simulasyonlar.depo, "max_eszamanli", 1)
    monkeypatch.setattr(simulasyonlar.depo, "ayri_surec", True)
    monkeypatch.setattr(calistirici, "ayri_surecte_calistir", asan)
    run_id = istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).json()["run_id"]
    _bitmesini_bekle(istemci, run_id)
    assert istemci.post("/api/simulasyonlar", json={}, headers=BASLIK).status_code == 202


# ---------------------------------------------------------------- govde okunmadan onceki korumalar


def test_bozuk_json_ip_sinirini_atlatamaz(istemci, monkeypatch):
    monkeypatch.setattr(simulasyonlar.ip_siniri, "limit", 3)
    kodlar = [
        istemci.post("/api/simulasyonlar", content=b"{", headers={"Content-Type": "application/json"}).status_code
        for _ in range(5)
    ]
    assert kodlar == [422, 422, 422, 429, 429]


def _parcali(boyut):
    """Content-Length olmadan (chunked) gonderilen govde."""
    yield b" " * boyut


@pytest.mark.parametrize("parcali", [False, True])
def test_buyuk_govde_413(istemci, parcali):
    boyut = simulasyonlar.MAX_GOVDE_BAYT + 1
    govde = _parcali(boyut) if parcali else b" " * boyut
    cevap = istemci.post("/api/simulasyonlar", content=govde, headers=BASLIK)
    assert cevap.status_code == 413


def test_sinirdaki_govde_kabul_edilir(istemci):
    govde = b'{"senaryo":"gece"}'.ljust(simulasyonlar.MAX_GOVDE_BAYT)
    cevap = istemci.post(
        "/api/simulasyonlar", content=govde, headers={**BASLIK, "Content-Type": "application/json"}
    )
    assert cevap.status_code == 202
    assert cevap.json()["senaryo"] == "gece"
