"""Fail-safe bekcisi: AI'nin kararini isiga gitmeden once denetler.
Kurallar: security/FAIL_SAFE.md
"""
import math

FAZLAR = ("dogu_bati_yesil", "kuzey_guney_yesil")
EN_AZ_YESIL_SN = 10       # K1: yesil bu sure dolmadan degismez
SARI_SN = 3               # K2: sariyi sumo-rl uygular (ayarlar.py, yellow_time)
AI_CEVAP_SINIRI_SN = 15   # K3: AI en gec bu surede cevap vermeli
EN_FAZLA_KIRMIZI_SN = 120  # K5: hicbir yon bundan uzun kirmizida kalmaz
IHLAL_PENCERESI_SN = 300  # K6: son 5 dakikaya bak
IHLAL_SINIRI = 3          # K6: bu kadar ihlalde AI kilitlenir
SORUNSUZ_SURE_SN = 300    # K7: AI'a donmek icin 5 dakika sorunsuz oneri
KARAR_ARALIGI_SN = 10     # AI her 10 sn'de bir karar verir
SABIT_YESIL_SN = 42       # sabit programda her yonun yesil suresi


class Bekci:
    def __init__(self):
        self.yedekte = False   # True olunca isigi sabit program yonetir
        self.neden = ""        # sabit programa neden gecildi (log icin)
        self.kilitli = False   # True ise AI'a donmek icin insan onayi gerekir
        self.son_yesil = {}    # her yon en son ne zaman yesildi
        self.ihlaller = []     # son 5 dakikadaki ihlallerin zamanlari
        self.sorunsuz_basi = None   # AI ne zamandan beri sorunsuz oneriyor
        self.yedek_faz = FAZLAR[0]  # sabit programin en son verdigi faz
        self.suresiz_adim = 0       # faz ya da sure okunamazsa sureyi karar sayarak olc

    def denetle(self, onerilen_faz, simdiki_faz, fazda_gecen_sn, ai_cevap_sn, zaman_sn):
        """(uygulanacak_faz, kaynak) doner. kaynak: "ai" ya da "sabit_yedek"."""
        try:
            if not math.isfinite(zaman_sn):
                raise ValueError("zaman_sn gecersiz")
            self._yesili_kaydet(simdiki_faz, zaman_sn)
            cevap_zamaninda = ai_cevap_sn is not None and 0 <= ai_cevap_sn <= AI_CEVAP_SINIRI_SN   # K3
            faz_gecerli = onerilen_faz in FAZLAR                       # K4
            if not cevap_zamaninda or not faz_gecerli:
                self.neden = "gecersiz faz" if cevap_zamaninda else "AI zamaninda cevap vermedi"
                self._ihlal_kaydet(zaman_sn)
            elif self.yedekte:
                self._ai_donebilir_mi(zaman_sn)
            if self.yedekte:
                return self._yedek(simdiki_faz, fazda_gecen_sn), "sabit_yedek"
            if not math.isfinite(fazda_gecen_sn):
                raise ValueError("fazda_gecen_sn gecersiz")
            if simdiki_faz not in FAZLAR:   # hangi yon yesil bilinmeden K1 ve K5 uygulanamaz
                raise ValueError("simdiki_faz okunamadi")
            faz = self._sure_kurallari(onerilen_faz, simdiki_faz, fazda_gecen_sn, zaman_sn)
            # Faz sonradan okunamazsa sabit program buradan devam eder
            self.suresiz_adim = self.suresiz_adim + 1 if faz == self.yedek_faz else 0
            self.yedek_faz = faz
            return faz, "ai"
        except Exception:
            # Bekcinin kendisi hata verse bile sonuc sabit programdir
            self.neden = "bekci hatasi"
            self.yedekte = True
            self.sorunsuz_basi = None
            return self._yedek(simdiki_faz, fazda_gecen_sn), "sabit_yedek"

    def insan_onayi(self):
        """K6 kilidini acar ve kontrolu AI'a geri verir. Yalnizca bir insan cagirmali."""
        self.yedekte = False
        self.kilitli = False
        self.ihlaller = []
        self.sorunsuz_basi = None

    def _ihlal_kaydet(self, zaman_sn):
        self.yedekte = True
        self.sorunsuz_basi = None
        self.ihlaller = [z for z in self.ihlaller if zaman_sn - z <= IHLAL_PENCERESI_SN]
        self.ihlaller.append(zaman_sn)
        if len(self.ihlaller) >= IHLAL_SINIRI:   # K6
            self.kilitli = True

    def _ai_donebilir_mi(self, zaman_sn):
        if self.sorunsuz_basi is None:
            self.sorunsuz_basi = zaman_sn
        if not self.kilitli and zaman_sn - self.sorunsuz_basi >= SORUNSUZ_SURE_SN:   # K7
            self.yedekte = False
            self.sorunsuz_basi = None

    def _yesili_kaydet(self, simdiki_faz, zaman_sn):
        for faz in FAZLAR:
            if faz == simdiki_faz or faz not in self.son_yesil:
                self.son_yesil[faz] = zaman_sn

    def _sure_kurallari(self, onerilen_faz, simdiki_faz, fazda_gecen_sn, zaman_sn):
        # K1: yesil daha yeni yandi, degistirme
        if simdiki_faz in FAZLAR and fazda_gecen_sn < EN_AZ_YESIL_SN:
            return simdiki_faz
        # K5: bir sonraki karari beklersek 120 sn asilacaksa o yone simdi yesil yak
        for faz in FAZLAR:
            kirmizi_sn = zaman_sn - self.son_yesil[faz]
            if kirmizi_sn + KARAR_ARALIGI_SN + SARI_SN > EN_FAZLA_KIRMIZI_SN:
                return faz
        return onerilen_faz

    def _yedek(self, simdiki_faz, fazda_gecen_sn):
        """Sabit program. Girdiler bozuksa bile donmaz: kendi hatirladigi faz ve sayacla ilerler."""
        try:
            okunuyor = simdiki_faz in FAZLAR and math.isfinite(fazda_gecen_sn)
        except Exception:
            okunuyor = False
        if okunuyor:
            self.suresiz_adim = 0
        else:
            simdiki_faz = simdiki_faz if simdiki_faz in FAZLAR else self.yedek_faz
            self.suresiz_adim += 1
            fazda_gecen_sn = self.suresiz_adim * KARAR_ARALIGI_SN
        self.yedek_faz = self._sabit_program(simdiki_faz, fazda_gecen_sn)
        if self.yedek_faz != simdiki_faz:
            self.suresiz_adim = 0
        return self.yedek_faz

    def _sabit_program(self, simdiki_faz, fazda_gecen_sn):
        """Yesil suresi dolduysa siradaki yone gec, dolmadiysa ayni yonde kal."""
        if fazda_gecen_sn < SABIT_YESIL_SN:
            return simdiki_faz
        return FAZLAR[1] if simdiki_faz == FAZLAR[0] else FAZLAR[0]


if __name__ == "__main__":
    DB, KG = FAZLAR
    print("1 normal karar :", Bekci().denetle(KG, DB, 20, 1, 100))
    print("2 AI gec kaldi :", Bekci().denetle(KG, DB, 20, 16, 100))
    print("3 gecersiz faz :", Bekci().denetle("herkes_yesil", DB, 20, 1, 100))
    print("4 AI cevap yok :", Bekci().denetle(None, DB, 50, None, 100))
    print("5 yesil 6 sn   :", Bekci().denetle(KG, DB, 6, 1, 100))
    print("6 yesil 10 sn  :", Bekci().denetle(KG, DB, 10, 1, 100))

    # AI inatla hep dogu-bati istiyor: kuzey-guney ne zaman yesil alacak?
    bekci = Bekci()
    for zaman in range(0, 200, 10):
        faz, kaynak = bekci.denetle(DB, DB, zaman, 1, zaman)
        if faz == KG:
            print("7 kuzey-guney", zaman, "sn bekledi, bekci yesil yakti")
            break

    # K7: tek ihlal, sonra hep sorunsuz. AI ne zaman geri doner?
    bekci = Bekci()
    bekci.denetle(None, DB, 20, None, 0)
    for zaman in range(10, 1000, 10):
        faz, kaynak = bekci.denetle(DB, DB, 20, 1, zaman)
        if kaynak == "ai":
            print("8 AI", zaman, "saniye sonra geri dondu")
            break

    # K6: 3 ihlal. Uzun sure sorunsuz olsa bile insan onayi olmadan donmemeli
    bekci = Bekci()
    for zaman in (0, 10, 20):
        bekci.denetle(None, DB, 20, None, zaman)
    for zaman in range(30, 2000, 10):
        faz, kaynak = bekci.denetle(DB, DB, 20, 1, zaman)
    print("9 onaydan once :", kaynak)
    bekci.insan_onayi()
    print("10 onaydan sonra:", bekci.denetle(DB, DB, 20, 1, 2000)[1])
