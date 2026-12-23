"""main.py testleri: herkesin router'i gercek uygulamaya bagli mi?"""

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def istemci():
    return TestClient(app)


def test_health(istemci):
    cevap = istemci.get("/api/health")
    assert cevap.status_code == 200
    assert cevap.json() == {"durum": "ayakta"}


def test_swagger_acik(istemci):
    assert istemci.get("/docs").status_code == 200


def test_butun_routerlar_bagli(istemci):
    yollar = istemci.get("/openapi.json").json()["paths"]
    assert {"/api/health", "/api/kavsaklar", "/api/kavsaklar/{kavsak_id}/ozet", "/api/simulasyonlar", "/api/simulasyonlar/{run_id}"} <= set(yollar)


def test_simulasyon_baslatma_anahtarsiz_401(istemci):
    # Router'i baglarken korumanin da birlikte geldigini dogrular.
    assert istemci.post("/api/simulasyonlar", json={}).status_code == 401
