"use client";

import { useRouter } from "next/navigation";
import { type FormEvent, useEffect, useRef, useState } from "react";
import { API_URL } from "@/lib/api";
import { useDil } from "@/lib/dil";
import type { Metinler } from "@/lib/metinler";
import { SENARYOLAR, type Senaryo } from "@/lib/senaryolar";
import { type BaslatmaHatasi, type CalismaDurumu, calismaGetir, simulasyonBaslat } from "@/lib/simulasyon";

const SORGU_MS = 2000;

type Asama =
  | { ad: "secim" }
  | { ad: "gonderiliyor" }
  | { ad: "izleniyor"; runId: string; durum: CalismaDurumu; baslangic: number; kopuk: boolean }
  | { ad: "hata"; mesaj: string; anahtarHatasi?: boolean };

function hataMetni(h: BaslatmaHatasi, m: Metinler): string {
  const t = m.senaryo.hata;
  switch (h.tur) {
    case "adres-yok":
      return t.adresYok;
    case "anahtar":
      return t.anahtar;
    case "sinir":
      return t.sinir(h.bekle);
    case "dolu":
      return t.dolu(h.bekle);
    case "gecersiz":
      return t.gecersiz;
    case "ulasilamadi":
      return t.ulasilamadi;
  }
}

export default function SenaryoSayfasi() {
  const router = useRouter();
  const { m } = useDil();
  const t = m.senaryo;
  // Metinler effect içinde de güncel kalsın diye ref'te (dil değişince izleme baştan başlamasın).
  const metinRef = useRef(t);
  useEffect(() => {
    metinRef.current = t;
  }, [t]);
  const [senaryo, setSenaryo] = useState<Senaryo>("sabah_pik");
  const [anahtar, setAnahtar] = useState("");
  const [asama, setAsama] = useState<Asama>({ ad: "secim" });
  const [simdi, setSimdi] = useState(0);
  const anahtarKutusu = useRef<HTMLInputElement>(null);
  const backendVar = !!API_URL;

  const izlenenRun = asama.ad === "izleniyor" ? asama.runId : null;

  // Çalışmayı izle: 2 sn'de bir durumu sor; bitince kıyas sayfasına geç.
  useEffect(() => {
    if (!izlenenRun) return;
    let bitti = false;
    const sor = async () => {
      try {
        const c = await calismaGetir(izlenenRun);
        if (bitti) return;
        if (!c) {
          setAsama({ ad: "hata", mesaj: metinRef.current.calismaYok });
          return;
        }
        if (c.durum === "bitti") {
          bitti = true;
          router.push(`/kiyas?calisma=${izlenenRun}`);
          return;
        }
        if (c.durum === "hata") {
          setAsama({ ad: "hata", mesaj: c.hata || metinRef.current.calismaHata });
          return;
        }
        setAsama((a) => (a.ad === "izleniyor" ? { ...a, durum: c.durum, kopuk: false } : a));
      } catch {
        setAsama((a) => (a.ad === "izleniyor" ? { ...a, kopuk: true } : a));
      }
    };
    const sayac = setInterval(() => {
      setSimdi(Date.now());
      sor();
    }, SORGU_MS);
    return () => {
      bitti = true;
      clearInterval(sayac);
    };
  }, [izlenenRun, router]);

  const gonder = async (e: FormEvent) => {
    e.preventDefault();
    if (!anahtar.trim()) {
      anahtarKutusu.current?.focus();
      return;
    }
    setAsama({ ad: "gonderiliyor" });
    const sonuc = await simulasyonBaslat(senaryo, anahtar.trim());
    if ("hata" in sonuc) {
      setAsama({ ad: "hata", mesaj: hataMetni(sonuc.hata, m), anahtarHatasi: sonuc.hata.tur === "anahtar" });
      if (sonuc.hata.tur === "anahtar") anahtarKutusu.current?.focus();
      return;
    }
    const t = Date.now();
    setSimdi(t);
    setAsama({ ad: "izleniyor", runId: sonuc.run_id, durum: "bekliyor", baslangic: t, kopuk: false });
  };

  const mesgul = asama.ad === "gonderiliyor" || asama.ad === "izleniyor";
  const gecen = asama.ad === "izleniyor" ? Math.max(0, Math.round((simdi - asama.baslangic) / 1000)) : 0;

  return (
    <>
      <p className="ust-bilgi">{m.ortak.kavsakAdi}</p>
      <h1>{t.baslik}</h1>
      <p className="giris">{t.giris}</p>

      {!backendVar && (
        <div className="not" role="status">
          <p>{t.bagliDegil}</p>
        </div>
      )}

      <form className="senaryo-form" onSubmit={gonder}>
        <fieldset disabled={mesgul}>
          <legend>{t.secim}</legend>
          <div className="senaryo-secenekleri">
            {SENARYOLAR.map((s) => (
              <label key={s} className="senaryo-secenek">
                <input type="radio" name="senaryo" value={s} checked={senaryo === s} onChange={() => setSenaryo(s)} />
                <span>
                  <b>{m.ortak.senaryo[s]}</b>
                  <small>{t.aciklama[s]}</small>
                </span>
              </label>
            ))}
          </div>

          <label className="alan" htmlFor="anahtar">
            <span>{t.anahtar}</span>
            <small>{t.anahtarAciklama}</small>
          </label>
          <input
            ref={anahtarKutusu}
            id="anahtar"
            className="metin-kutusu"
            type="password"
            autoComplete="off"
            spellCheck={false}
            value={anahtar}
            onChange={(e) => setAnahtar(e.target.value)}
            aria-invalid={asama.ad === "hata" && asama.anahtarHatasi ? true : undefined}
          />

          <div className="form-alt">
            <button type="submit" className="ana-buton" disabled={!backendVar}>
              {asama.ad === "gonderiliyor" ? t.baslatiliyor : t.baslat}
            </button>
          </div>
        </fieldset>
      </form>

      <div aria-live="polite">
        {asama.ad === "izleniyor" && (
          <div className="calisma-durumu">
            <p>
              <b>{m.ortak.senaryo[senaryo]}</b>
              {" · "}
              {t.durum[asama.durum]}
              {" · "}
              {gecen} {m.ortak.sn}
            </p>
            <div className="ilerleme" aria-hidden>
              <span />
            </div>
            <p className="soluk">
              {asama.kopuk ? t.kopuk : t.bekleNot}
            </p>
          </div>
        )}

        {asama.ad === "hata" && (
          <div className="hata-notu" role="alert">
            <p>{asama.mesaj}</p>
            <button type="button" className="ikincil-buton" onClick={() => setAsama({ ad: "secim" })}>
              {m.ortak.tamam}
            </button>
          </div>
        )}
      </div>
    </>
  );
}
