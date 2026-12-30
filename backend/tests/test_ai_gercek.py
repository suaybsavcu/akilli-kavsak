"""Gercek SUMO ve egitilmis modelle, backend'in kullandigi yoldan calisan testler.

Diger testler AI yerine sahte fonksiyon kullanir; ai/ icindeki bir hatayi (ornegin silinen
bir satir) goremezler. SUMO kurulu degilse bu dosya atlanir, CI'da ai-testi.yml calistirir.

ai/ gecici bir klasore kopyalanir: kayitli ozet_*.json'lar kopyalanmaz ki simulasyon gercekten
calissin, repodaki dosyalar da degismesin.
"""

import importlib.util
import itertools
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

import calistirici

pytestmark = pytest.mark.skipif(
    importlib.util.find_spec("sumo_rl") is None, reason="SUMO ve AI paketleri kurulu degil"
)

ZAMAN_ASIMI_SN = 300


@pytest.fixture
def ai_kopyasi(tmp_path, monkeypatch):
    asil = calistirici.AI_SRC.parent
    for klasor in ("src", "data", "models"):
        shutil.copytree(asil / klasor, tmp_path / "ai" / klasor)
    (tmp_path / "ai" / "results").mkdir()
    monkeypatch.setenv("TEST_AI_SRC", str(tmp_path / "ai" / "src"))
    return tmp_path / "ai"


# Hedefler modul duzeyinde: spawn ile acilan alt surec onlari adiyla bulur.
def _ozet(senaryo):
    calistirici.AI_SRC = Path(os.environ["TEST_AI_SRC"])
    return calistirici.calistir(senaryo)


def _ilk_mesajlar(senaryo):
    sys.path.insert(0, os.environ["TEST_AI_SRC"])
    import servis

    return list(itertools.islice(servis.simulasyon_akisi(senaryo), 60)), "ai"


def _isik_durumlari(senaryo):
    """Canli akisin ilk 10 dakikasinda her saniyenin isik durumu."""
    sys.path.insert(0, os.environ["TEST_AI_SRC"])
    import servis

    durumlar = []

    class Izlenen(servis.AllRedKavsak):
        def _sumo_step(self):
            super()._sumo_step()
            durumlar.append(self.sumo.trafficlight.getRedYellowGreenState(servis.ISIK_ID))

    servis.AllRedKavsak = Izlenen
    list(itertools.islice(servis.simulasyon_akisi(senaryo), 60))
    return durumlar, "ai"


def test_simulasyon_kayitli_sonucla_ayni(ai_kopyasi):
    """Model ya da simulasyon degisip results/ guncellenmezse panel eski sayilari gosterir."""
    sonuc, kaynak = calistirici.ayri_surecte_calistir("gece", ZAMAN_ASIMI_SN, _ozet)
    assert kaynak == "ai"  # yuklenemeseydi sessizce "sahte" olurdu

    kayitli = json.loads((calistirici.AI_SRC.parent / "results" / "ozet_gece.json").read_text(encoding="utf-8"))
    for taraf in ("sabit", "ai"):
        assert sonuc[taraf] == pytest.approx(kayitli[taraf], rel=0.05)
    assert not list((ai_kopyasi / "results").glob("*_trip.xml"))  # ara dosya birikmesin


def test_canli_akis_sozlesmeye_uyuyor(ai_kopyasi):
    """docs/ekip/mimari.md'deki WebSocket mesaji. 60 adim = simulasyonda 10 dakika."""
    mesajlar, _ = calistirici.ayri_surecte_calistir("varsayilan", ZAMAN_ASIMI_SN, _ilk_mesajlar)
    assert [m["zaman_sn"] for m in mesajlar] == list(range(10, 610, 10))
    assert {m["aktif_faz"] for m in mesajlar} >= {"dogu_bati_yesil", "kuzey_guney_yesil"}
    assert {m["kaynak"] for m in mesajlar} == {"ai"}  # bekci saglam modeli devreden cikarmamali
    for serit in mesajlar[-1]["seritler"]:
        assert set(serit) == {"id", "kuyruk_arac", "bekleme_sn"}


def test_yon_degisiminde_3_sn_sari_1_sn_all_red(ai_kopyasi):
    """All-red'i biz ekliyoruz (all_red.py); sumo-rl guncellenince sessizce kaybolmamali."""
    durumlar, _ = calistirici.ayri_surecte_calistir("varsayilan", ZAMAN_ASIMI_SN, _isik_durumlari)
    turler = ["sari" if "y" in d else "yesil" if set(d) & set("Gg") else "kirmizi" for d in durumlar]
    parcalar = [(tur, len(list(grup))) for tur, grup in itertools.groupby(turler)]
    gecisler = [p for p in parcalar[:-1] if p[0] != "yesil"]   # son parca yarim kalmis olabilir
    assert len(gecisler) >= 10
    assert gecisler[::2] == [("sari", 3)] * len(gecisler[::2])
    assert gecisler[1::2] == [("kirmizi", 1)] * len(gecisler[1::2])
