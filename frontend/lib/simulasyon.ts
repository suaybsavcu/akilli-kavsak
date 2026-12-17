import { API_URL } from "./api";
import type { Ozet } from "./tipler";
import type { Senaryo } from "./senaryolar";

// POST /api/simulasyonlar ve GET /api/simulasyonlar/{run_id} (docs/ekip/mimari.md).
// API anahtarı yalnızca kullanıcının formda yazdığı değerdir; panelde saklanmaz, koda gömülmez.

export type CalismaDurumu = "bekliyor" | "calisiyor" | "bitti" | "hata";

export type Calisma = {
  run_id: string;
  senaryo: Senaryo;
  durum: CalismaDurumu;
  olusturma_zamani?: string;
  baslama_zamani?: string | null;
  bitis_zamani?: string | null;
  veri_kaynagi?: "ai" | "sahte";
  sonuc?: Partial<Ozet> | null;
  hata?: string | null;
};

export type BaslatmaHatasi =
  | { tur: "adres-yok" }
  | { tur: "anahtar" }
  | { tur: "sinir"; bekle: number }
  | { tur: "dolu"; bekle: number }
  | { tur: "gecersiz" }
  | { tur: "ulasilamadi" };

export const RUN_ID_DESENI = /^[0-9a-f]{32}$/;

export async function simulasyonBaslat(
  senaryo: Senaryo,
  anahtar: string,
): Promise<{ run_id: string } | { hata: BaslatmaHatasi }> {
  if (!API_URL) return { hata: { tur: "adres-yok" } };
  let cevap: Response;
  try {
    cevap = await fetch(`${API_URL}/simulasyonlar`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-API-Key": anahtar },
      body: JSON.stringify({ senaryo }),
      cache: "no-store",
    });
  } catch {
    return { hata: { tur: "ulasilamadi" } };
  }
  const bekle = Number(cevap.headers.get("Retry-After")) || 30;
  if (cevap.status === 202) {
    const govde = await cevap.json();
    if (typeof govde?.run_id === "string" && RUN_ID_DESENI.test(govde.run_id)) return { run_id: govde.run_id };
    return { hata: { tur: "ulasilamadi" } };
  }
  if (cevap.status === 401) return { hata: { tur: "anahtar" } };
  if (cevap.status === 429) return { hata: { tur: "sinir", bekle } };
  if (cevap.status === 503) return { hata: { tur: "dolu", bekle } };
  if (cevap.status === 422) return { hata: { tur: "gecersiz" } };
  return { hata: { tur: "ulasilamadi" } };
}

/** Çalışmanın durumu. Bulunamazsa null; backend'e ulaşılamazsa hata fırlatır. */
export async function calismaGetir(runId: string): Promise<Calisma | null> {
  if (!API_URL || !RUN_ID_DESENI.test(runId)) return null;
  const cevap = await fetch(`${API_URL}/simulasyonlar/${runId}`, { cache: "no-store" });
  if (cevap.status === 404) return null;
  if (!cevap.ok) throw new Error(`HTTP ${cevap.status}`);
  return (await cevap.json()) as Calisma;
}
