"""Max Pressure: yapay zeka kullanmayan akilli isik yontemi.
Kural: hangi yonde (giren arac - cikan arac) farki buyukse ona yesil yak.

Dene:  python ai/src/max_pressure.py
"""


class MaxPressure:
    def __init__(self, sadece_duranlar=False):
        # False: seritteki butun araclari say. True: yalnizca duran (kuyruktaki) araclari say.
        self.sadece_duranlar = sadece_duranlar

    def baglan(self, env):
        """compare.calistir simulasyonu acinca cagirir: hangi yesil hangi seritleri aciyor?"""
        self.sumo = env.sumo
        isik = env.traffic_signals[env.ts_ids[0]]
        baglantilar = self.sumo.trafficlight.getControlledLinks(isik.id)
        self.fazlar = []
        for faz in isik.green_phases:
            acik = [b[0] for b, harf in zip(baglantilar, faz.state) if b and harf in "Gg"]
            self.fazlar.append(({b[0] for b in acik}, {b[1] for b in acik}))   # (giren, cikan)

    def predict(self, obs, deterministic=True):
        """DQN ile ayni isim ve cikti: calistir ikisini de ayni sekilde kullanabilsin."""
        basinclar = [self._say(giren) - self._say(cikan) for giren, cikan in self.fazlar]
        return basinclar.index(max(basinclar)), None

    def _say(self, seritler):
        if self.sadece_duranlar:
            return sum(self.sumo.lane.getLastStepHaltingNumber(s) for s in seritler)
        return sum(self.sumo.lane.getLastStepVehicleNumber(s) for s in seritler)


if __name__ == "__main__":
    from compare import calistir
    for senaryo in ("sabah_pik", "gece"):
        _, bekleme, _, adet = calistir("max_pressure", MaxPressure(), route_file=f"data/{senaryo}.rou.xml")
        print(f"{senaryo}: ortalama bekleme {bekleme:.1f} sn, {adet} arac")