import type { Dil } from "./dil";

/** Dile göre sayı biçimi: tr 52,1 · 2.120 — en 52.1 · 2,120 */
export const sayi = (n: number, basamak = 1, dil: Dil = "tr") =>
  new Intl.NumberFormat(dil === "en" ? "en-US" : "tr-TR", { maximumFractionDigits: basamak }).format(n);

/** Yüzde: tr %56,8 — en 56.8% */
export const yuzde = (n: number, dil: Dil = "tr") => (dil === "en" ? `${sayi(n, 1, dil)}%` : `%${sayi(n, 1, dil)}`);

/** AI'ın sabit ışığa göre yüzde farkı (eksi = azaldı). */
export const farkYuzdesi = (sabit: number, ai: number) => (sabit ? ((ai - sabit) / sabit) * 100 : 0);
