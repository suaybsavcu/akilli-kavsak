import type { Senaryo } from "./senaryolar";
import type { Ozet } from "./tipler";

export const VARSAYILAN_AD = "Diyarbakır - prototip kavşak";

const ortak = { kavsak_id: 1, ad: VARSAYILAN_AD };

// Backend kapalıyken gösterilen kayıtlı sonuçlar.
// Değerler ai/results/ozet_<senaryo>.json ile aynı; orada dosyası olmayan senaryo burada da yok.
export const KAYITLI_OZETLER: Partial<Record<Senaryo, Ozet>> = {
  varsayilan: {
    ...ortak,
    senaryo: "varsayilan",
    sabit: { ort_bekleme_sn: 77.2, ort_yolculuk_sn: 135.8, gecen_arac: 2120 },
    ai: { ort_bekleme_sn: 7.8, ort_yolculuk_sn: 52.9, gecen_arac: 2212 },
    fark_yuzde: { bekleme: -89.9, yolculuk: -61.0 },
  },
  sabah_pik: {
    ...ortak,
    senaryo: "sabah_pik",
    sabit: { ort_bekleme_sn: 160.7, ort_yolculuk_sn: 224.7, gecen_arac: 2407 },
    ai: { ort_bekleme_sn: 100.0, ort_yolculuk_sn: 185.4, gecen_arac: 2453 },
    fark_yuzde: { bekleme: -37.7, yolculuk: -17.5 },
  },
  aksam_pik: {
    ...ortak,
    senaryo: "aksam_pik",
    sabit: { ort_bekleme_sn: 174.9, ort_yolculuk_sn: 238.1, gecen_arac: 2379 },
    ai: { ort_bekleme_sn: 73.3, ort_yolculuk_sn: 153.8, gecen_arac: 2485 },
    fark_yuzde: { bekleme: -58.1, yolculuk: -35.4 },
  },
  gece: {
    ...ortak,
    senaryo: "gece",
    sabit: { ort_bekleme_sn: 14.1, ort_yolculuk_sn: 57.0, gecen_arac: 614 },
    ai: { ort_bekleme_sn: 2.8, ort_yolculuk_sn: 44.4, gecen_arac: 618 },
    fark_yuzde: { bekleme: -79.8, yolculuk: -22.1 },
  },
};
