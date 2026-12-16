"""calistirici.py testleri.

Gercek ai/src/servis.py SUMO ve egitilmis model ister, dakikalar surer. Bu yuzden
testler calistiricinin baktigi klasoru gecici bir klasorle degistirir; gercek
simulasyon hic calismaz ve testler her bilgisayarda ayni sonucu verir.
"""

import sys

import pytest

import calistirici


@pytest.fixture
def temiz_calistirici(tmp_path, monkeypatch):
    monkeypatch.setattr(calistirici, "AI_SRC", tmp_path)
    monkeypatch.setattr(calistirici, "_yuklendi", False)
    monkeypatch.setattr(calistirici, "_ai_fonksiyonu", None)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.delitem(sys.modules, "servis", raising=False)
    monkeypatch.setenv("SAHTE_SIMULASYON_SN", "0")
    return tmp_path


def test_servis_yoksa_sahte_veri(temiz_calistirici):
    sonuc, kaynak = calistirici.calistir("gece")
    assert kaynak == "sahte"
    assert sonuc["senaryo"] == "gece"
    assert set(sonuc) >= {"sabit", "ai", "fark_yuzde"}


def test_servis_varsa_ai_kullanilir(temiz_calistirici):
    (temiz_calistirici / "servis.py").write_text(
        "def ozet_hesapla(senaryo):\n    return {'senaryo': senaryo, 'kimden': 'ai'}\n",
        encoding="utf-8",
    )
    sonuc, kaynak = calistirici.calistir("sabah_pik")
    assert kaynak == "ai"
    assert sonuc == {"senaryo": "sabah_pik", "kimden": "ai"}


def test_servis_yuklenemezse_sahteye_doner(temiz_calistirici):
    """servis.py var ama icindeki import patliyor (orn. SUMO kurulu degil): sistem cokmemeli."""
    (temiz_calistirici / "servis.py").write_text("import olmayan_paket_xyz\n", encoding="utf-8")
    sonuc, kaynak = calistirici.calistir("gece")
    assert kaynak == "sahte"
