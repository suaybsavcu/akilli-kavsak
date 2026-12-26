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
    sabit: { ort_bekleme_sn: 52.1, ort_yolculuk_sn: 106.6, gecen_arac: 2120 },
    ai: { ort_bekleme_sn: 22.5, ort_yolculuk_sn: 74.8, gecen_arac: 2189 },
    fark_yuzde: { bekleme: -56.8, yolculuk: -29.8 },
  },
  sabah_pik: {
    ...ortak,
    senaryo: "sabah_pik",
    sabit: { ort_bekleme_sn: 64.0, ort_yolculuk_sn: 130.5, gecen_arac: 2407 },
    ai: { ort_bekleme_sn: 33.0, ort_yolculuk_sn: 105.3, gecen_arac: 2497 },
    fark_yuzde: { bekleme: -48.4, yolculuk: -19.3 },
  },
  aksam_pik: {
    ...ortak,
    senaryo: "aksam_pik",
    sabit: { ort_bekleme_sn: 64.9, ort_yolculuk_sn: 131.1, gecen_arac: 2379 },
    ai: { ort_bekleme_sn: 38.8, ort_yolculuk_sn: 118.5, gecen_arac: 2467 },
    fark_yuzde: { bekleme: -40.2, yolculuk: -9.7 },
  },
  gece: {
    ...ortak,
    senaryo: "gece",
    sabit: { ort_bekleme_sn: 13.8, ort_yolculuk_sn: 57.0, gecen_arac: 614 },
    ai: { ort_bekleme_sn: 12.3, ort_yolculuk_sn: 55.1, gecen_arac: 612 },
    fark_yuzde: { bekleme: -10.7, yolculuk: -3.3 },
  },
};
