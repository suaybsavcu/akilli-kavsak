"""Rastgele trafik uretir. uret: her 5 dakikada yonlerin yogunlugu degisir, araclar rastgele araliklarla gelir.
uret_surekli: yogunluk bir saat boyunca ayni kalir.
Ayni tohum her zaman ayni dosyayi verir.
"""
import numpy as np

SURE_SN, DILIM_SN = 3600, 300
# giris kollarinin arac/saat degeri: (bati, dogu, kuzey, guney)
REJIMLER = {
    "dengeli": (750, 750, 300, 300),
    "bulvar_yogun": (1150, 900, 130, 130),
    "yan_yol_yogun": (350, 350, 520, 520),
    "tek_yan_yol": (450, 450, 620, 120),
    "sakin": (200, 200, 70, 70),
}
CIKISLAR = {   # giris -> {cikis: pay}
    "bati": {"dogu": .75, "kuzey": .125, "guney": .125},
    "dogu": {"bati": .75, "kuzey": .125, "guney": .125},
    "kuzey": {"guney": .5, "bati": .25, "dogu": .25},
    "guney": {"kuzey": .5, "bati": .25, "dogu": .25},
}


def uret(dosya, tohum):
    r = np.random.default_rng(tohum)
    satirlar, plan = [], []
    for basla in range(0, SURE_SN, DILIM_SN):
        rejim = str(r.choice(list(REJIMLER)))
        plan.append(rejim)
        for kol, saatlik in zip(CIKISLAR, REJIMLER[rejim]):
            saatlik *= r.uniform(0.8, 1.2)
            for cikis, pay in CIKISLAR[kol].items():
                satirlar.append(
                    f'  <flow id="{kol}_{cikis}_{basla}" type="araba" begin="{basla}" end="{basla + DILIM_SN}" '
                    f'from="{kol}_giris" to="{cikis}_cikis" probability="{saatlik * pay / 3600:.5f}" '
                    f'departLane="best" departSpeed="max"/>\n')
    with open(dosya, "w", encoding="utf-8") as f:
        f.write('<routes>\n  <vType id="araba" vClass="passenger"/>\n' + "".join(satirlar) + "</routes>\n")
    return plan


def uret_surekli(dosya, tohum):
    """Bir saat boyunca ayni yogunlukta trafik: geceden (600 arac/saat) yogun saate (2900) kadar.
    Ana yol, yan yol ve donus paylari da tohuma gore degisir. Trafiklerin yarisinda araclar esit aralikla gelir.
    """
    r = np.random.default_rng(tohum)
    toplam = r.uniform(600, 2900) if r.random() < .3 else r.uniform(2000, 2900)   # cogu yogun: zor olan o
    ana_pay = r.uniform(.55, .85)
    bati_payi, kuzey_payi = r.uniform(.3, .7), r.uniform(.35, .65)
    esit_aralik = r.random() < .5
    saatlik = {"bati": toplam * ana_pay * bati_payi, "dogu": toplam * ana_pay * (1 - bati_payi),
               "kuzey": toplam * (1 - ana_pay) * kuzey_payi, "guney": toplam * (1 - ana_pay) * (1 - kuzey_payi)}
    satirlar = []
    for kol, cikislar in CIKISLAR.items():
        paylar = r.dirichlet([20 * p for p in cikislar.values()])
        for cikis, pay in zip(cikislar, paylar):
            adet = max(saatlik[kol] * pay, 1)
            siklik = f'vehsPerHour="{adet:.1f}"' if esit_aralik else f'probability="{adet / 3600:.5f}"'
            satirlar.append(f'  <flow id="{kol}_{cikis}" type="araba" begin="0" end="{SURE_SN}" '
                            f'from="{kol}_giris" to="{cikis}_cikis" {siklik} departLane="best" departSpeed="max"/>\n')
    with open(dosya, "w", encoding="utf-8") as f:
        f.write('<routes>\n  <vType id="araba" vClass="passenger"/>\n' + "".join(satirlar) + "</routes>\n")
