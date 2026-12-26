"""Dalgali trafikte kiyas: sabit program, Max Pressure ve PPO, bekci kapali ve acik.
10 trafigi (tohum 7001-7010) model ne egitimde ne dogrulamada gordu.

Calistir:  python ai/src/dalgali_kiyas.py     (tabloyu results/dalgali_kiyas.md'ye yazar)
"""
import os
import tempfile
from concurrent.futures import ProcessPoolExecutor

from all_red import GECIS_SN, KARAR_SN, AllRedKavsak
from ayarlar import yol
from bekci import FAZLAR, Bekci
from compare import calistir
from dalgali_trafik import uret
from max_pressure import MaxPressure

TEST = range(7001, 7011)
PPO_MODELI = yol("models", "ppo_kavsak.zip")
YONTEMLER = {"Sabit 15/15 sn": (15, 15), "Sabit 20/15 sn": (20, 15), "Max Pressure (butun araclar)": "mp",
             "Max Pressure (duranlar)": "mp_duran", "Yapay zeka (PPO)": PPO_MODELI}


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
    if yontem == "mp":
        return MaxPressure()
    if yontem == "mp_duran":
        return MaxPressure(True)
    if isinstance(yontem, tuple):
        return Sabit(*yontem)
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
    yontem, bekci_acik, tohum = is_
    model = Denetimli(model_yukle(yontem), bekci_acik)
    with tempfile.TemporaryDirectory() as klasor:
        rota = os.path.join(klasor, "trafik.rou.xml")
        uret(rota, tohum)
        bekleme, ort, _, _ = calistir("dalgali", model, rota, ortam=IzlenenKavsak)
    return {"ort": ort, "en_uzun_bekleme": max(bekleme), "en_uzun_kirmizi": en_uzun_kirmizi(model.env.isiklar)}


if __name__ == "__main__":
    isler = [(y, b, t) for b in (False, True) for y in YONTEMLER.values() for t in TEST]
    with ProcessPoolExecutor(max_workers=4) as havuz:
        sonuc = dict(zip(isler, havuz.map(olc, isler)))

    satirlar = ["# Dalgali trafikte kiyas", "",
                f"Ureten: `ai/src/dalgali_kiyas.py`. {len(TEST)} trafik, her biri 1 saat; yogunluk 5 dakikada bir degisir. "
                f"{KARAR_SN} sn'de bir karar, 3 sn sari, 1 sn all-red. "
                "Yolda kalan ve kavsaga giremeyen araclar da dahildir. PPO bu trafikleri egitimde gormedi.", ""]
    for bekci_acik in (False, True):
        satirlar += [f"## Bekci {'acik' if bekci_acik else 'kapali'}", "",
                     "| Yontem | Ort. bekleme (sn) | En dusuk-en yuksek | MP (duranlar)'dan iyi oldugu trafik | "
                     "En uzun kirmizi (sn) | En uzun bekleyen arac (sn) |", "|---" * 6 + "|"]
        mp = [sonuc["mp_duran", bekci_acik, t]["ort"] for t in TEST]
        for ad, y in YONTEMLER.items():
            s = [sonuc[y, bekci_acik, t] for t in TEST]
            o = [x["ort"] for x in s]
            iyi = "" if y == "mp_duran" else f"{sum(a < b for a, b in zip(o, mp))}/{len(TEST)}"
            satirlar.append(f"| {ad} | {sum(o) / len(o):.1f} | {min(o):.1f}-{max(o):.1f} | {iyi} | "
                            f"{max(x['en_uzun_kirmizi'] for x in s)} | {max(x['en_uzun_bekleme'] for x in s):.0f} |")
        satirlar.append("")
    metin = "\n".join(satirlar)
    with open(yol("results", "dalgali_kiyas.md"), "w", encoding="utf-8") as f:
        f.write(metin)
    print(metin)
