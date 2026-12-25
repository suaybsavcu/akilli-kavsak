"""Sabit sureli isik ile yapay zekayi AYNI trafikte kiyaslar.
Calistir:  python src\\compare.py
Olcu: her aracin yolculuk boyunca toplam bekleme suresi (SUMO tripinfo).
"""
import os
import uuid
import xml.etree.ElementTree as ET

import matplotlib.pyplot as plt
from sumo_rl import SumoEnvironment
from stable_baselines3 import DQN

from ayarlar import ORTAM, yol


def calistir(ad, model=None, route_file=None, ek_dosya=None, tohum=42):
    """route_file verilmezse ayarlar.py'deki varsayilan trafik kullanilir."""
    trafik = yol(route_file) if route_file else ORTAM["route_file"]
    ayarlar = {**ORTAM, "route_file": trafik}
    # Her calismaya ayri dosya adi: ayni senaryo ayni anda iki kere calisirsa karismasin
    trip = yol("results", f"{ad}_{uuid.uuid4().hex}_trip.xml")   # sonuc dosyasinin tam yolu
    # sumo-rl bu ek komutu bosluklardan boluyor: "kurt adam" gibi bosluklu klasor adi bozulur.
    # O yuzden SUMO'ya su anki klasore gore kisa (goreli) yolu veriyoruz.
    komut = f"--tripinfo-output {os.path.relpath(trip)}"
    if ek_dosya:   # ornek: data/aktue.add.xml (sensorlu isik programi)
        komut += f" --additional-files {os.path.relpath(yol(ek_dosya))}"
    env = SumoEnvironment(**ayarlar, sumo_seed=tohum, fixed_ts=(model is None),
                          additional_sumo_cmd=komut)
    obs, _ = env.reset()
    if hasattr(model, "baglan"):   # Max Pressure seritleri kendisi sayar
        model.baglan(env)
    bitti = False
    while not bitti:
        aksiyon = model.predict(obs, deterministic=True)[0] if model else 0
        obs, _, term, trunc, _ = env.step(aksiyon)
        bitti = term or trunc
    env.close()
    araclar = ET.parse(trip).getroot().findall("tripinfo")
    os.remove(trip)   # sonucu okuduk, gecici dosyaya gerek kalmadi
    bekleme = [float(a.get("waitingTime")) for a in araclar]
    sure = [float(a.get("duration")) for a in araclar]
    return bekleme, sum(bekleme) / len(bekleme), sum(sure) / len(sure), len(araclar)

if __name__ == "__main__":
    sabit_b, sabit_ort, sabit_sure, sabit_n = calistir("sabit")
    ajan_b, ajan_ort, ajan_sure, ajan_n = calistir("ajan", DQN.load("models/dqn_kavsak"))

    print(f"Sabit isik : ort. bekleme {sabit_ort:6.1f} sn | ort. yolculuk {sabit_sure:6.1f} sn | {sabit_n} arac gecti")
    print(f"Yapay zeka : ort. bekleme {ajan_ort:6.1f} sn | ort. yolculuk {ajan_sure:6.1f} sn | {ajan_n} arac gecti")
    print(f"Bekleme iyilesmesi: %{(sabit_ort - ajan_ort) / sabit_ort * 100:.1f}")

    plt.figure(figsize=(8, 4.5))
    plt.bar(["Sabit sureli isik", "Yapay zeka (DQN)"], [sabit_ort, ajan_ort], color=["#999999", "#2a7ab9"])
    for i, v in enumerate([sabit_ort, ajan_ort]):
        plt.text(i, v, f"{v:.1f} sn", ha="center", va="bottom")
    plt.ylabel("Arac basi ortalama bekleme (sn)")
    plt.title("Kavsak: sabit isik vs yapay zeka")
    plt.tight_layout()
    plt.savefig("results/karsilastirma.png", dpi=150)
    print("Grafik: results/karsilastirma.png")
