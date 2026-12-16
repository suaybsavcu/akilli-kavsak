"""Egitim ve kiyaslamanin ORTAK ayarlari (ikisi ayni kosullarda calissin)."""
ORTAM = dict(
    net_file="data/kavsak.net.xml",
    route_file="data/kavsak.rou.xml",
    single_agent=True,
    use_gui=False,
    num_seconds=3600,
    delta_time=10,    # ajan 10 sn'de bir karar verir
    min_green=10,     # yesil en az 10 sn (gercekci; yayalar icin)
    yellow_time=3,    # sari 3 sn
)
