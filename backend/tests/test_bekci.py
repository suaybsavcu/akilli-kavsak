"""Fail-safe bekcisinin disaridan testi (issue #13).

Kurallar ve test plani: security/FAIL_SAFE.md. Bekci ai/src/bekci.py icinde ve Suayb'a ait;
bu testler ona yalnizca disaridan bakar. SUMO gerekmez.
"""

import importlib.util
import random
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

AI = Path(__file__).resolve().parents[2] / "ai"


def _yukle(ad):
    """ai/src'yi sys.path'e eklemeden tek dosyayi yukler."""
    tanim = importlib.util.spec_from_file_location(f"ai_{ad}", AI / "src" / f"{ad}.py")
    modul = importlib.util.module_from_spec(tanim)
    tanim.loader.exec_module(modul)
    return modul


b = _yukle("bekci")
DB, KG = "dogu_bati_yesil", "kuzey_guney_yesil"


def _sor(bekci, onerilen=KG, simdiki=DB, gecen=20, cevap=1, zaman=100):
    return bekci.denetle(onerilen, simdiki, gecen, cevap, zaman)


def _yedege_dusur(bekci, zaman=0):
    assert _sor(bekci, onerilen=None, zaman=zaman)[1] == "sabit_yedek"


# ---------------------------------------------------------------- sayilar belgeyle ayni mi


def test_sinirlar_fail_safe_belgesiyle_ayni():
    """Biri kodda bir siniri gevsetirse burada gorunsun."""
    assert b.EN_AZ_YESIL_SN == 10
    assert b.SARI_SN == 3
    assert b.AI_CEVAP_SINIRI_SN == 15
    assert b.EN_FAZLA_KIRMIZI_SN == 120
    assert (b.IHLAL_SINIRI, b.IHLAL_PENCERESI_SN) == (3, 300)
    assert b.SORUNSUZ_SURE_SN == 300


def test_bekci_ve_simulasyon_ayni_sureleri_kullanir():
    """K2'yi (sari) bekci degil sumo-rl uygular; ona verilen ayar da kurala uymali."""
    ortam = _yukle("ayarlar").ORTAM
    assert ortam["min_green"] == b.EN_AZ_YESIL_SN
    assert ortam["yellow_time"] == b.SARI_SN
    assert ortam["delta_time"] == b.KARAR_ARALIGI_SN


def test_sabit_program_kavsagin_kendi_programi():
    """Bekci yeni bir program icat etmez: yesil suresi SUMO agindakiyle ayni olmali."""
    fazlar = ET.parse(AI / "data" / "kavsak.net.xml").getroot().find("tlLogic").findall("phase")
    yesiller = {float(f.get("duration")) for f in fazlar if "y" not in f.get("state")}
    assert yesiller == {float(b.SABIT_YESIL_SN)}


# ---------------------------------------------------------------- K1, K3, K4


def test_normal_karar_uygulanir():
    assert _sor(b.Bekci()) == (KG, "ai")


@pytest.mark.parametrize("gecen, beklenen", [(0, DB), (6, DB), (9.9, DB), (10, KG)])
def test_k1_en_az_yesil(gecen, beklenen):
    assert _sor(b.Bekci(), gecen=gecen) == (beklenen, "ai")


@pytest.mark.parametrize("cevap, kaynak", [(15, "ai"), (15.1, "sabit_yedek"), (16, "sabit_yedek"),
                                           (None, "sabit_yedek"), (-1, "sabit_yedek"),
                                           (float("nan"), "sabit_yedek")])
def test_k3_ai_cevap_suresi(cevap, kaynak):
    assert _sor(b.Bekci(), cevap=cevap)[1] == kaynak


@pytest.mark.parametrize("faz", ["herkes_yesil", "", None, "sari", "DOGU_BATI_YESIL", 0, True, [KG], {}])
def test_k4_gecersiz_faz_uygulanmaz(faz):
    uygulanan, kaynak = _sor(b.Bekci(), onerilen=faz)
    assert kaynak == "sabit_yedek"
    assert uygulanan in (DB, KG)


# ---------------------------------------------------------------- K6, K7


def _sorunsuz_sure(bekci, basla, bitir):
    """AI duzgun oneri vermeye devam eder; kontrolun AI'a dondugu ani dondurur."""
    for zaman in range(basla, bitir, 10):
        if _sor(bekci, onerilen=DB, zaman=zaman)[1] == "ai":
            return zaman
    return None


def test_k7_tek_ihlalden_sonra_5_dakikada_doner():
    bekci = b.Bekci()
    _yedege_dusur(bekci, zaman=0)
    assert _sorunsuz_sure(bekci, 10, 1000) == 310


def test_k7_araya_ihlal_girerse_sure_bastan_baslar():
    bekci = b.Bekci()
    _yedege_dusur(bekci, zaman=0)
    assert _sorunsuz_sure(bekci, 10, 200) is None
    _yedege_dusur(bekci, zaman=200)
    assert _sorunsuz_sure(bekci, 210, 1000) == 510


def test_k6_5_dakikada_3_ihlal_insan_onayi_ister():
    bekci = b.Bekci()
    for zaman in (0, 150, 300):
        _yedege_dusur(bekci, zaman)
    assert _sorunsuz_sure(bekci, 310, 5000) is None
    bekci.insan_onayi()
    assert _sor(bekci, zaman=5000)[1] == "ai"


def test_k6_seyrek_ihlaller_kilitlemez():
    bekci = b.Bekci()
    for zaman in (0, 200, 400):
        _yedege_dusur(bekci, zaman)
    assert _sorunsuz_sure(bekci, 410, 1000) == 710


# ---------------------------------------------------------------- butun kurallar birlikte


def _kavsak(oneri, adim=720):
    """sumo-rl gibi 10 sn'lik adimlarla ilerleyen kucuk bir kavsak.

    Her adimda (zaman, uygulanan faz degisti mi, onceki fazin yesil suresi, en uzun kirmizi, kaynak) uretir.
    """
    bekci, simdiki, gecen, zaman = b.Bekci(), DB, 0, 0
    yesil_bitti = {DB: 0, KG: 0}
    for _ in range(adim):
        onerilen, cevap = oneri(zaman)
        faz, kaynak = bekci.denetle(onerilen, simdiki, gecen, cevap, zaman)
        degisti, onceki_yesil = faz != simdiki, gecen
        if degisti:
            yesil_bitti[simdiki] = zaman
            kirmizi = zaman + b.SARI_SN - yesil_bitti[faz]
            simdiki, gecen = faz, 10 - b.SARI_SN
        else:
            diger = KG if simdiki == DB else DB
            kirmizi = zaman - yesil_bitti[diger]
            gecen += 10
        yield faz, degisti, onceki_yesil, kirmizi, kaynak
        zaman += 10


def _rastgele(tohum):
    r = random.Random(tohum)
    secenek = [DB, KG] * 10 + [None, "herkes_yesil", 7]
    return lambda zaman: (r.choice(secenek), r.choice([0.1] * 30 + [16, None]))


@pytest.mark.parametrize("ad, oneri", [
    ("hep ayni yon", lambda zaman: (DB, 0.1)),
    ("diger yon", lambda zaman: (KG, 0.1)),
    ("hep cevapsiz", lambda zaman: (None, None)),
    *[(f"rastgele-{t}", _rastgele(t)) for t in range(30)],
])
def test_ai_ne_yaparsa_yapsin_kurallar_bozulmaz(ad, oneri):
    """2 saat boyunca K1, K4 ve K5. AI inat etse, sacmalasa ya da hic cevap vermese de."""
    for faz, degisti, onceki_yesil, kirmizi, _ in _kavsak(oneri):
        assert faz in (DB, KG)
        assert kirmizi <= 120, f"K5: bir yon {kirmizi} sn kirmizida kaldi"
        if degisti:
            assert onceki_yesil >= 10, f"K1: yesil yalnizca {onceki_yesil} sn yandi"


# ---------------------------------------------------------------- bekcinin kendi hatasi


@pytest.mark.parametrize("bozuk", [{"gecen": None}, {"gecen": "20"}, {"zaman": None}, {"cevap": "1"}])
def test_bekci_hata_verirse_cokmez_sabit_yedege_doner(bozuk):
    faz, kaynak = _sor(b.Bekci(), **bozuk)
    assert kaynak == "sabit_yedek"
    assert faz in (DB, KG)


def test_bekci_hatasindan_sonra_ai_hemen_donemez():
    bekci = b.Bekci()
    _sor(bekci, gecen=None, zaman=0)
    assert _sorunsuz_sure(bekci, 10, 1000) == 310


def test_bekci_surekli_hata_verirse_de_iki_yon_yesil_alir():
    """Fail-closed: sonuc sabit program olmali, o anki yesilde donup kalmak degil."""
    bekci, simdiki, gorulen = b.Bekci(), DB, set()
    for zaman in range(0, 600, 10):
        simdiki, _ = bekci.denetle(DB, simdiki, 50, "bozuk", zaman)
        gorulen.add(simdiki)
    assert gorulen == {DB, KG}


@pytest.mark.xfail(strict=True, reason="Bilinen eksik: simdiki faz okunamayinca K5 hep ilk yonu seciyor ve "
                                      "bekci yedege gecmiyor. ai/src/bekci.py duzelince bu isaret kaldirilir.")
def test_simdiki_faz_okunamazsa_da_iki_yon_yesil_alir():
    """Sahada sinyalin durumu okunamayabilir. AI saglam olsa bile hicbir yon surekli kirmizi kalmamali."""
    bekci, faz, gecen, son_yesil = b.Bekci(), DB, 0, {DB: 0, KG: 0}
    for zaman in range(10, 1810, 10):
        gecen += 10
        onerilen = DB if zaman // 30 % 2 else KG
        yeni, _ = bekci.denetle(onerilen, None, gecen, 1, zaman)
        if yeni != faz:
            faz, gecen = yeni, 0
        son_yesil[faz] = zaman
        assert zaman - min(son_yesil.values()) <= b.EN_FAZLA_KIRMIZI_SN
