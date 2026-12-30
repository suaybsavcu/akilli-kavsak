"""Bekci acikken kiyas: kor 15 sn, Max Pressure, DQN ve PPO. Uretilmis trafik + dort hazir senaryo.

Calistir:  python ai/src/bekcili_kiyas.py     (tabloyu results/bekcili_kiyas.md'ye yazar, birkac dakika surer)
"""
import os
import tempfile
from concurrent.futures import ProcessPoolExecutor

from all_red import GECIS_SN, KARAR_SN, AllRedKavsak
from ayarlar import yol
from bekci import FAZLAR, Bekci
from compare import calistir
from dalgali_trafik import uret, uret_surekli
from max_pressure import MaxPressure

SENARYOLAR = {"varsayilan": "data/kavsak.rou.xml", "sabah_pik": "data/sabah_pik.rou.xml",
              "aksam_pik": "data/aksam_pik.rou.xml", "gece": "data/gece.rou.xml"}
GRUPLAR = {"dalgali": [("dalgali", t) for t in range(7101, 7111)],
           "surekli": [("surekli", t) for t in range(7501, 7511)],
           **{ad: [(ad, t) for t in range(42, 52)] for ad in SENARYOLAR}}
PPO_MODELI = yol("models", "ppo_kavsak.zip")
YONTEMLER = {"Kor 15 sn": (15, 15), "Max Pressure (duranlar)": "mp_duran", "Yapay zeka (DQN)": "dqn",
             "Yapay zeka (PPO)": PPO_MODELI}


class Sabit:
    """Trafige bakmayan program: dogu-bati ve kuzey-guney icin ayri sure."""

    def __init__(self, dogu_bati_sn, kuzey_guney_sn):
        self.plan = [0] * (dogu_bati_sn // KARAR_SN) + [1] * (kuzey_guney_sn // KARAR_SN)
        self.sira = 0

    def predict(self, obs, deterministic=True):
        faz = self.plan[self.sira % len(self.plan)]
        self.sira += 1
        return faz, None


class IzlenenKavsak(AllRedKavsak):
    """Her saniyenin isik durumunu da tutar."""

    def _sumo_step(self):
        super()._sumo_step()
        self.isiklar.append(self.sumo.trafficlight.getRedYellowGreenState(self.ts_ids[0]))

    def reset(self, *args, **kwargs):
        self.isiklar = []
        return super().reset(*args, **kwargs)


class Izlenen10(IzlenenKavsak):
    """DQN 10 sn'de bir karar verecek sekilde egitildi."""

    def __init__(self, **ayarlar):
        super().__init__(karar_sn=10, **ayarlar)


class Denetimli:
    """Yontemin onerisini (istenirse) servis.py'deki gibi once bekciden gecirir."""

    def __init__(self, model, bekci_acik):
        self.model, self.bekci = model, Bekci() if bekci_acik else None

    def baglan(self, env):
        self.env = env
        if hasattr(self.model, "baglan"):
            self.model.baglan(env)

    def predict(self, obs, deterministic=True):
        oneri = int(self.model.predict(obs, deterministic=True)[0])
        if self.bekci is None:
            return oneri, None
        isik = self.env.traffic_signals[self.env.ts_ids[0]]
        # AI cevap suresi burada olculmez (0 verilir); K3'u backend testleri dener
        faz, _ = self.bekci.denetle(FAZLAR[oneri], FAZLAR[isik.green_phase],
                                    isik.time_since_last_phase_change - GECIS_SN, 0, self.env.sim_step)
        return FAZLAR.index(faz), None


def model_yukle(yontem):
    if yontem == "mp_duran":
        return MaxPressure(True)
    if isinstance(yontem, tuple):
        return Sabit(*yontem)
    if yontem == "dqn":
        from stable_baselines3 import DQN
        return DQN.load(yol("models", "dqn_kavsak"))
    import torch
    from stable_baselines3 import PPO
    torch.set_num_threads(1)
    return PPO.load(yontem, device="cpu")


def en_uzun_kirmizi(isiklar):
    """Bir yonun iki yesili arasindaki en uzun sure (sari dahil). 0. harf kuzey, 3. harf dogu kolu."""
    en_uzun = 0
    for yon in (0, 3):
        sure = 0
        for durum in isiklar:
            sure = 0 if durum[yon] in "Gg" else sure + 1
            en_uzun = max(en_uzun, sure)
    return en_uzun


def olc(is_):
    """trafik: ("dalgali", tohum), ("surekli", tohum) ya da (hazir senaryo adi, SUMO tohumu)"""
    yontem, bekci_acik, (tur, tohum) = is_
    model = Denetimli(model_yukle(yontem), bekci_acik)
    with tempfile.TemporaryDirectory() as klasor:
        if tur in SENARYOLAR:
            rota, sumo_tohumu = SENARYOLAR[tur], tohum
        else:
            rota, sumo_tohumu = os.path.join(klasor, "trafik.rou.xml"), 42
            (uret if tur == "dalgali" else uret_surekli)(rota, tohum)
        bekleme, ort, _, _ = calistir("bekcili", model, rota, tohum=sumo_tohumu,
                                      ortam=Izlenen10 if yontem == "dqn" else IzlenenKavsak)
    return {"ort": ort, "en_uzun_bekleme": max(bekleme), "en_uzun_kirmizi": en_uzun_kirmizi(model.env.isiklar)}


if __name__ == "__main__":
    isler = [(y, True, t) for y in YONTEMLER.values() for trafikler in GRUPLAR.values() for t in trafikler]
    with ProcessPoolExecutor(max_workers=4) as havuz:
        sonuc = dict(zip(isler, havuz.map(olc, isler)))

    satirlar = ["# Bekci acikken kiyas", "",
                "Ureten: `ai/src/bekcili_kiyas.py`. Ortalama bekleme (sn), her hucre 10 deneme. "
                "Parantez: Max Pressure (duranlar)'dan iyi oldugu deneme sayisi. "
                "Butun yontemlerde bekci acik, 3 sn sari ve 1 sn all-red var; DQN 10 sn'de, digerleri 5 sn'de bir karar verir. "
                "Yolda kalan ve kavsaga giremeyen araclar da dahildir.", "",
                "`dalgali`: yogunluk 5 dakikada bir degisir. `surekli`: yogunluk bir saat ayni kalir. "
                "Ikisi de uretilmis trafiktir; PPO bu dosyalari ve dort hazir senaryoyu egitimde gormedi.", "",
                "| Yontem | " + " | ".join(GRUPLAR) + " | En uzun kirmizi (sn) |", "|---" * (len(GRUPLAR) + 2) + "|"]
    for ad, y in YONTEMLER.items():
        hucreler = []
        for trafikler in GRUPLAR.values():
            o = [sonuc[y, True, t]["ort"] for t in trafikler]
            mp = [sonuc["mp_duran", True, t]["ort"] for t in trafikler]
            iyi = "" if y == "mp_duran" else f" ({sum(a < b for a, b in zip(o, mp))}/10)"
            hucreler.append(f"{sum(o) / len(o):.1f}{iyi}")
        kirmizi = max(sonuc[y, True, t]["en_uzun_kirmizi"] for g in GRUPLAR.values() for t in g)
        satirlar.append(f"| {ad} | " + " | ".join(hucreler) + f" | {kirmizi} |")
    metin = "\n".join(satirlar) + "\n"
    with open(yol("results", "bekcili_kiyas.md"), "w", encoding="utf-8") as f:
        f.write(metin)
    print(metin)
