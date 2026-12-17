// Senaryo adları mimari.md'deki sözleşmeden.
export const SENARYOLAR = ["varsayilan", "sabah_pik", "aksam_pik", "gece"] as const;
export type Senaryo = (typeof SENARYOLAR)[number];

export const SENARYO_ADI: Record<string, string> = {
  varsayilan: "Varsayılan",
  sabah_pik: "Sabah pik",
  aksam_pik: "Akşam pik",
  gece: "Gece",
};
