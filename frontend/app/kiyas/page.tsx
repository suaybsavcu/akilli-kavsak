"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import KucukGrafik from "@/components/KucukGrafik";
import { calismaOzetiGetir, ozetGetir, type OzetSonucu } from "@/lib/api";
import { farkYuzdesi, sayi, yuzde } from "@/lib/bicim";
import { type Dil, useDil } from "@/lib/dil";
import { METINLER, type Metinler } from "@/lib/metinler";
import { SENARYOLAR, type Senaryo, senaryoOku } from "@/lib/senaryolar";
import type { Ozet } from "@/lib/tipler";

type Satir = { ad: string; kisaAd: string; birim: string; basamak: number; sabit: number; ai: number; azIyi: boolean; fark?: number };

export default function KiyasSayfasi() {
  const { m } = useDil();
  const k = m.kiyas;
  return (
    <>
      <p className="ust-bilgi">{k.ustBilgi}</p>
      <h1>{k.baslik}</h1>
      <p className="giris">{k.giris}</p>

      <Suspense fallback={<Yukleniyor metin={k.yukleniyor} />}>
        <Icerik />
      </Suspense>

      <section className="yontem" aria-labelledby="yontem-baslik">
        <h2 id="yontem-baslik">{k.yontemBaslik}</h2>
        <ul>
          <li>
            {k.yontemSumoOnce}
            <a href="https://eclipse.dev/sumo/">SUMO</a>
            {k.yontemSumoSonra}
          </li>
          {k.yontem.map((satir) => (
            <li key={satir}>{satir}</li>
          ))}
        </ul>
      </section>
    </>
  );
}

/**
 * Hangi sonucun gösterileceği adresten okunur:
 *   ?senaryo=gece      o senaryonun kayıtlı sonucu
 *   ?calisma=<run_id>  senaryo sayfasında başlatılan çalışmanın sonucu
 */
function Icerik() {
  const { m } = useDil();
  const k = m.kiyas;
  const adres = useSearchParams();
  const calisma = adres.get("calisma");
  const senaryo = senaryoOku(adres.get("senaryo"));
  const [deneme, setDeneme] = useState(0);
  const [yuklenen, setYuklenen] = useState<{ istek: string; senaryo: Senaryo; sonuc: OzetSonucu } | null>(null);

  const istek = `${calisma ?? ""}|${senaryo}|${deneme}`;
  useEffect(() => {
    let iptal = false;
    (calisma ? calismaOzetiGetir(1, calisma) : ozetGetir(1, senaryo)).then((sonuc) => {
      if (!iptal) setYuklenen({ istek, senaryo, sonuc });
    });
    return () => {
      iptal = true;
    };
  }, [calisma, senaryo, istek]);

  // Yeni sonuç gelene kadar eskisi soluk kalır; sayfa zıplamasın.
  const bekliyor = yuklenen?.istek !== istek;
  const secili = calisma ? yuklenen?.sonuc.ozet?.senaryo : senaryo;

  return (
    <>
      <div className="senaryo-secici" role="group" aria-label={k.senaryoSec}>
        {SENARYOLAR.map((s) => (
          <button
            key={s}
            type="button"
            aria-pressed={s === secili}
            onClick={() => window.history.replaceState(null, "", `/kiyas?senaryo=${s}`)}
          >
            {m.ortak.senaryo[s]}
          </button>
        ))}
      </div>
      {!yuklenen ? (
        <Yukleniyor metin={k.yukleniyor} />
      ) : (
        <div className="sonuc-alani" aria-busy={bekliyor}>
          <Sonuc
            sonuc={yuklenen.sonuc}
            senaryoAdi={m.ortak.senaryo[yuklenen.senaryo]}
            deneniyor={bekliyor}
            tekrarDene={() => setDeneme((n) => n + 1)}
          />
        </div>
      )}
    </>
  );
}

/** Backend'den gelen kavşak adı Türkçe; İngilizcede bilinen adın çevirisi gösterilir. */
function kavsakAdi(ad: string, dil: Dil, m: Metinler) {
  return dil === "en" && ad === METINLER.tr.ortak.kavsakAdi ? m.ortak.kavsakAdi : ad;
}

type SonucProps = { sonuc: OzetSonucu; senaryoAdi: string; deneniyor: boolean; tekrarDene: () => void };

function Sonuc({ sonuc, senaryoAdi, deneniyor, tekrarDene }: SonucProps) {
  const { dil, m } = useDil();
  const k = m.kiyas;
  const o = m.ortak;
  const { ozet, kaynak, neden, calisma } = sonuc;

  return (
    <>
      {ozet && (
        <dl className="kunye">
          <div><dt>{k.kunyeKavsak}</dt><dd>{kavsakAdi(ozet.ad, dil, m)}</dd></div>
          <div><dt>{k.kunyeSenaryo}</dt><dd>{o.senaryo[ozet.senaryo] ?? ozet.senaryo}</dd></div>
          <div><dt>{k.kunyeVeri}</dt><dd>{calisma ? k.veriCalisma(calisma.slice(0, 8)) : kaynak === "api" ? k.veriApi : k.veriKayitli}</dd></div>
        </dl>
      )}

      {kaynak === "deneme" && (
        <div className="not" role="status"><p>{k.notDeneme}</p></div>
      )}

      {neden === "calisma-yok" && kaynak !== "ornek" && (
        <div className="not" role="status"><p>{k.notCalismaYok} {ozet && k.notCalismaKayitli}</p></div>
      )}

      {kaynak === "ornek" && (
        <div className="not" role="status">
          <p>
            {neden === "adres-yok" ? k.notAdresYok : k.notUlasilamadi} {ozet && k.notKayitli}
          </p>
          {neden === "ulasilamadi" && (
            <button type="button" className="ikincil-buton" onClick={tekrarDene} disabled={deneniyor}>
              {deneniyor ? o.deneniyor : o.tekrarDene}
            </button>
          )}
        </div>
      )}

      {ozet ? (
        <Olcumler ozet={ozet} />
      ) : (
        <p className="sonuc-yok" role="status">
          {k.sonucYok(senaryoAdi)} <Link href="/senaryo">{k.senaryoCalistir}</Link>
        </p>
      )}
    </>
  );
}

function Olcumler({ ozet }: { ozet: Ozet }) {
  const { dil, m } = useDil();
  const k = m.kiyas;
  const o = m.ortak;
  const satirlar: Satir[] = [
    { ad: k.bekleme, kisaAd: k.beklemeKisa, birim: o.sn, basamak: 1, sabit: ozet.sabit.ort_bekleme_sn, ai: ozet.ai.ort_bekleme_sn, azIyi: true, fark: ozet.fark_yuzde.bekleme },
    { ad: k.yolculuk, kisaAd: k.yolculukKisa, birim: o.sn, basamak: 1, sabit: ozet.sabit.ort_yolculuk_sn, ai: ozet.ai.ort_yolculuk_sn, azIyi: true, fark: ozet.fark_yuzde.yolculuk },
    { ad: k.gecen, kisaAd: k.gecenKisa, birim: o.arac, basamak: 0, sabit: ozet.sabit.gecen_arac, ai: ozet.ai.gecen_arac, azIyi: false },
  ];
  const s = (n: number, b: number) => sayi(n, b, dil);

  return (
    <>
      <div className="tablo-sarmal">
        <table className="sonuc">
          <caption>{k.tabloBaslik}</caption>
          <thead>
            <tr>
              <th scope="col">{k.olcu}</th>
              <th scope="col"><span className="uzun">{o.sabitIsik}</span><span className="kisa">{o.sabitKisa}</span></th>
              <th scope="col">{o.maxPressure}</th>
              <th scope="col">{k.fark}</th>
            </tr>
          </thead>
          <tbody>
            {satirlar.map((r) => (
              <tr key={r.ad}>
                <th scope="row"><span className="uzun">{r.ad}</span><span className="kisa">{r.kisaAd}</span></th>
                <td>{s(r.sabit, r.basamak)} {r.birim}</td>
                <td className="ai">{s(r.ai, r.basamak)} {r.birim}</td>
                <td><Fark satir={r} dil={dil} m={m} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="dipnot">{k.dipnot}</p>

      <section className="sekil" aria-labelledby="sekil-baslik">
        <div className="sekil-ust">
          <h2 id="sekil-baslik">{k.grafik}</h2>
          <ul className="lejant">
            <li><i style={{ background: "var(--seri-sabit)" }} aria-hidden />{o.sabitIsik}</li>
            <li><i style={{ background: "var(--seri-ai)" }} aria-hidden />{o.maxPressure}</li>
          </ul>
        </div>
        <div className="paneller">
          {satirlar.map((r) => (
            <KucukGrafik
              key={r.ad}
              baslik={r.kisaAd}
              birim={r.birim}
              seriler={[
                { ad: o.sabitIsik, kisa: o.sabitKisa, deger: r.sabit, metin: s(r.sabit, r.basamak), renk: "var(--seri-sabit)" },
                { ad: o.maxPressure, kisa: o.maxPressure, deger: r.ai, metin: s(r.ai, r.basamak), renk: "var(--seri-ai)" },
              ]}
            />
          ))}
        </div>
      </section>
    </>
  );
}

function Fark({ satir, dil, m }: { satir: Satir; dil: Dil; m: Metinler }) {
  const y = satir.fark ?? farkYuzdesi(satir.sabit, satir.ai);
  const iyi = satir.azIyi ? y < 0 : y > 0;
  const sinif = y === 0 ? undefined : iyi ? "fark-iyi" : "fark-kotu";
  if (!satir.azIyi) {
    const adet = satir.ai - satir.sabit;
    return (
      <span className={sinif}>
        {adet >= 0 ? "+" : "−"}{sayi(Math.abs(adet), 0, dil)} {satir.birim} ({yuzde(Math.abs(y), dil)})
      </span>
    );
  }
  return <span className={sinif}>{yuzde(Math.abs(y), dil)} {y <= 0 ? m.kiyas.dahaAz : m.kiyas.dahaFazla}</span>;
}

function Yukleniyor({ metin }: { metin: string }) {
  return (
    <div role="status" aria-live="polite" style={{ marginBottom: 48 }}>
      <span className="ekran-okuyucu">{metin}</span>
      <div className="iskelet" style={{ height: 18, width: "40%", marginBottom: 28 }} />
      {[0, 1, 2, 3].map((i) => (
        <div key={i} className="iskelet" style={{ height: 22, margin: "14px 0" }} />
      ))}
    </div>
  );
}
