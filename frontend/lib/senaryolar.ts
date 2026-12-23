// Senaryo adları mimari.md'deki sözleşmeden.
export const SENARYOLAR = ["varsayilan", "sabah_pik", "aksam_pik", "gece"] as const;
export type Senaryo = (typeof SENARYOLAR)[number];

/** Adres çubuğundan gelen değer; bilinmeyen bir ad varsayılan senaryoya düşer. */
export function senaryoOku(deger: string | null): Senaryo {
  return SENARYOLAR.find((s) => s === deger) ?? "varsayilan";
}
