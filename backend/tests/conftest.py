"""Tum testlerde ortak ayarlar."""

import pytest

import denetim


@pytest.fixture(autouse=True)
def gecici_denetim_logu(tmp_path, monkeypatch):
    """Testler gercek logs/denetim.log dosyasina yazmasin; her test kendi gecici dosyasini kullanir."""
    yol = tmp_path / "denetim.log"
    monkeypatch.setenv(denetim.ORTAM_DEGISKENI, str(yol))
    return yol
