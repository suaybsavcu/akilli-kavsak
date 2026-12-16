"""CORS ve denetim modulu testleri."""

import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import denetim
import guvenlik

FRONTEND = "http://localhost:3000"


def _uygulama():
    app = FastAPI()
    guvenlik.cors_ekle(app)

    @app.get("/api/health")
    def health():
        return {"durum": "ayakta"}

    return TestClient(app)


def test_cors_frontend_adresine_izin_verir(monkeypatch):
    monkeypatch.setenv(guvenlik.ORTAM_DEGISKENI, FRONTEND)
    cevap = _uygulama().get("/api/health", headers={"Origin": FRONTEND})
    assert cevap.headers["access-control-allow-origin"] == FRONTEND


def test_cors_baska_siteye_izin_vermez(monkeypatch):
    monkeypatch.setenv(guvenlik.ORTAM_DEGISKENI, FRONTEND)
    cevap = _uygulama().get("/api/health", headers={"Origin": "https://kotu-site.example"})
    assert "access-control-allow-origin" not in cevap.headers


def test_cors_on_kontrol_api_anahtari_basligina_izin_verir(monkeypatch):
    monkeypatch.setenv(guvenlik.ORTAM_DEGISKENI, FRONTEND)
    cevap = _uygulama().options(
        "/api/health",
        headers={
            "Origin": FRONTEND,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "X-API-Key",
        },
    )
    assert cevap.status_code == 200
    assert "x-api-key" in cevap.headers["access-control-allow-headers"].lower()


def test_cors_yildiz_yasak(monkeypatch):
    monkeypatch.setenv(guvenlik.ORTAM_DEGISKENI, "*")
    with pytest.raises(ValueError):
        guvenlik.cors_ekle(FastAPI())


def test_cors_tanimsizsa_kapali(monkeypatch):
    monkeypatch.delenv(guvenlik.ORTAM_DEGISKENI, raising=False)
    cevap = _uygulama().get("/api/health", headers={"Origin": FRONTEND})
    assert "access-control-allow-origin" not in cevap.headers


def test_denetim_gizli_alan_adlarini_reddeder():
    with pytest.raises(ValueError):
        denetim.kaydet("deneme", anahtar="gizli")


def test_denetim_log_enjeksiyonunu_onler(gecici_denetim_logu):
    """Alan icindeki satir sonu yeni bir sahte log satiri olusturamaz."""
    denetim.kaydet("deneme", yol='/x\n{"olay": "sahte_admin_girisi"}')
    satirlar = gecici_denetim_logu.read_text(encoding="utf-8").splitlines()
    assert len(satirlar) == 1
    assert json.loads(satirlar[0])["olay"] == "deneme"


def test_ai_servisi_yokken_sahte_simulasyon_calisir(monkeypatch):
    import calistirici

    monkeypatch.setenv("SAHTE_SIMULASYON_SN", "0")
    sonuc, kaynak = calistirici.calistir("gece")
    assert kaynak == "sahte"
    assert sonuc["senaryo"] == "gece"
    assert set(sonuc) >= {"sabit", "ai", "fark_yuzde"}
