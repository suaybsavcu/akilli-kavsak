import { ORNEK_OZET } from "./ornekVeri";
import type { Ozet, VeriKaynagi } from "./tipler";

// API adresi repoda değil, frontend/.env.local içinde:
//   NEXT_PUBLIC_API_URL=http://localhost:8000/api
export const API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "");

const ZAMAN_ASIMI_MS = 4000;

export type OzetSonucu = {
  ozet: Ozet;
  kaynak: VeriKaynagi;
  /** Örnek veriye neden düşüldü: adres tanımlı değil mi, yoksa backend cevap vermedi mi. */
  neden?: "adres-yok" | "ulasilamadi" | "calisma-yok";
  /** Sonuç bir senaryo çalışmasından geldiyse onun numarası */
  calisma?: string;
};

const VARSAYILAN_AD = ORNEK_OZET.ad;

/**
 * Senaryo sayfasında başlatılan bir çalışmanın sonucu. Çalışma bulunamaz ya da bitmemişse
 * kavşağın kayıtlı özetine düşer ve bunu `neden` ile söyler.
 */
export async function calismaOzetiGetir(kavsakId: number, runId: string): Promise<OzetSonucu> {
  const { calismaGetir } = await import("./simulasyon");
  try {
    const calisma = await calismaGetir(runId);
    if (calisma?.durum === "bitti" && calisma.sonuc?.sabit && calisma.sonuc.ai && calisma.sonuc.fark_yuzde) {
      const ozet: Ozet = {
        kavsak_id: calisma.sonuc.kavsak_id ?? kavsakId,
        ad: calisma.sonuc.ad ?? VARSAYILAN_AD,
        senaryo: calisma.sonuc.senaryo ?? calisma.senaryo,
        sabit: calisma.sonuc.sabit,
        ai: calisma.sonuc.ai,
        fark_yuzde: calisma.sonuc.fark_yuzde,
      };
      return { ozet, kaynak: calisma.veri_kaynagi === "sahte" ? "deneme" : "api", calisma: runId };
    }
  } catch {
    /* backend'e ulaşılamadı: aşağıda kayıtlı özete düşülür */
  }
  const yedek = await ozetGetir(kavsakId);
  return { ...yedek, neden: yedek.neden ?? "calisma-yok" };
}

/**
 * Kavşağın sabit ışık / AI kıyasını getirir.
 * API adresi yoksa, backend kapalıysa ya da hata dönerse örnek veriye düşer;
 * böylece panel backend olmadan da açılır.
 */
export async function ozetGetir(kavsakId: number): Promise<OzetSonucu> {
  if (!API_URL) return { ozet: ORNEK_OZET, kaynak: "ornek", neden: "adres-yok" };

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
    return { ozet: ORNEK_OZET, kaynak: "ornek", neden: "ulasilamadi" };
  } finally {
    clearTimeout(sayac);
  }
}
