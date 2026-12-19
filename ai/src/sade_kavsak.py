"""Kavsagin SADELESTIRILMIS dijital ikizini kurar (harita + trafik).

Neden: OpenStreetMap bu kavsagi onlarca kucuk parcaya bolmus; SUMO onu
tek isikli kavsak olarak kuramiyor. Ayni kollari (ana bulvar + 2 yan yol)
temiz bir modelle kuruyoruz. Gercek geometriye sonra donulebilir.

Kullanim:  python src\\sade_kavsak.py
Cikti:     data/kavsak.net.xml  ve  data/kavsak.rou.xml
"""
import os
import subprocess

import sumolib

# ---- AYARLAR (gercege gore degistir) --------------------------------------
KOL_UZUNLUK = 250          # her kolun uzunlugu (m)
ANA_SERIT = 2              # ana bulvar: her yon icin serit sayisi
YAN_SERIT = 1              # yan yollar: her yon icin serit sayisi
HIZ = 13.9                 # m/s (50 km/s)
SURE = 3600                # simulasyon suresi (sn)

# Saatte kac arac gelsin (giris kolu -> {cikis kolu: arac/saat})
# Saatte kac arac gelsin (giris kolu -> {cikis kolu: arac/saat})
# Varsayim: sehir merkezi DOGU tarafinda. Faz 3'te gercek sayimla degisecek.
SENARYOLAR = {
    "varsayilan": {   # normal gun ici
        "bati":  {"dogu": 600, "kuzey": 100, "guney": 100},
        "dogu":  {"bati": 600, "kuzey": 100, "guney": 100},
        "kuzey": {"guney": 160, "bati": 80, "dogu": 80},
        "guney": {"kuzey": 160, "bati": 80, "dogu": 80},
    },
    "sabah_pik": {    # ise gidis: doguya (merkeze) giden yogun
        "bati":  {"dogu": 1000, "kuzey": 120, "guney": 120},
        "dogu":  {"bati": 450, "kuzey": 80, "guney": 80},
        "kuzey": {"guney": 150, "bati": 60, "dogu": 210},
        "guney": {"kuzey": 150, "bati": 60, "dogu": 200},
    },
    "aksam_pik": {    # eve donus: batiya (merkezden) giden yogun
        "bati":  {"dogu": 450, "kuzey": 80, "guney": 80},
        "dogu":  {"bati": 1000, "kuzey": 120, "guney": 120},
        "kuzey": {"guney": 150, "bati": 210, "dogu": 60},
        "guney": {"kuzey": 150, "bati": 200, "dogu": 60},
    },
    "gece": {         # sakin
        "bati":  {"dogu": 180, "kuzey": 25, "guney": 25},
        "dogu":  {"bati": 180, "kuzey": 25, "guney": 25},
        "kuzey": {"guney": 40, "bati": 20, "dogu": 20},
        "guney": {"kuzey": 40, "bati": 20, "dogu": 20},
    },
}
# ---------------------------------------------------------------------------

L = KOL_UZUNLUK
KOLLAR = {  # ad: (x, y, serit)
    "bati": (-L, 0, ANA_SERIT), "dogu": (L, 0, ANA_SERIT),
    "kuzey": (0, L, YAN_SERIT), "guney": (0, -L, YAN_SERIT),
}
os.makedirs("data", exist_ok=True)

with open("data/sade.nod.xml", "w", encoding="utf-8") as f:
    f.write('<nodes>\n  <node id="merkez" x="0" y="0" type="traffic_light"/>\n')
    for ad, (x, y, _) in KOLLAR.items():
        f.write(f'  <node id="{ad}" x="{x}" y="{y}" type="priority"/>\n')
    f.write("</nodes>\n")

with open("data/sade.edg.xml", "w", encoding="utf-8") as f:
    f.write("<edges>\n")
    for ad, (_, _, s) in KOLLAR.items():
        f.write(f'  <edge id="{ad}_giris" from="{ad}" to="merkez" numLanes="{s}" speed="{HIZ}"/>\n')
        f.write(f'  <edge id="{ad}_cikis" from="merkez" to="{ad}" numLanes="{s}" speed="{HIZ}"/>\n')
    f.write("</edges>\n")

subprocess.run([sumolib.checkBinary("netconvert"),
                "-n", "data/sade.nod.xml", "-e", "data/sade.edg.xml",
                "-o", "data/kavsak.net.xml", "--no-turnarounds", "true",
                "--tls.default-type", "static"], check=True)

def rota_dosyasi(senaryo):
    """varsayilan -> data/kavsak.rou.xml, digerleri -> data/<senaryo>.rou.xml"""
    if senaryo == "varsayilan":
        return "data/kavsak.rou.xml"
    return f"data/{senaryo}.rou.xml"


for senaryo, talep in SENARYOLAR.items():
    with open(rota_dosyasi(senaryo), "w", encoding="utf-8") as f:
        f.write('<routes>\n  <vType id="araba" vClass="passenger"/>\n')
        for giris, hedefler in talep.items():
            for cikis, adet in hedefler.items():
                f.write(f'  <flow id="{giris}_{cikis}" type="araba" begin="0" end="{SURE}" '
                        f'from="{giris}_giris" to="{cikis}_cikis" vehsPerHour="{adet}" '
                        f'departLane="best" departSpeed="max"/>\n')
        f.write("</routes>\n")
    toplam = sum(sum(h.values()) for h in talep.values())
    print(f"Hazir: {rota_dosyasi(senaryo)}  ({senaryo}, toplam {toplam} arac/saat)")
print(f"Hazir: data/kavsak.net.xml + data/kavsak.rou.xml  (toplam {toplam} arac/saat)")
