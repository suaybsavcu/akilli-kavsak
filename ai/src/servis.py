"""Backend'in (Yakup + Rumet) cagirdigi arayuz. Sozlesme: docs/ekip/mimari.md

Iki fonksiyon:
    ozet_hesapla(senaryo)      -> /api/kavsaklar/{id}/ozet JSON'u (sabit isik vs Max Pressure)
    simulasyon_akisi(senaryo)  -> her 10 sn'de bir WebSocket mesaji (generator)

Dene:  cd ai && python src/servis.py
"""
import json
import logging
import os
import sys
import threading
import time

# Bu dosya hangi klasorden cagrilirsa cagrilsin calissin diye yollar:
SRC_DIR = os.path.dirname(os.path.abspath(__file__))      # ai/src
AI_DIR = os.path.dirname(SRC_DIR)                         # ai
sys.path.insert(0, SRC_DIR)  # backend bizi disaridan import ederse compare/ayarlar bulunsun

from all_red import GECIS_SN, AllRedKavsak   # noqa: E402
from ayarlar import ORTAM                    # noqa: E402
from bekci import AI_CEVAP_SINIRI_SN, FAZLAR, Bekci   # noqa: E402
from compare import calistir                 # noqa: E402
from max_pressure import MaxPressure         # noqa: E402

log = logging.getLogger("bekci")

KAVSAK_ID = 1
KAVSAK_AD = "Diyarbakır - prototip kavşak"
MESAJ_ARALIGI_SN = 10   # mimari.md: panele 10 sn'de bir mesaj
ISIK_ID = "merkez"

# mimari.md'deki senaryo adlari -> trafik dosyasi (uretmek icin: python src/sade_kavsak.py)
SENARYOLAR = {
    "varsayilan": "data/kavsak.rou.xml",
    "sabah_pik": "data/sabah_pik.rou.xml",
    "aksam_pik": "data/aksam_pik.rou.xml",
    "gece": "data/gece.rou.xml",
}


def _senaryo_kontrol(senaryo):
    if senaryo not in SENARYOLAR:
        raise ValueError(f"Bilinmeyen senaryo: {senaryo}. Gecerli olanlar: {list(SENARYOLAR)}")


def _yuzde_fark(sabit, ai):
    return round((ai - sabit) / sabit * 100, 1)


def ozet_hesapla(senaryo="varsayilan", yeniden_hesapla=False):
    """Sabit isik ile Max Pressure'i ayni trafikte calistirir, mimari.md'deki /ozet JSON'unu dondurur.

    Max Pressure canli akistaki kurallarla calisir: bekci acik, 5 sn'de bir karar, 3 sn sari + 1 sn all-red.
    Sonuc JSON'da "ai" adiyla durur; alan adi API sozlesmesinin parcasi oldugu icin degismedi.

    Simulasyon yavas oldugu icin sonuc results/ozet_<senaryo>.json dosyasina kaydedilir;
    sonraki cagrilar oradan okur. Yeniden calistirmak icin: yeniden_hesapla=True
    """
    _senaryo_kontrol(senaryo)
    dosya = os.path.join(AI_DIR, "results", f"ozet_{senaryo}.json")
    if os.path.exists(dosya) and not yeniden_hesapla:
        with open(dosya, encoding="utf-8") as f:
            return json.load(f)

    from bekcili_kiyas import Denetimli   # yalnizca burada gerekli, canli akis kullanmiyor

    # Ayni trafigi once sabit isikla, sonra canli akistaki yontemle calistir
    trafik = SENARYOLAR[senaryo]
    model = Denetimli(MaxPressure(sadece_duranlar=True), bekci_acik=True)
    _, sabit_ort, sabit_sure, sabit_n = calistir(f"sabit_{senaryo}", route_file=trafik)
    _, ajan_ort, ajan_sure, ajan_n = calistir(f"ajan_{senaryo}", model, route_file=trafik, ortam=AllRedKavsak)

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


def _ai_sor(model, obs):
    """AI'a sorar, en fazla 15 sn bekler. (faz, cevap_suresi) doner; cevap yoksa (None, None)."""
    cevap = []
    is_parcasi = threading.Thread(
        target=lambda: cevap.append(int(model.predict(obs, deterministic=True)[0])), daemon=True)
    basla = time.monotonic()
    is_parcasi.start()
    is_parcasi.join(AI_CEVAP_SINIRI_SN)
    if not cevap:
        return None, None
    faz = FAZLAR[cevap[0]] if 0 <= cevap[0] < len(FAZLAR) else None
    return faz, time.monotonic() - basla


def simulasyon_akisi(senaryo="varsayilan", model=None, bekci=None):
    """Max Pressure'in yonettigi simulasyonu adim adim calistirir (neden o: results/bekcili_kiyas.md).
    5 sn'de bir karar verir; mimari.md'deki WebSocket mesaji 10 sn'de bir yield edilir.

    Her karar once bekciden gecer (bekci.py). model: testte bozuk bir AI vermek icin.
    bekci: backend insan onayini iletebilsin diye kendi bekcisini verir.

    Kullanim:
        for mesaj in simulasyon_akisi("varsayilan"):
            websocket.send_json(mesaj)
    """
    _senaryo_kontrol(senaryo)
    # Tum yollar tam yol: hangi klasorden cagrilirsa cagrilsin calisir, klasor degistirmez
    ayarlar = {**ORTAM, "route_file": os.path.join(AI_DIR, SENARYOLAR[senaryo])}
    model = model or MaxPressure(sadece_duranlar=True)
    bekci = bekci or Bekci()
    onceki_kaynak = "ai"
    env = AllRedKavsak(**ayarlar, sumo_seed=42)
    try:
        obs, _ = env.reset()
        if hasattr(model, "baglan"):   # Max Pressure seritleri kendisi sayar
            model.baglan(env)
        bitti = False
        mesaj_kaynagi = "ai"
        while not bitti:
            isik = env.traffic_signals[ISIK_ID]
            # AI kilitliyse bosuna sorma
            onerilen, sure = (None, None) if bekci.kilitli else _ai_sor(model, obs)
            faz, kaynak = bekci.denetle(
                onerilen, FAZLAR[isik.green_phase],
                isik.time_since_last_phase_change - GECIS_SN, sure, env.sim_step)
            if kaynak != onceki_kaynak:   # K8: her gecisi kaydet
                log.warning("%d. sn: kontrol %s -> %s (%s)", env.sim_step, onceki_kaynak, kaynak,
                            bekci.neden if kaynak == "sabit_yedek" else "AI sorunsuz")
                onceki_kaynak = kaynak
            obs, _, term, trunc, _ = env.step(FAZLAR.index(faz))
            bitti = term or trunc
            if kaynak != "ai":   # iki mesaj arasindaki tek bir yedek karar bile panelde gorunsun
                mesaj_kaynagi = kaynak
            if env.sim_step % MESAJ_ARALIGI_SN and not bitti:
                continue
            yield {
                "zaman_sn": int(env.sim_step),
                "aktif_faz": _aktif_faz(env.sumo),
                "kaynak": mesaj_kaynagi,
                "seritler": _seritler(env),
            }
            mesaj_kaynagi = "ai"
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