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
    ai: { ort_bekleme_sn: 23.9, ort_yolculuk_sn: 76.2, gecen_arac: 2189 },
    fark_yuzde: { bekleme: -69.1, yolculuk: -43.9 },
  },
  sabah_pik: {
    ...ortak,
    senaryo: "sabah_pik",
    sabit: { ort_bekleme_sn: 160.7, ort_yolculuk_sn: 224.7, gecen_arac: 2407 },
    ai: { ort_bekleme_sn: 72.5, ort_yolculuk_sn: 142.0, gecen_arac: 2497 },
    fark_yuzde: { bekleme: -54.9, yolculuk: -36.8 },
  },
  aksam_pik: {
    ...ortak,
    senaryo: "aksam_pik",
    sabit: { ort_bekleme_sn: 174.9, ort_yolculuk_sn: 238.1, gecen_arac: 2379 },
    ai: { ort_bekleme_sn: 94.4, ort_yolculuk_sn: 170.0, gecen_arac: 2467 },
    fark_yuzde: { bekleme: -46.0, yolculuk: -28.6 },
  },
  gece: {
    ...ortak,
    senaryo: "gece",
    sabit: { ort_bekleme_sn: 14.1, ort_yolculuk_sn: 57.0, gecen_arac: 614 },
    ai: { ort_bekleme_sn: 12.7, ort_yolculuk_sn: 55.3, gecen_arac: 612 },
    fark_yuzde: { bekleme: -9.9, yolculuk: -3.1 },
  },
};
