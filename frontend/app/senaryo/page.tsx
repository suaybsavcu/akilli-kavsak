"use client";

import { useRouter } from "next/navigation";
import { type FormEvent, useEffect, useRef, useState } from "react";
import { API_URL } from "@/lib/api";
import { SENARYO_ADI, SENARYOLAR, type Senaryo } from "@/lib/senaryolar";
import { type BaslatmaHatasi, type CalismaDurumu, calismaGetir, simulasyonBaslat } from "@/lib/simulasyon";

const ACIKLAMA: Record<Senaryo, string> = {
  varsayilan: "Gün içi ortalama trafik.",
  sabah_pik: "İşe gidiş saatleri.",
  aksam_pik: "İşten dönüş saatleri.",
  gece: "Az trafik.",
};

const SORGU_MS = 2000;

type Asama =
  | { ad: "secim" }
  | { ad: "gonderiliyor" }
  | { ad: "izleniyor"; runId: string; durum: CalismaDurumu; baslangic: number; kopuk: boolean }
  | { ad: "hata"; mesaj: string; runId?: string };

function hataMetni(h: BaslatmaHatasi): string {
  switch (h.tur) {
    case "adres-yok":
      return "Panel backend'e bağlı değil; simülasyon başlatılamaz.";
    case "anahtar":
      return "API anahtarı yanlış ya da eksik.";
    case "sinir":
      return `Çok fazla istek gönderildi. ${h.bekle} saniye sonra yeniden deneyin.`;
    case "dolu":
      return `Şu an başka simülasyonlar çalışıyor. ${h.bekle} saniye sonra yeniden deneyin.`;
    case "gecersiz":
      return "Backend bu senaryoyu kabul etmedi.";
    case "ulasilamadi":
      return "Backend'e ulaşılamadı.";
  }
}

const DURUM_ADI: Record<CalismaDurumu, string> = {
  bekliyor: "Sırada bekliyor",
  calisiyor: "Çalışıyor",
  bitti: "Bitti",
  hata: "Hata",
};

export default function SenaryoSayfasi() {
  const router = useRouter();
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
          setAsama({ ad: "hata", mesaj: "Çalışma backend'de bulunamadı (backend yeniden başlamış olabilir)." });
          return;
        }
        if (c.durum === "bitti") {
          bitti = true;
          router.push(`/kiyas?calisma=${izlenenRun}`);
          return;
        }
        if (c.durum === "hata") {
          setAsama({ ad: "hata", mesaj: c.hata || "Simülasyon hatayla bitti.", runId: izlenenRun });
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
      setAsama({ ad: "hata", mesaj: hataMetni(sonuc.hata) });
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
      <p className="ust-bilgi">Diyarbakır - prototip kavşak</p>
      <h1>Senaryo çalıştır</h1>
      <p className="giris">
        Bir trafik senaryosu seçin. Simülasyon sabit süreli ışıkla ve yapay zekâyla ayrı ayrı çalışır; bitince sonuç
        kıyas sayfasında açılır.
      </p>

      {!backendVar && (
        <div className="not" role="status">
          <p>Panel henüz backend&apos;e bağlı değil. Senaryo seçebilirsiniz, ama başlatmak için backend gerekir.</p>
        </div>
      )}

      <form className="senaryo-form" onSubmit={gonder}>
        <fieldset disabled={mesgul}>
          <legend>Senaryo</legend>
          <div className="senaryo-secenekleri">
            {SENARYOLAR.map((s) => (
              <label key={s} className="senaryo-secenek">
                <input type="radio" name="senaryo" value={s} checked={senaryo === s} onChange={() => setSenaryo(s)} />
                <span>
                  <b>{SENARYO_ADI[s]}</b>
                  <small>{ACIKLAMA[s]}</small>
                </span>
              </label>
            ))}
          </div>

          <label className="alan" htmlFor="anahtar">
            <span>API anahtarı</span>
            <small>Simülasyon başlatmak yetki ister. Anahtar yalnızca bu istekte kullanılır, kaydedilmez.</small>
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
            aria-invalid={asama.ad === "hata" && asama.mesaj.startsWith("API anahtarı") ? true : undefined}
          />

          <div className="form-alt">
            <button type="submit" className="ana-buton" disabled={!backendVar}>
              {asama.ad === "gonderiliyor" ? "Başlatılıyor…" : "Simülasyonu başlat"}
            </button>
          </div>
        </fieldset>
      </form>

      <div aria-live="polite">
        {asama.ad === "izleniyor" && (
          <div className="calisma-durumu">
            <p>
              <b>{SENARYO_ADI[senaryo]}</b>
              {" · "}
              {DURUM_ADI[asama.durum]}
              {" · "}
              {gecen} sn
            </p>
            <div className="ilerleme" aria-hidden>
              <span />
            </div>
            <p className="soluk">
              {asama.kopuk
                ? "Backend'e şu an ulaşılamıyor; yeniden deneniyor."
                : "Bitince kıyas sayfası kendiliğinden açılacak. Bu birkaç dakika sürebilir."}
            </p>
          </div>
        )}

        {asama.ad === "hata" && (
          <div className="hata-notu" role="alert">
            <p>{asama.mesaj}</p>
            <button type="button" className="ikincil-buton" onClick={() => setAsama({ ad: "secim" })}>
              Tamam
            </button>
          </div>
        )}
      </div>
    </>
  );
}
