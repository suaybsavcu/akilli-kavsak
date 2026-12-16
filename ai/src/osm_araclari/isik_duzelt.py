"""Trafik isigini SECTIGIN kavsaga koyar, digerlerini kaldirir.

Adaylari gormek:   python src\\isik_duzelt.py
Isigi koymak:      python src\\isik_duzelt.py KAVSAK_ID
Sonra:             python src\\make_routes.py
"""
import subprocess
import sys
import sumolib

NET = "data/kavsak.net.xml"

net = sumolib.net.readNet(NET)

# En buyuk kavsak = en cok giris ve cikis yolu olan dugum
dugumler = [n for n in net.getNodes()
            if len(n.getIncoming()) >= 3 and len(n.getOutgoing()) >= 3]
if not dugumler:
    raise SystemExit("3+ yollu kavsak bulunamadi. Haritada kavsak var mi? sumo-gui ile bak.")

dugumler.sort(key=lambda n: -len(n.getConnections()))
print("En buyuk 5 aday (baglanti sayisina gore):")
for n in dugumler[:5]:
    print(f"  {n.getID()}  -> {len(n.getConnections())} baglanti")

if len(sys.argv) < 2:
    raise SystemExit("\nsumo-gui'de dogru kavsagin ID'sini bul, sonra:\n"
                     "  python src\\isik_duzelt.py KAVSAK_ID")

arg = sys.argv[1]
if "," in arg:   # koordinat verildi: "1010.18,915.27" -> en yakin kavsak
    a, b = (float(v) for v in arg.split(","))
    if abs(a) <= 90 and abs(b) <= 180:   # Google Maps koordinati (enlem, boylam)
        px, py = net.convertLonLat2XY(b, a)
    else:                                # sumo-gui koordinati (x, y)
        px, py = a, b
    adaylar = [n for n in net.getNodes() if len(n.getIncoming()) >= 2]
    ana = min(adaylar, key=lambda n: (n.getCoord()[0] - px) ** 2 + (n.getCoord()[1] - py) ** 2)
    nx, ny = ana.getCoord()
    print(f"\nKoordinata en yakin kavsak: {ana.getID()} "
          f"({((nx - px) ** 2 + (ny - py) ** 2) ** 0.5:.0f} m uzakta)")
else:
    ana = net.getNode(arg)
print(f"\nSecilen kavsak: {ana.getID()}  "
      f"({len(ana.getIncoming())} giris, {len(ana.getOutgoing())} cikis)")
try:
    x, y = ana.getCoord()
    lon, lat = net.convertXY2LonLat(x, y)
    print(f"Konumu (Google Maps'e yapistir): {lat:.5f}, {lon:.5f}")
except Exception:
    print("(Konum gosterilemedi; sumo-gui'de ID ile kontrol edebilirsin)")

eski = [t.getID() for t in net.getTrafficLights() if t.getID() != ana.getID()]

komut = [sumolib.checkBinary("netconvert"), "-s", NET, "-o", NET,
         "--tls.set", ana.getID()]
if eski:
    komut += ["--tls.unset", ",".join(eski)]
print("Calisiyor:", " ".join(komut))
subprocess.run(komut, check=True)

net = sumolib.net.readNet(NET)
isiklar = net.getTrafficLights()
print(f"\nBitti. Isik sayisi: {len(isiklar)}")
for t in isiklar:
    print(f"  {t.getID()}: {len(t.getConnections())} baglanti")
