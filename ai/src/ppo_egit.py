"""PPO'yu dalgali trafikte egitir. Her episode'da yeni uretilmis trafik gorur.
Calistir:  python src/ppo_egit.py <odul> <seed> <cikti klasoru>     odul: bekleme | kuyruk
Yarida kalirsa ayni komut son kayittan devam eder.

models/ppo_kavsak.zip: odul kuyruk, seed 2, 300.000 adim. Dort egitimin (iki odul, ikiser seed)
butun kayitlari arasinda dogrulama trafiginde en iyi cikan oydu.
"""
import json
import multiprocessing
import os
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import torch
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

from all_red import AllRedKavsak
from ayarlar import ORTAM
from dalgali_kiyas import olc
from dalgali_trafik import uret

TOPLAM_ADIM, KAYIT_ADIMI = 300_000, 30_000
ODULLER = {"bekleme": "diff-waiting-time", "kuyruk": "queue"}
# Tohum araliklari ayri: egitim 1.000.000+, dogrulama 8001-8010, final testi 7001-7010 (dalgali_kiyas.py)
DOGRULAMA = range(8001, 8011)


class DalgaliKavsak(AllRedKavsak):
    """Her reset'te yeni tohumla yeni trafik ureten ortam."""

    def __init__(self, odul, seed, episode, klasor):
        self.seed_, self.episode_ = seed, episode
        self.rota = os.path.join(klasor, "egitim.rou.xml")
        uret(self.rota, self._tohum())
        super().__init__(**{**ORTAM, "route_file": self.rota}, reward_fn=ODULLER[odul],
                         sumo_seed=self._tohum(), sumo_warnings=False,
                         add_system_info=False, add_per_agent_info=False)

    def _tohum(self):
        return 1_000_000 + self.seed_ * 100_000 + self.episode_

    def reset(self, seed=None, **kwargs):   # SB3'un seed'i yok sayilir: tohumu biz veriyoruz
        self.episode_ += 1
        self.sumo_seed = self._tohum()
        uret(self.rota, self._tohum())
        return super().reset(**kwargs)


def egit(odul, seed, cikti):
    torch.set_num_threads(1)
    os.makedirs(cikti, exist_ok=True)
    durum_dosyasi = os.path.join(cikti, "durum.json")
    durum = {"adim": 0, "episode": 0, "dogrulama": []}
    if os.path.exists(durum_dosyasi):
        with open(durum_dosyasi) as f:
            durum = json.load(f)
    with tempfile.TemporaryDirectory() as klasor:
        ortam = DalgaliKavsak(odul, seed, durum["episode"], klasor)
        vec = DummyVecEnv([lambda: Monitor(ortam)])
        if durum["adim"]:
            son = os.path.join(cikti, f"model_{durum['adim']}")
            vec = VecNormalize.load(son + "_norm.pkl", vec)
            model = PPO.load(son, env=vec, device="cpu")
        else:
            vec = VecNormalize(vec, norm_obs=False, norm_reward=True)   # iki odulun olcegi farkli
            model = PPO("MlpPolicy", vec, n_steps=2000, batch_size=100, ent_coef=0.01, seed=seed, device="cpu")
        while durum["adim"] < TOPLAM_ADIM:
            model.learn(KAYIT_ADIMI, reset_num_timesteps=False)
            ad = f"model_{model.num_timesteps}"
            gecici = os.path.join(klasor, ad)
            model.save(gecici)
            vec.save(gecici + "_norm.pkl")
            # Olcum ayri surecte: egitim simulasyonu acikken ikinci simulasyon karismasin
            with ProcessPoolExecutor(1, mp_context=multiprocessing.get_context("spawn")) as p:
                bekleme = [r["ort"] for r in p.map(olc, [(gecici + ".zip", False, t) for t in DOGRULAMA])]
            for uzanti in (".zip", "_norm.pkl"):
                shutil.copyfile(gecici + uzanti, os.path.join(cikti, ad + uzanti))
            ort = sum(bekleme) / len(bekleme)
            durum["adim"], durum["episode"] = model.num_timesteps, ortam.episode_
            durum["dogrulama"].append({"adim": model.num_timesteps, "ort": ort, "trafikler": bekleme})
            with open(durum_dosyasi + ".yeni", "w") as f:
                json.dump(durum, f)
            os.replace(durum_dosyasi + ".yeni", durum_dosyasi)   # yarim yazilmis durum kalmasin
            print(f"KAYIT {odul} seed{seed} {durum['adim']} dogrulama {ort:.1f}", flush=True)
        vec.close()


if __name__ == "__main__":
    egit(sys.argv[1], int(sys.argv[2]), sys.argv[3])
