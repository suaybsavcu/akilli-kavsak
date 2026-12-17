/** Türkçe sayı biçimi: 52,1 · 2.120 */
export const sayi = (n: number, basamak = 1) =>
  new Intl.NumberFormat("tr-TR", { maximumFractionDigits: basamak }).format(n);

/** AI'ın sabit ışığa göre yüzde farkı (eksi = azaldı). */
export const farkYuzdesi = (sabit: number, ai: number) => (sabit ? ((ai - sabit) / sabit) * 100 : 0);
