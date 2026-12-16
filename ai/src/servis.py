"""Backend'in (Yakup + Rumet) cagirdigi arayuz. Sozlesme: docs/ekip/mimari.md

Iki fonksiyon:
    ozet_hesapla(senaryo)      -> /api/kavsaklar/{id}/ozet JSON'u (sabit isik vs AI)
    simulasyon_akisi(senaryo)  -> her 10 sn'de bir WebSocket mesaji (generator)

Dene:  cd ai && python src/servis.py
"""
import json
import os
import sys
from contextlib import contextmanager

# Bu dosya hangi klasorden cagrilirsa cagrilsin calissin diye yollar:
SRC_DIR = os.path.dirname(os.path.abspath(__file__))      # ai/src
AI_DIR = os.path.dirname(SRC_DIR)                         # ai
sys.path.insert(0, SRC_DIR)  # backend bizi disaridan import ederse compare/ayarlar bulunsun

from sumo_rl import SumoEnvironment          # noqa: E402
from stable_baselines3 import DQN            # noqa: E402

from ayarlar import ORTAM                    # noqa: E402
from compare import calistir                 # noqa: E402

KAVSAK_ID = 1
KAVSAK_AD = "Diyarbakır - prototip kavşak"
MODEL_YOLU = "models/dqn_kavsak"
ISIK_ID = "merkez"

# mimari.md'deki senaryo adlari. Ayri trafik dosyalari gelene kadar hepsi varsayilan trafigi kullanir.
SENARYOLAR = {
    "varsayilan": "data/kavsak.rou.xml",
    "sabah_pik": "data/kavsak.rou.xml",   # TODO: data/sabah_pik.rou.xml
    "aksam_pik": "data/kavsak.rou.xml",   # TODO: data/aksam_pik.rou.xml
    "gece": "data/kavsak.rou.xml",        # TODO: data/gece.rou.xml
}


@contextmanager
def _ai_klasorunde():
    """SUMO yollari (data/, models/, results/) ai/ klasorune gore yazili.
    Fonksiyon calisirken gecici olarak oraya gec, bitince geri don."""
    eski = os.getcwd()
    os.chdir(AI_DIR)
    try:
        yield
    finally:
        os.chdir(eski)


def _senaryo_kontrol(senaryo):
    if senaryo not in SENARYOLAR:
        raise ValueError(f"Bilinmeyen senaryo: {senaryo}. Gecerli olanlar: {list(SENARYOLAR)}")


def _yuzde_fark(sabit, ai):
    return round((ai - sabit) / sabit * 100, 1)


def ozet_hesapla(senaryo="varsayilan", yeniden_hesapla=False):
    """Sabit isik ile AI'yi ayni trafikte calistirir, mimari.md'deki /ozet JSON'unu dondurur.

    Simulasyon yavas oldugu icin sonuc results/ozet_<senaryo>.json dosyasina kaydedilir;
    sonraki cagrilar oradan okur. Yeniden calistirmak icin: yeniden_hesapla=True
    """
    _senaryo_kontrol(senaryo)
    with _ai_klasorunde():
        dosya = f"results/ozet_{senaryo}.json"
        if os.path.exists(dosya) and not yeniden_hesapla:
            with open(dosya, encoding="utf-8") as f:
                return json.load(f)

        # Ayni trafigi once sabit isikla, sonra yapay zekayla calistir
        _, sabit_ort, sabit_sure, sabit_n = calistir("sabit")
        _, ajan_ort, ajan_sure, ajan_n = calistir("ajan", DQN.load(MODEL_YOLU))

        ozet = {
            "kavsak_id": KAVSAK_ID,
            "ad": KAVSAK_AD,
            "senaryo": senaryo,
            "sabit": {"ort_bekleme_sn": round(sabit_ort, 1),
                      "ort_yolculuk_sn": round(sabit_sure, 1),
                      "gecen_arac": sabit_n},
            "ai": {"ort_bekleme_sn": round(ajan_ort, 1),
                   "ort_yolculuk_sn": round(ajan_sure, 1),
                   "gecen_arac": ajan_n},
            "fark_yuzde": {"bekleme": _yuzde_fark(sabit_ort, ajan_ort),
                           "yolculuk": _yuzde_fark(sabit_sure, ajan_sure)},
        }
        with open(dosya, "w", encoding="utf-8") as f:
            json.dump(ozet, f, ensure_ascii=False, indent=2)
        return ozet


def _aktif_faz(sumo):
    """Isigin o anki durumundan faz adini cikarir.
    Isik dizisinin 0. harfi kuzey kolu, 3. harfi dogu kolu (bkz. data/kavsak.net.xml)."""
    durum = sumo.trafficlight.getRedYellowGreenState(ISIK_ID)
    if "y" in durum:
        return "sari"
    if durum[3] in "Gg":
        return "dogu_bati_yesil"
    if durum[0] in "Gg":
        return "kuzey_guney_yesil"
    return "kirmizi"


def _seritler(env):
    """Isiga giren her serit icin kuyruk ve bekleme. 'kuzey_giris_0' -> 'kuzey_0'"""
    sumo = env.sumo
    sonuc = []
    for serit in env.traffic_signals[ISIK_ID].lanes:
        sonuc.append({
            "id": serit.replace("_giris", ""),
            "kuyruk_arac": sumo.lane.getLastStepHaltingNumber(serit),
            "bekleme_sn": round(sumo.lane.getWaitingTime(serit), 1),
        })
    return sonuc


def simulasyon_akisi(senaryo="varsayilan"):
    """AI'nin yonettigi simulasyonu adim adim calistirir.
    Her adimda (10 sn) mimari.md'deki WebSocket mesajini yield eder.

    Kullanim:
        for mesaj in simulasyon_akisi("varsayilan"):
            websocket.send_json(mesaj)
    """
    _senaryo_kontrol(senaryo)
    # Generator mesajlar arasinda duraklar; o sirada klasor degistirmemek icin tam yollar kullan
    ayarlar = {**ORTAM,
               "net_file": os.path.join(AI_DIR, ORTAM["net_file"]),
               "route_file": os.path.join(AI_DIR, SENARYOLAR[senaryo])}
    model = DQN.load(os.path.join(AI_DIR, MODEL_YOLU))
    env = SumoEnvironment(**ayarlar, sumo_seed=42)
    try:
        obs, _ = env.reset()
        bitti = False
        while not bitti:
            aksiyon = model.predict(obs, deterministic=True)[0]
            obs, _, term, trunc, _ = env.step(aksiyon)
            bitti = term or trunc
            yield {
                "zaman_sn": int(env.sim_step),
                "aktif_faz": _aktif_faz(env.sumo),
                "kaynak": "ai",   # fail-safe bekcisi gelince "sabit_yedek" de olabilecek
                "seritler": _seritler(env),
            }
    finally:
        env.close()


if __name__ == "__main__":
    print("=== ozet_hesapla('varsayilan') ===")
    print(json.dumps(ozet_hesapla("varsayilan"), ensure_ascii=False, indent=2))

    print("\n=== simulasyon_akisi('varsayilan'): ilk 3 mesaj ===")
    for i, mesaj in enumerate(simulasyon_akisi("varsayilan")):
        print(json.dumps(mesaj, ensure_ascii=False))
        if i == 2:
            break
