"""Insan onayi ucu (K6). Bekci gercek ai/src/bekci.py'dir, SUMO yerine sahte kaynak kullanilir."""

import importlib.util
import json
import time

import pytest
from fastapi.testclient import TestClient

import calistirici
import canli_yayin
from canli_yayin import CanliYayin
from main import app
from routers import bekci, canli, simulasyonlar

ANAHTAR = {"X-API-Key": "test-anahtari"}
DURUM, ONAY = "/api/kavsaklar/1/bekci", "/api/kavsaklar/1/bekci/onay"


# Kaynaklar modul duzeyinde: spawn ile acilan alt surec onlari adiyla bulur.
def _akis(kilitli, oneri):
    tanim = importlib.util.spec_from_file_location("ai_bekci", calistirici.AI_SRC / "bekci.py")
    modul = importlib.util.module_from_spec(tanim)
    tanim.loader.exec_module(modul)
    b = canli_yayin._bekci = modul.Bekci()
    b.kilitli = b.yedekte = kilitli
    zaman, faz = 0, modul.FAZLAR[0]
    while True:
        zaman += 10
        faz, kaynak = b.denetle(oneri(zaman), faz, 20, 1, zaman)
        yield {"zaman_sn": zaman, "aktif_faz": faz, "kaynak": kaynak, "seritler": []}


def basta_bozuk(kilitli):
    """Ilk 3 karar bozuk (kilitler), sonrasi saglam."""
    return _akis(kilitli, lambda zaman: None if zaman <= 30 else "dogu_bati_yesil")


def saglam(kilitli):
    return _akis(kilitli, lambda zaman: "dogu_bati_yesil")


def bir_kez_bozuk(kilitli):
    """Yedege gecer ama kilitlenmez (K7: 5 dakika sonra kendisi doner)."""
    return _akis(kilitli, lambda zaman: None if zaman == 10 else "dogu_bati_yesil")


@pytest.fixture
def kur(monkeypatch):
    monkeypatch.setenv("CANLI_ARALIK_SN", "0.05")
    monkeypatch.setenv("API_KEYS", ANAHTAR["X-API-Key"])
    for sinir in (canli.ip_siniri, simulasyonlar.ip_siniri, bekci.anahtar_siniri):
        sinir.sifirla()

    def _kur(kaynak):
        yayin = CanliYayin(kaynak)
        monkeypatch.setattr(canli, "yayin", yayin)
        return yayin

    return _kur


def _bekle(ws, kosul):
    son = time.monotonic() + 15
    while time.monotonic() < son:
        mesaj = ws.receive_json()
        if kosul(mesaj):
            return mesaj
    pytest.fail("beklenen mesaj gelmedi")


def _olaylar(yol):
    return [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines()]


def test_onay_kilidi_acar_ve_loglanir(kur, gecici_denetim_logu):
    kur(basta_bozuk)
    with TestClient(app) as istemci, istemci.websocket_connect("/api/ws/kavsaklar/1") as ws:
        _bekle(ws, lambda m: m["zaman_sn"] >= 100)
        assert istemci.get(DURUM).json() == {"kilitli": True}
        assert ws.receive_json()["kaynak"] == "sabit_yedek"  # saglam oneriye ragmen kendisi donmez

        assert istemci.post(ONAY, headers=ANAHTAR).status_code == 202
        _bekle(ws, lambda m: m["kaynak"] == "ai")
        assert istemci.get(DURUM).json() == {"kilitli": False}

    olaylar = _olaylar(gecici_denetim_logu)
    assert [o["olay"] for o in olaylar] == ["bekci_kilitlendi", "bekci_insan_onayi", "bekci_kilidi_acildi"]
    assert olaylar[1]["anahtar_id"] and ANAHTAR["X-API-Key"] not in json.dumps(olaylar)


@pytest.mark.parametrize("basliklar", [{}, {"X-API-Key": "yanlis"}])
def test_anahtarsiz_onay_verilemez(kur, basliklar):
    yayin = kur(saglam)
    yayin.kilitli = True
    with TestClient(app) as istemci:
        assert istemci.post(ONAY, headers=basliklar).status_code == 401
    assert yayin.kilitli


def test_kilitli_degilse_409(kur):
    """Onay, K7'deki 5 dakikalik beklemeyi atlatmak icin kullanilamaz."""
    kur(bir_kez_bozuk)
    with TestClient(app) as istemci, istemci.websocket_connect("/api/ws/kavsaklar/1") as ws:
        _bekle(ws, lambda m: m["kaynak"] == "sabit_yedek")
        assert istemci.post(ONAY, headers=ANAHTAR).status_code == 409
        assert all(ws.receive_json()["kaynak"] == "sabit_yedek" for _ in range(3))


def test_simulasyon_yeniden_baslayinca_kilit_acilmaz(kur, monkeypatch):
    monkeypatch.setattr(canli_yayin, "BEKLEME_SN", 0.05)
    yayin = kur(basta_bozuk)
    with TestClient(app) as istemci:
        with istemci.websocket_connect("/api/ws/kavsaklar/1") as ws:
            _bekle(ws, lambda m: m["zaman_sn"] >= 60)
        son = time.monotonic() + 15
        while yayin._surec is not None and time.monotonic() < son:
            time.sleep(0.05)
        assert yayin._surec is None and istemci.get(DURUM).json() == {"kilitli": True}

        yayin.kaynak = saglam
        with istemci.websocket_connect("/api/ws/kavsaklar/1") as ws:
            assert all(ws.receive_json()["kaynak"] == "sabit_yedek" for _ in range(5))


def test_simulasyon_calismiyorken_de_onaylanabilir(kur):
    yayin = kur(saglam)
    yayin.kilitli = True
    with TestClient(app) as istemci:
        assert istemci.post(ONAY, headers=ANAHTAR).status_code == 202
        assert istemci.get(DURUM).json() == {"kilitli": False}


def test_olmayan_kavsak_404(kur):
    kur(saglam)
    with TestClient(app) as istemci:
        assert istemci.get("/api/kavsaklar/2/bekci").status_code == 404
        assert istemci.post("/api/kavsaklar/2/bekci/onay", headers=ANAHTAR).status_code == 404
