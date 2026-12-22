"""Denetim logunun gunluk ayrilmasi ve suresi dolan arsivlerin silinmesi."""

import json
import os
from datetime import date, datetime, timedelta, timezone

import pytest

import denetim

BUGUN = date(2026, 12, 22)


@pytest.fixture
def yol(gecici_denetim_logu, monkeypatch):
    monkeypatch.setattr(denetim, "_bugun", lambda: BUGUN)
    monkeypatch.setattr(denetim, "_son_bakim", None)
    monkeypatch.delenv(denetim.SAKLAMA_DEGISKENI, raising=False)
    return gecici_denetim_logu


def _arsiv(yol, gun_once):
    arsiv = yol.with_name(f"{yol.name}.{(BUGUN - timedelta(days=gun_once)).isoformat()}")
    arsiv.write_text("eski", encoding="utf-8")
    return arsiv


def _tarihle(yol, gun):
    an = datetime(gun.year, gun.month, gun.day, 12, tzinfo=timezone.utc).timestamp()
    os.utime(yol, (an, an))


def test_onceki_gunun_logu_ayrilir_ve_kaybolmaz(yol):
    yol.write_text("dunku kayit\n", encoding="utf-8")
    _tarihle(yol, BUGUN - timedelta(days=1))
    denetim.kaydet("bugunku")
    assert yol.with_name("denetim.log.2026-12-21").read_text(encoding="utf-8") == "dunku kayit\n"
    assert [json.loads(s)["olay"] for s in yol.read_text(encoding="utf-8").splitlines()] == ["bugunku"]


def test_ayni_gun_yeniden_baslatma_logu_ayirmaz(yol):
    yol.write_text("sabahki kayit\n", encoding="utf-8")
    _tarihle(yol, BUGUN)
    denetim.kaydet("aksamki")
    assert len(yol.read_text(encoding="utf-8").splitlines()) == 2


def test_yalnizca_suresi_dolan_arsiv_silinir(yol):
    sinirda, dolmus = _arsiv(yol, 90), _arsiv(yol, 91)
    denetim.kaydet("olay")
    assert sinirda.exists()
    assert not dolmus.exists()


def test_saklama_suresi_ayarlanabilir(yol, monkeypatch):
    monkeypatch.setenv(denetim.SAKLAMA_DEGISKENI, "7")
    arsiv = _arsiv(yol, 8)
    denetim.kaydet("olay")
    assert not arsiv.exists()


@pytest.mark.parametrize("deger", ["0", "-5", "abc", "99999999999"])
def test_gecersiz_sure_varsayilana_doner(yol, monkeypatch, deger):
    """Yanlis bir ayar butun loglari sildirmemeli."""
    monkeypatch.setenv(denetim.SAKLAMA_DEGISKENI, deger)
    arsiv = _arsiv(yol, 30)
    denetim.kaydet("olay")
    assert arsiv.exists()


def test_baska_dosyalara_dokunmaz(yol):
    yedek = yol.with_name("denetim.log.yedek")
    yedek.write_text("elle alinmis", encoding="utf-8")
    denetim.kaydet("olay")
    assert yedek.exists()


def test_bakim_basarisiz_olsa_da_olay_yazilir(yol, monkeypatch):
    def patla(_):
        raise PermissionError("dosya kilitli")

    monkeypatch.setattr(denetim, "_gunluk_bakim", patla)
    denetim.kaydet("olay")
    assert json.loads(yol.read_text(encoding="utf-8"))["olay"] == "olay"
