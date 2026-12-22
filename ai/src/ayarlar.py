"""Egitim ve kiyaslamanin ORTAK ayarlari (ikisi ayni kosullarda calissin)."""
import os

# ai/ klasorunun tam yolu. Program hangi klasorden calisirsa calissin dogru dosyayi bulur.
AI_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def yol(*parcalar):
    """yol("data", "kavsak.net.xml") -> C:/.../ai/data/kavsak.net.xml"""
    return os.path.join(AI_DIR, *parcalar)


ORTAM = dict(
    net_file=yol("data", "kavsak.net.xml"),
    route_file=yol("data", "kavsak.rou.xml"),
    single_agent=True,
    use_gui=False,
    num_seconds=3600,
    delta_time=10,    # ajan 10 sn'de bir karar verir
    min_green=10,     # yesil en az 10 sn (gercekci; yayalar icin)
    yellow_time=3,    # sari 3 sn
)
