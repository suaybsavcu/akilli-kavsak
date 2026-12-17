import type { Ozet } from "./tipler";

// Backend hazır olana ya da kapalıyken kullanılan örnek (mock) veri.
// Değerler ai/results/ozet_varsayilan.json ile aynı.
export const ORNEK_OZET: Ozet = {
  kavsak_id: 1,
  ad: "Diyarbakır - prototip kavşak",
  senaryo: "varsayilan",
  sabit: { ort_bekleme_sn: 52.1, ort_yolculuk_sn: 106.6, gecen_arac: 2120 },
  ai: { ort_bekleme_sn: 22.5, ort_yolculuk_sn: 74.8, gecen_arac: 2189 },
  fark_yuzde: { bekleme: -56.8, yolculuk: -29.8 },
};
