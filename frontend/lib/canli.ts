// Canlı kavşak: WebSocket mesajı ve backend yokken oynatılan örnek akış.
// Sözleşme: docs/ekip/mimari.md, "WebSocket mesajı (her 10 sn)".

export type Faz = "kuzey_guney_yesil" | "dogu_bati_yesil" | "sari" | "kirmizi";
export type Kaynak = "ai" | "sabit_yedek";

export type SeritDurumu = { id: string; kuyruk_arac: number; bekleme_sn: number };

export type CanliMesaj = {
  zaman_sn: number;
  aktif_faz: Faz;
  kaynak: Kaynak;
  seritler: SeritDurumu[];
};

/** Prototip kavşağın giriş şeritleri (ai/data/sade.edg.xml): ana bulvar 2'şer, yan yollar 1'er şerit. */
export const SERITLER = ["bati_0", "bati_1", "dogu_0", "dogu_1", "kuzey_0", "guney_0"] as const;

export const SIMULASYON_SURESI_SN = 3600;
export const ADIM_SN = 10;

/** NEXT_PUBLIC_API_URL'den WebSocket adresi: http://x/api -> ws://x/api/ws/kavsaklar/1 */
export function wsAdresi(kavsakId: number): string | null {
  const api = process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "");
  if (!api) return null;
  return `${api.replace(/^http/, "ws")}/ws/kavsaklar/${kavsakId}`;
}

/** Gelen mesajın sözleşmeye uyup uymadığını kabaca denetler; uymayanı panel göstermez. */
export function mesajMi(v: unknown): v is CanliMesaj {
  const m = v as CanliMesaj;
  return (
    !!m &&
    typeof m.zaman_sn === "number" &&
    ["kuzey_guney_yesil", "dogu_bati_yesil", "sari", "kirmizi"].includes(m.aktif_faz) &&
    ["ai", "sabit_yedek"].includes(m.kaynak) &&
    Array.isArray(m.seritler)
  );
}

/* ---------- örnek akış ----------
   Backend'in canlı ucu hazır olana kadar sayfa boş kalmasın diye basit bir kuyruk modeli.
   Gerçek simülasyon DEĞİLDİR; sayfada "örnek akış" diye yazar.
   Gelişler: ana bulvarda şerit başına ~420 araç/sa, yan yollarda ~280 araç/sa (toplam ~2240).
   Yeşilde şerit başına 10 sn'de en çok 5 araç geçer. 600–700. saniyeler arası fail-safe denemesi:
   kaynak "sabit_yedek" olur ve ışıklar sabit sırayla döner. */

const GELIS: Record<string, number> = { bati_0: 1.17, bati_1: 1.17, dogu_0: 1.17, dogu_1: 1.17, kuzey_0: 0.78, guney_0: 0.78 };
const YON: Record<string, "db" | "kg"> = { bati_0: "db", bati_1: "db", dogu_0: "db", dogu_1: "db", kuzey_0: "kg", guney_0: "kg" };

function rastgele(tohum: number) {
  let s = tohum >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 2 ** 32;
  };
}

export function* ornekAkis(): Generator<CanliMesaj> {
  for (;;) {
    const r = rastgele(42);
    const kuyruk: Record<string, number> = Object.fromEntries(SERITLER.map((s) => [s, Math.round(r() * 4)]));
    const bekleme: Record<string, number> = Object.fromEntries(SERITLER.map((s) => [s, 0]));
    let yesil: "db" | "kg" = "db";
    let yesilSuresi = 0;
    let sariBekliyor = false;

    for (let t = ADIM_SN; t <= SIMULASYON_SURESI_SN; t += ADIM_SN) {
      const yedek = t > 600 && t <= 700;
      let faz: Faz;

      if (sariBekliyor) {
        faz = "sari";
        sariBekliyor = false;
        yesil = yesil === "db" ? "kg" : "db";
        yesilSuresi = 0;
      } else {
        const toplam = (y: "db" | "kg") => SERITLER.filter((s) => YON[s] === y).reduce((a, s) => a + kuyruk[s], 0);
        const digeri = yesil === "db" ? "kg" : "db";
        // AI: diğer yönün kuyruğu belirgin biçimde uzunsa değiştir. Yedek program: 30 sn'de bir değiştir.
        const degistir = yesilSuresi >= 20 && (yedek ? yesilSuresi >= 30 : toplam(digeri) > toplam(yesil) * 1.4 + 3);
        if (degistir) {
          sariBekliyor = true;
        }
        faz = yesil === "db" ? "dogu_bati_yesil" : "kuzey_guney_yesil";
        yesilSuresi += ADIM_SN;
      }

      for (const s of SERITLER) {
        const gelen = Math.floor(GELIS[s] + r() * 1.2);
        const gecen = faz !== "sari" && YON[s] === yesil ? Math.min(kuyruk[s], 5) : 0;
        kuyruk[s] = Math.max(0, kuyruk[s] + gelen - gecen);
        bekleme[s] = kuyruk[s] === 0 ? 0 : YON[s] === yesil && faz !== "sari" ? Math.max(0, bekleme[s] - 8) : bekleme[s] + ADIM_SN * Math.min(kuyruk[s], 3) / 3;
      }

      yield {
        zaman_sn: t,
        aktif_faz: faz,
        kaynak: yedek ? "sabit_yedek" : "ai",
        seritler: SERITLER.map((id) => ({ id, kuyruk_arac: kuyruk[id], bekleme_sn: Math.round(bekleme[id] * 10) / 10 })),
      };
    }
  }
}
