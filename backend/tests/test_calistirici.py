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


# ---------------------------------------------------------------- ayri surec (gercek alt surec acar)


@pytest.fixture
def sahte_kaynak(monkeypatch):
    # Alt surec bu ortam degiskenlerini miras alir; gercek SUMO hic calismaz.
    monkeypatch.setenv("SIMULASYON_KAYNAGI", "sahte")
    monkeypatch.setenv("SAHTE_SIMULASYON_SN", "0")


def test_ayri_surecte_sonuc_doner(sahte_kaynak):
    sonuc, kaynak = calistirici.ayri_surecte_calistir("aksam_pik", zaman_asimi_sn=60)
    assert kaynak == "sahte"
    assert sonuc["senaryo"] == "aksam_pik"


def test_ayri_surec_zaman_asiminda_oldurulur(sahte_kaynak, monkeypatch):
    monkeypatch.setenv("SAHTE_SIMULASYON_SN", "30")
    import time

    basla = time.monotonic()
    with pytest.raises(calistirici.ZamanAsimi):
        calistirici.ayri_surecte_calistir("gece", zaman_asimi_sn=2)
    # 30 sn beklemeden, zaman asimindan hemen sonra donmeli
    assert time.monotonic() - basla < 20


def test_sahte_kaynak_zorlanabilir(temiz_calistirici, monkeypatch):
    (temiz_calistirici / "servis.py").write_text(
        "def ozet_hesapla(senaryo):\n    return {'kimden': 'ai'}\n", encoding="utf-8"
    )
    monkeypatch.setenv("SIMULASYON_KAYNAGI", "sahte")
    _, kaynak = calistirici.calistir("gece")
    assert kaynak == "sahte"


# ---------------------------------------------------------------- surec agaci (SUMO oksuz kalmasin)

TORUN_PID_DOSYASI = "TORUN_PID_DOSYASI"


def _torun_baslatan_hedef(senaryo):
    """SUMO'yu taklit eder: alt surec ayri bir program baslatir ve takilir."""
    import os
    import subprocess
    import time

    torun = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    with open(os.environ[TORUN_PID_DOSYASI], "w") as f:
        f.write(str(torun.pid))
    time.sleep(120)
    return {}, "sahte"


def _yasiyor_mu(pid):
    import os
    import subprocess

    if os.name == "posix":
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        # zombi (olmus ama toplanmamis) da olmus sayilir
        try:
            with open(f"/proc/{pid}/stat") as f:
                return f.read().split()[2] != "Z"
        except FileNotFoundError:
            return False
    cikti = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    return str(pid) in cikti


def test_zaman_asiminda_torun_surec_de_oldurulur(tmp_path, monkeypatch):
    import time

    pid_dosyasi = tmp_path / "torun.pid"
    monkeypatch.setenv(TORUN_PID_DOSYASI, str(pid_dosyasi))

    with pytest.raises(calistirici.ZamanAsimi):
        calistirici.ayri_surecte_calistir("gece", zaman_asimi_sn=5, hedef=_torun_baslatan_hedef)

    torun_pid = int(pid_dosyasi.read_text())
    son = time.monotonic() + 10
    while _yasiyor_mu(torun_pid) and time.monotonic() < son:
        time.sleep(0.2)
    assert not _yasiyor_mu(torun_pid), "Alt surecin baslattigi program oksuz kaldi"
