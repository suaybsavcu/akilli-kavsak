"""Bekcinin simulasyona baglantisi (issue #13, K8 ve T-K8).

ai/src/servis.py'nin simulasyon_akisi() fonksiyonu gercek; yalnizca SUMO ve egitilmis model
sahte. Boylece CI'da SUMO kurmadan, her AI kararinin bekciden gectigi denetlenir.
"""

import importlib
import logging
import sys
import threading
import types
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "ai" / "src"
DB, KG = "dogu_bati_yesil", "kuzey_guney_yesil"


class SahteKavsak:
    """sumo-rl ortaminin simulasyon_akisi'nin kullandigi kadari."""

    son = None
    ADIM_SN = 10

    def __init__(self, **ayarlar):
        SahteKavsak.son = self
        self.sim_step, self.aksiyonlar, self.kapandi = 0, [], False
        self.isik = types.SimpleNamespace(green_phase=0, time_since_last_phase_change=13, lanes=["dogu_giris_0"])
        self.traffic_signals = {"merkez": self.isik}
        self.sumo = types.SimpleNamespace(
            trafficlight=types.SimpleNamespace(
                getRedYellowGreenState=lambda _: "GGgrrrr" if self.isik.green_phase else "rrrGGGg"),
            lane=types.SimpleNamespace(getLastStepHaltingNumber=lambda _: 0, getWaitingTime=lambda _: 0.0))

    def reset(self):
        return "gozlem", {}

    def step(self, aksiyon):
        self.aksiyonlar.append(aksiyon)
        self.isik.time_since_last_phase_change += self.ADIM_SN
        if aksiyon != self.isik.green_phase:
            self.isik.green_phase, self.isik.time_since_last_phase_change = aksiyon, 10
        self.sim_step += self.ADIM_SN
        return "gozlem", 0, False, self.sim_step >= 1200, {}

    def close(self):
        self.kapandi = True


class SahteAI:
    def __init__(self, karar):
        self.karar, self.soruldu = karar, 0

    def predict(self, obs, deterministic):
        self.soruldu += 1
        return self.karar(self.soruldu), None


@pytest.fixture
def servis(monkeypatch):
    for ad in ("servis", "bekci", "ayarlar", "all_red"):
        monkeypatch.delitem(sys.modules, ad, raising=False)
    monkeypatch.setitem(sys.modules, "sumo_rl", types.SimpleNamespace(SumoEnvironment=SahteKavsak))
    monkeypatch.setitem(sys.modules, "stable_baselines3", types.SimpleNamespace(DQN=None))
    monkeypatch.setitem(sys.modules, "compare", types.SimpleNamespace(calistir=None))
    monkeypatch.setattr(sys, "path", [str(SRC), *sys.path])
    modul = importlib.import_module("servis")
    yield modul
    for ad in ("servis", "bekci", "ayarlar", "all_red"):
        sys.modules.pop(ad, None)


def _kaynaklar(servis, ai):
    return [m["kaynak"] for m in servis.simulasyon_akisi(model=ai)]


def _patla(_):
    raise RuntimeError("model bozuk")


def test_saglikli_ai_hep_ai(servis):
    assert set(_kaynaklar(servis, SahteAI(lambda n: n // 3 % 2))) == {"ai"}


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
@pytest.mark.parametrize("karar", [lambda n: 2, lambda n: -1, lambda n: "sacma", _patla],
                         ids=["olmayan faz", "eksi faz", "metin", "hata firlatiyor"])
def test_bozuk_ai_akisi_durdurmaz_sabit_programa_doner(servis, karar):
    ai = SahteAI(karar)
    kaynaklar = _kaynaklar(servis, ai)
    assert kaynaklar == ["sabit_yedek"] * 120
    assert set(SahteKavsak.son.aksiyonlar) == {0, 1}, "sabit program iki yone de yesil vermeli"
    assert ai.soruldu == 3, "kilitlenen AI'a tekrar sorulmamali (K6)"
    assert SahteKavsak.son.kapandi


def test_takilan_ai_beklenmez(servis, monkeypatch):
    monkeypatch.setattr(servis, "AI_CEVAP_SINIRI_SN", 0.05)
    birak = threading.Event()
    try:
        assert set(_kaynaklar(servis, SahteAI(lambda n: birak.wait(30)))) == {"sabit_yedek"}
    finally:
        birak.set()


def test_gecici_hatadan_sonra_ai_geri_doner_ve_loglanir(servis, caplog):
    """K7 ve K8: giris de cikis da nedeniyle birlikte kayda gecmeli."""
    with caplog.at_level(logging.WARNING, logger="bekci"):
        kaynaklar = _kaynaklar(servis, SahteAI(lambda n: 9 if n == 5 else 0))
    ilk = kaynaklar.index("sabit_yedek")
    son = len(kaynaklar) - 1 - kaynaklar[::-1].index("sabit_yedek")
    assert ilk == 4
    assert kaynaklar[son + 1:] and set(kaynaklar[son + 1:]) == {"ai"}
    assert (son - ilk + 1) * 10 >= 300
    kayitlar = [k.getMessage() for k in caplog.records if k.name == "bekci"]
    assert len(kayitlar) == 2
    assert "ai -> sabit_yedek" in kayitlar[0] and "gecersiz faz" in kayitlar[0]
    assert "sabit_yedek -> ai" in kayitlar[1]


def test_iki_mesaj_arasindaki_yedek_karar_gizlenmez(servis, monkeypatch):
    """AI 5 sn'de bir karar verir, mesaj 10 sn'de bir gider: aradaki karar da mesajda gorunmeli."""
    monkeypatch.setattr(SahteKavsak, "ADIM_SN", 5)
    ai = SahteAI(lambda n: 9 if n == 1 else 0)   # yalnizca ilk karar (5. sn) bozuk
    monkeypatch.setattr(servis.Bekci, "_ai_donebilir_mi", lambda self, zaman_sn: setattr(self, "yedekte", False))
    mesajlar = list(servis.simulasyon_akisi(model=ai))
    assert [m["zaman_sn"] for m in mesajlar] == list(range(10, 1201, 10))
    assert [m["kaynak"] for m in mesajlar] == ["sabit_yedek"] + ["ai"] * 119


def test_inat_eden_ai_diger_yonu_120_sn_bekletemez(servis):
    list(servis.simulasyon_akisi(model=SahteAI(lambda n: 0)))
    aksiyonlar = SahteKavsak.son.aksiyonlar
    en_uzun = kirmizi = 0
    for aksiyon in aksiyonlar:   # her karar 10 sn gecerli; donuste 3 sn de sari var
        kirmizi = 0 if aksiyon == 1 else kirmizi + 10
        en_uzun = max(en_uzun, kirmizi)
    assert 1 in aksiyonlar
    assert en_uzun + 3 <= 120


def test_simulasyon_basa_donunce_kilit_kendiliginden_acilmaz(servis, monkeypatch):
    """Canli yayin saat basi yeniden baslar; K6 kilidini yalnizca insan acabilmeli."""
    import canli_yayin

    monkeypatch.setattr(canli_yayin, "_bekci", None)
    monkeypatch.setattr(servis, "MaxPressure", lambda **_: SahteAI(lambda n: 9))  # hep gecersiz faz
    akis = canli_yayin._ai_akisi()
    ilk_tur = [next(akis) for _ in range(120)]
    assert canli_yayin._kilitli_mi()

    monkeypatch.setattr(servis, "MaxPressure", lambda **_: SahteAI(lambda n: 0))  # artik saglam
    ikinci_tur = [next(akis) for _ in range(100)]
    assert ilk_tur[-1]["zaman_sn"] == 1200 and ikinci_tur[0]["zaman_sn"] == 10
    assert {m["kaynak"] for m in ikinci_tur} == {"sabit_yedek"}

    canli_yayin._bekci.insan_onayi()
    assert next(akis)["kaynak"] == "ai"
