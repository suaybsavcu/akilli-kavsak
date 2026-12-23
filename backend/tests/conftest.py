"""Tum testlerde ortak ayarlar."""

import pytest

import denetim
import kavsak_db


@pytest.fixture(autouse=True)
def gecici_denetim_logu(tmp_path, monkeypatch):
    """Testler gercek logs/denetim.log dosyasina yazmasin; her test kendi gecici dosyasini kullanir."""
    yol = tmp_path / "denetim.log"
    monkeypatch.setenv(denetim.ORTAM_DEGISKENI, str(yol))
    return yol


@pytest.fixture(autouse=True)
def gecici_veritabani(tmp_path, monkeypatch):
    """Testler gercek backend/veri/kavsaklar.db dosyasina yazmasin."""
    yol = tmp_path / "test.db"
    monkeypatch.setenv(kavsak_db.ORTAM_DEGISKENI, str(yol))
    return yol
