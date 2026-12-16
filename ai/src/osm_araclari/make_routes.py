"""Kavsaktaki ana trafik isigindan GECEN trafik uretir.

Kullanim:  python src\\make_routes.py
Cikti:     data/kavsak.rou.xml
"""
import sumolib

NET = "data/kavsak.net.xml"
OUT = "data/kavsak.rou.xml"
GIRIS_BASINA_ARAC = 300   # her giris yolundan saatte kac arac (yogunluk ayari)
SURE = 3600               # saniye
YAKLASMA_M = 150          # arac isiga en az bu kadar uzaktan baslasin


def geri_uzat(edge, min_m):
    """Giris yolunu geriye dogru uzatir ki kuyruk olusabilsin."""
    yol, toplam = [edge], edge.getLength()
    while toplam < min_m:
        ilk = yol[0]
        aday = [e for e in ilk.getIncoming()
                if e.getFromNode() != ilk.getToNode() and e not in yol]
        if not aday:
            break
        onceki = max(aday, key=lambda e: e.getLength())
        yol.insert(0, onceki)
        toplam += onceki.getLength()
    return yol


net = sumolib.net.readNet(NET)
isiklar = net.getTrafficLights()
print(f"Haritadaki trafik isigi sayisi: {len(isiklar)}")
if not isiklar:
    raise SystemExit("Hic isik yok! netconvert'i --tls.guess true ile calistir.")

ana = max(isiklar, key=lambda t: len(t.getConnections()))
print(f"Ana isik: {ana.getID()} ({len(ana.getConnections())} baglanti)")

if len(isiklar) > 1:
    digerleri = ",".join(t.getID() for t in isiklar if t is not ana)
    print("\n!! Birden fazla isik var. Ajan sadece birini yonetebilir.")
    print("Asagidaki komutla digerlerini kaldir, sonra bu dosyayi tekrar calistir:\n")
    print(f'netconvert -s {NET} -o {NET} --tls.unset "{digerleri}"\n')
    raise SystemExit(1)

# Isigin kontrol ettigi hareketler: (giris yolu -> cikis yolu)
hareketler = {}
for giris_serit, cikis_serit, _ in ana.getConnections():
    g, c = giris_serit.getEdge(), cikis_serit.getEdge()
    if c.getToNode() == g.getFromNode():   # U donusu atla
        continue
    hareketler.setdefault(g, set()).add(c)

satirlar = ['<routes>', '  <vType id="araba" vClass="passenger"/>']
n = 0
for g, cikislar in hareketler.items():
    yaklasma = [e.getID() for e in geri_uzat(g, YAKLASMA_M)]
    pay = GIRIS_BASINA_ARAC / len(cikislar)
    for c in cikislar:
        edges = " ".join(yaklasma + [c.getID()])
        satirlar.append(f'  <route id="r{n}" edges="{edges}"/>')
        satirlar.append(
            f'  <flow id="f{n}" type="araba" route="r{n}" begin="0" end="{SURE}" '
            f'vehsPerHour="{pay:.0f}" departLane="best" departSpeed="max"/>')
        n += 1
satirlar.append('</routes>')

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(satirlar))

print(f"{len(hareketler)} giris yolu, {n} hareket yazildi -> {OUT}")
print(f"Toplam yaklasik {GIRIS_BASINA_ARAC * len(hareketler)} arac/saat")
