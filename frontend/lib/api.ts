import { ORNEK_OZET } from "./ornekVeri";
import type { Ozet, VeriKaynagi } from "./tipler";

// API adresi repoda değil, frontend/.env.local içinde:
//   NEXT_PUBLIC_API_URL=http://localhost:8000/api
const API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "");

const ZAMAN_ASIMI_MS = 4000;

/**
 * Kavşağın sabit ışık / AI kıyasını getirir.
 * API adresi yoksa, backend kapalıysa ya da hata dönerse örnek veriye düşer;
 * böylece panel backend olmadan da açılır.
 */
export async function ozetGetir(
  kavsakId: number,
): Promise<{ ozet: Ozet; kaynak: VeriKaynagi }> {
  if (!API_URL) return { ozet: ORNEK_OZET, kaynak: "ornek" };

  const iptal = new AbortController();
  const sayac = setTimeout(() => iptal.abort(), ZAMAN_ASIMI_MS);
  try {
    const cevap = await fetch(`${API_URL}/kavsaklar/${kavsakId}/ozet`, {
      signal: iptal.signal,
      cache: "no-store",
    });
    if (!cevap.ok) throw new Error(`HTTP ${cevap.status}`);
    const ozet = (await cevap.json()) as Ozet;
    return { ozet, kaynak: "api" };
  } catch {
    return { ozet: ORNEK_OZET, kaynak: "ornek" };
  } finally {
    clearTimeout(sayac);
  }
}
