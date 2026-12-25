"""Butun yontemleri dort senaryoda kiyaslar, tabloyu results/kiyas_tablosu.md'ye yazar.
Her kiyas 3 farkli rastgele trafikle tekrarlanir. Birkac dakika surer.

Calistir:  python ai/src/kiyas_tablosu.py
"""
from concurrent.futures import ProcessPoolExecutor

from stable_baselines3 import DQN

from ayarlar import yol
from compare import calistir
from max_pressure import MaxPressure

SENARYOLAR = {
    "varsayilan": "data/kavsak.rou.xml",
    "sabah_pik": "data/sabah_pik.rou.xml",
    "aksam_pik": "data/aksam_pik.rou.xml",
    "gece": "data/gece.rou.xml",
}
YONTEMLER = ["Sabit isik", "Sensorlu (aktue)", "Max Pressure", "Max Pressure (duranlar)", "Yapay zeka (DQN)"]
TOHUMLAR = [42, 43, 44]   # rastgele trafik numaralari


def tek_deneme(is_):
    yontem, senaryo, tohum = is_
    model, ek_dosya = None, None
    if yontem == "Sensorlu (aktue)":
        ek_dosya = "data/aktue.add.xml"
    elif yontem == "Max Pressure":
        model = MaxPressure()
    elif yontem == "Max Pressure (duranlar)":
        model = MaxPressure(sadece_duranlar=True)
    elif yontem == "Yapay zeka (DQN)":
        model = DQN.load(yol("models", "dqn_kavsak"))
    _, bekleme, _, adet = calistir("tablo", model, SENARYOLAR[senaryo], ek_dosya, tohum)
    return bekleme, adet


def tablo_yaz(baslik, hucreler):
    satirlar = [f"## {baslik}", "", "| Yontem | " + " | ".join(SENARYOLAR) + " |",
                "|---" * (len(SENARYOLAR) + 1) + "|"]
    for yontem in YONTEMLER:
        satirlar.append(f"| {yontem} | " + " | ".join(hucreler[yontem, s] for s in SENARYOLAR) + " |")
    return "\n".join(satirlar) + "\n"


if __name__ == "__main__":
    isler = [(y, s, t) for y in YONTEMLER for s in SENARYOLAR for t in TOHUMLAR]
    with ProcessPoolExecutor(max_workers=4) as havuz:   # ayni anda 4 simulasyon
        sonuclar = dict(zip(isler, havuz.map(tek_deneme, isler)))

    bekleme, adet = {}, {}
    for y in YONTEMLER:
        for s in SENARYOLAR:
            b = [sonuclar[y, s, t][0] for t in TOHUMLAR]
            a = [sonuclar[y, s, t][1] for t in TOHUMLAR]
            bekleme[y, s] = f"{sum(b) / len(b):.1f} ({min(b):.1f}-{max(b):.1f})"
            adet[y, s] = f"{sum(a) / len(a):.0f}"

    metin = ("# Kiyas tablosu\n\nUreten: `ai/src/kiyas_tablosu.py`. "
             f"Her hucre {len(TOHUMLAR)} denemenin ortalamasi, parantezde en dusuk ve en yuksek deger.\n\n"
             + tablo_yaz("Ortalama bekleme (sn, dusuk olan iyi)", bekleme) + "\n"
             + tablo_yaz("Kavsaktan gecen arac (yuksek olan iyi)", adet))
    with open(yol("results", "kiyas_tablosu.md"), "w", encoding="utf-8") as f:
        f.write(metin)
    print(metin)
