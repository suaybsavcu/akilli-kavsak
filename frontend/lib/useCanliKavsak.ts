"use client";

import { useEffect, useState } from "react";
import { type CanliMesaj, type Faz, mesajMi, ornekAkis, wsAdresi } from "./canli";

/** canli: backend'den geliyor · baglaniyor: ilk bağlantı · ornek: backend yok, örnek akış oynuyor */
export type BaglantiDurumu = "baglaniyor" | "canli" | "ornek";

const ORNEK_ARALIK_MS = 2000;   // örnek akışta 10 sn'lik bir adım 2 sn'de oynatılır
const YENIDEN_DENE_MS = 5000;

export function useCanliKavsak(kavsakId: number) {
  const adres = wsAdresi(kavsakId);
  // sonYesil: sarı yanarken hangi yönün yeşilden çıktığını bilmek için
  const [veri, setVeri] = useState<{ mesaj: CanliMesaj | null; sonYesil: Faz | null }>({ mesaj: null, sonYesil: null });
  const [durum, setDurum] = useState<BaglantiDurumu>(adres ? "baglaniyor" : "ornek");
  /** Backend tanımlıyken bağlantı koptuysa: bir sonraki denemeye kalan saniye */
  const [sonrakiDeneme, setSonrakiDeneme] = useState<number | null>(null);

  useEffect(() => {
    let kapandi = false;
    let ws: WebSocket | null = null;
    let ornekSayac: ReturnType<typeof setInterval> | null = null;
    let denemeSayac: ReturnType<typeof setTimeout> | null = null;
    let geriSayim: ReturnType<typeof setInterval> | null = null;

    const yaz = (m: CanliMesaj) => {
      const yesil = m.aktif_faz === "kuzey_guney_yesil" || m.aktif_faz === "dogu_bati_yesil";
      setVeri((o) => ({ mesaj: m, sonYesil: yesil ? m.aktif_faz : o.sonYesil }));
    };

    const ornegiBaslat = () => {
      if (ornekSayac) return;
      const akis = ornekAkis();
      setDurum("ornek");
      yaz(akis.next().value);
      ornekSayac = setInterval(() => yaz(akis.next().value), ORNEK_ARALIK_MS);
    };
    const ornegiDurdur = () => {
      if (ornekSayac) clearInterval(ornekSayac);
      ornekSayac = null;
    };

    const baglan = () => {
      if (kapandi || !adres) return;
      setSonrakiDeneme(null);
      ws = new WebSocket(adres);
      ws.onopen = () => {
        ornegiDurdur();
        setDurum("canli");
      };
      ws.onmessage = (olay) => {
        try {
          const veri = JSON.parse(String(olay.data));
          if (mesajMi(veri)) yaz(veri);
        } catch {
          /* bozuk mesaj: yok say */
        }
      };
      ws.onclose = () => {
        if (kapandi) return;
        ornegiBaslat();
        let kalan = YENIDEN_DENE_MS / 1000;
        setSonrakiDeneme(kalan);
        geriSayim = setInterval(() => setSonrakiDeneme(--kalan > 0 ? kalan : 0), 1000);
        denemeSayac = setTimeout(() => {
          if (geriSayim) clearInterval(geriSayim);
          baglan();
        }, YENIDEN_DENE_MS);
      };
    };

    // İlk adım bir sonraki turda: efektin içinde doğrudan state değiştirmemek için
    const ilk = setTimeout(() => (adres ? baglan() : ornegiBaslat()), 0);

    return () => {
      kapandi = true;
      clearTimeout(ilk);
      ws?.close();
      ornegiDurdur();
      if (denemeSayac) clearTimeout(denemeSayac);
      if (geriSayim) clearInterval(geriSayim);
    };
  }, [adres]);

  return { mesaj: veri.mesaj, sonYesil: veri.sonYesil, durum, backendTanimli: !!adres, sonrakiDeneme };
}
