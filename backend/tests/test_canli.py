"""WS /api/ws/kavsaklar/{id} testleri. SUMO yerine sahte kaynaklar kullanilir; alt surec gercektir."""

import asyncio
import time

import anyio
import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import canli_yayin
import guvenlik
from canli_yayin import CanliYayin
from main import app
from routers import canli

ADRES = "/api/ws/kavsaklar/1"
FRONTEND = "http://localhost:3000"


# Kaynaklar modul duzeyinde: spawn ile acilan alt surec onlari adiyla bulur.
def sayan_kaynak(_kilitli):
    n = 0
    while True:
        n += 10
        yield {"zaman_sn": n, "aktif_faz": "sari", "kaynak": "ai", "seritler": []}


def acilamayan_kaynak(_kilitli):
    raise ImportError("SUMO kurulu degil")
    yield


def biten_kaynak(_kilitli):
    yield {"zaman_sn": 10}


@pytest.fixture
def kur(monkeypatch):
    monkeypatch.setenv("CANLI_ARALIK_SN", "0.05")
    monkeypatch.setenv(guvenlik.ORTAM_DEGISKENI, FRONTEND)
    canli.ip_siniri.sifirla()

    def _kur(kaynak=sayan_kaynak):
        yayin = CanliYayin(kaynak)
        monkeypatch.setattr(canli, "yayin", yayin)
        return yayin

    return _kur


def _reddedildi(istemci, adres=ADRES, **kw):
    with pytest.raises(WebSocketDisconnect):
        with istemci.websocket_connect(adres, **kw):
            pass
    return True


def test_mesajlar_sirayla_akiyor(kur):
    kur()
    with TestClient(app) as istemci, istemci.websocket_connect(ADRES) as ws:
        zamanlar = [ws.receive_json()["zaman_sn"] for _ in range(3)]
    assert zamanlar == sorted(set(zamanlar))


def test_izleyiciler_tek_simulasyonu_paylasir(kur, monkeypatch):
    yayin = kur()
    baslatmalar = []
    asil = yayin._baslat
    monkeypatch.setattr(yayin, "_baslat", lambda: (baslatmalar.append(1), asil()))
    with TestClient(app) as istemci:
        with istemci.websocket_connect(ADRES) as a, istemci.websocket_connect(ADRES) as b:
            a.receive_json(), b.receive_json()
            assert yayin.izleyici_sayisi() == 2
    assert len(baslatmalar) == 1


def test_son_izleyici_ayrilinca_simulasyon_durur(kur, monkeypatch):
    monkeypatch.setattr(canli_yayin, "BEKLEME_SN", 0.1)
    yayin = kur()
    with TestClient(app) as istemci:
        with istemci.websocket_connect(ADRES) as ws:
            ws.receive_json()
            surec = yayin._surec
        son = time.monotonic() + 15
        while surec.is_alive() and time.monotonic() < son:
            time.sleep(0.05)
        assert not surec.is_alive()
        assert yayin._surec is None


def test_iptal_edilen_baglanti_izleyici_olarak_kalmaz(monkeypatch):
    """Kalirsa izleyici sayisi hic sifirlanmaz ve simulasyon sonsuza kadar calisir."""
    yayin = CanliYayin()
    monkeypatch.setattr(canli, "yayin", yayin)
    monkeypatch.setattr(canli, "_kabul_edilebilir", lambda *_: True)

    async def katil():
        kuyruk = asyncio.Queue()
        yayin._izleyiciler.add(kuyruk)
        return kuyruk

    monkeypatch.setattr(yayin, "katil", katil)

    class SessizWs:
        client = None

        async def accept(self):
            pass

        async def receive(self):
            await asyncio.Event().wait()

    async def calistir():
        with anyio.move_on_after(0.05):
            await canli.canli_kavsak(SessizWs(), 1)

    asyncio.run(calistir())
    assert yayin.izleyici_sayisi() == 0
    assert not canli.acik_baglantilar


def test_simulasyon_acilamazsa_baglanti_reddedilir(kur, monkeypatch):
    yayin = kur(acilamayan_kaynak)
    with TestClient(app) as istemci:
        assert _reddedildi(istemci)
        # Hemen ardindan gelen baglanti yeni surec acmaz.
        monkeypatch.setattr(yayin, "_baslat", lambda: pytest.fail("yeniden denendi"))
        assert _reddedildi(istemci)


def test_yayin_ortada_kesilirse_baglanti_kapanir(kur):
    kur(biten_kaynak)
    with TestClient(app) as istemci, istemci.websocket_connect(ADRES) as ws:
        ws.receive_json()
        with pytest.raises(WebSocketDisconnect) as hata:
            ws.receive_json()
    assert hata.value.code == 1011


def test_baska_site_baglanamaz(kur):
    kur()
    with TestClient(app) as istemci:
        assert _reddedildi(istemci, headers={"Origin": "https://kotu-site.example"})
        with istemci.websocket_connect(ADRES, headers={"Origin": FRONTEND}) as ws:
            assert ws.receive_json()


def test_olmayan_kavsak_reddedilir(kur):
    kur()
    with TestClient(app) as istemci:
        assert _reddedildi(istemci, "/api/ws/kavsaklar/2")


def test_baglanti_siniri(kur, monkeypatch):
    kur()
    monkeypatch.setattr(canli.ip_siniri, "limit", 1)
    with TestClient(app) as istemci:
        with istemci.websocket_connect(ADRES) as ws:
            ws.receive_json()
        assert _reddedildi(istemci)


def test_ip_basina_acik_baglanti_siniri(kur, monkeypatch):
    """Tek kisi butun izleyici yerlerini dolduramaz; ayrilinca yeri geri acilir."""
    kur()
    monkeypatch.setattr(canli, "MAX_IP_BAGLANTI", 2)
    with TestClient(app, client=("1.1.1.1", 1)) as istemci:
        baskasi = TestClient(app, client=("2.2.2.2", 1))
        baskasi.portal = istemci.portal  # ayni olay dongusu, farkli IP
        with istemci.websocket_connect(ADRES) as a:
            with istemci.websocket_connect(ADRES) as b:
                a.receive_json(), b.receive_json()
                assert _reddedildi(istemci)
                with baskasi.websocket_connect(ADRES) as c:
                    assert c.receive_json()
            with istemci.websocket_connect(ADRES) as d:
                assert d.receive_json()
    assert not canli.acik_baglantilar


def test_reddedilen_baglanti_yer_tutmaz(kur):
    kur(acilamayan_kaynak)
    with TestClient(app) as istemci:
        assert _reddedildi(istemci)
    assert not canli.acik_baglantilar
