"""Sari + all-red gecisli kavsak ortami: 5 sn'de bir karar, 3 sn sari, 1 sn butun yonler kirmizi.
PPO bu ortamda egitildi; canli akis da ayni ortami kullanir (bkz. servis.py).
"""
from sumo_rl import SumoEnvironment

from bekci import SARI_SN

KARAR_SN = 5
ALL_RED_SN = 1
GECIS_SN = SARI_SN + ALL_RED_SN   # sumo-rl ikisini tek gecis suresi (yellow_time) sayar


class AllRedKavsak(SumoEnvironment):
    def __init__(self, **ayarlar):
        super().__init__(**{**ayarlar, "delta_time": KARAR_SN, "yellow_time": GECIS_SN})

    def _sumo_step(self):
        # sumo-rl gecis boyunca sari yakar. Sari suresi dolunca kalan 1 sn'yi kirmiziya ceviriyoruz;
        # gecis bitince sumo-rl yeni yesili kendisi yakar.
        for isik in self.traffic_signals.values():
            if isik.is_yellow and isik.time_since_last_phase_change == SARI_SN:
                self.sumo.trafficlight.setRedYellowGreenState(isik.id, "r" * len(isik.all_phases[0].state))
        super()._sumo_step()
