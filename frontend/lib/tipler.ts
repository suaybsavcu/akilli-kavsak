// Backend'in /api/kavsaklar/{id}/ozet cevabı (docs/ekip/mimari.md, API sözleşmesi v0)

export type Olculer = {
  ort_bekleme_sn: number;
  ort_yolculuk_sn: number;
  gecen_arac: number;
};

export type Ozet = {
  kavsak_id: number;
  ad: string;
  senaryo: string;
  sabit: Olculer;
  ai: Olculer;
  fark_yuzde: { bekleme: number; yolculuk: number };
};

/** Verinin nereden geldiği: gerçek API mi, yoksa backend kapalıyken kullanılan örnek mi. */
export type VeriKaynagi = "api" | "ornek";
