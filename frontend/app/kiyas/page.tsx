"use client";

import { useEffect, useState } from "react";
import { Gosterge, SeritGrup, type Olcu } from "@/components/OlcuKarti";
import { ozetGetir } from "@/lib/api";
import { farkYuzdesi, sayi } from "@/lib/bicim";
import type { Ozet, VeriKaynagi } from "@/lib/tipler";

const SENARYO_ADI: Record<string, string> = {
  varsayilan: "Varsayılan",
  sabah_pik: "Sabah pik",
  aksam_pik: "Akşam pik",
  gece: "Gece",
};

export default function KiyasSayfasi() {
  const [veri, setVeri] = useState<{ ozet: Ozet; kaynak: VeriKaynagi } | null>(null);

  useEffect(() => {
    ozetGetir(1).then(setVeri);
  }, []);

  if (!veri) return <p className="yukleniyor etiket">Veri bekleniyor…</p>;

  const { ozet, kaynak } = veri;
  const olculer: Olcu[] = [
    { baslik: "Ortalama bekleme", birim: "sn", sabit: ozet.sabit.ort_bekleme_sn, ai: ozet.ai.ort_bekleme_sn, azIyi: true, farkYuzde: ozet.fark_yuzde.bekleme },
    { baslik: "Ortalama yolculuk", birim: "sn", sabit: ozet.sabit.ort_yolculuk_sn, ai: ozet.ai.ort_yolculuk_sn, azIyi: true, farkYuzde: ozet.fark_yuzde.yolculuk },
    { baslik: "Geçen araç", birim: "araç", sabit: ozet.sabit.gecen_arac, ai: ozet.ai.gecen_arac, azIyi: false },
  ];
  const bekleme = ozet.fark_yuzde.bekleme;

  return (
    <>
      <div className="ekran-ust">
        <span className="etiket">Kıyas · sabit ışık / yapay zekâ</span>
        <div className="sag">
          <span className="durum"><span className="etiket" style={{ letterSpacing: "inherit" }}>Senaryo</span>{SENARYO_ADI[ozet.senaryo] ?? ozet.senaryo}</span>
          {kaynak === "ornek" ? (
            <span className="durum ornek" role="status" title="Backend'e ulaşılamadı; simülasyonun kayıtlı bir sonucu gösteriliyor.">
              <i aria-hidden />Örnek veri
            </span>
          ) : (
            <span className="durum canli" role="status"><i aria-hidden />Canlı veri</span>
          )}
        </div>
      </div>

      <header className="manset">
        <h1>
          Kırmızıda bekleme <span>%{sayi(Math.abs(bekleme))}</span> {bekleme < 0 ? "kısaldı." : "uzadı."}
        </h1>
        <p>
          {ozet.ad}. Aynı trafikte ışığa sabit süre yerine yapay zekâ karar verince araçlar ortalama{" "}
          <b>{sayi(ozet.sabit.ort_bekleme_sn)} yerine {sayi(ozet.ai.ort_bekleme_sn)} saniye</b> bekledi.
          {kaynak === "ornek" && " Backend'e ulaşılamadığı için simülasyonun kayıtlı sonucu gösteriliyor."}
        </p>
      </header>

      <div className="gostergeler">
        {olculer.map((o) => (
          <Gosterge key={o.baslik} {...o} />
        ))}
      </div>

      <section className="bolum">
        <div className="bolum-ust">
          <h2 className="etiket" style={{ margin: 0 }}>Şerit karşılaştırması</h2>
          <ul className="lejant etiket" aria-label="Renkler">
            <li><i style={{ background: "var(--sabit)" }} />Sabit ışık</li>
            <li><i style={{ background: "var(--amber)" }} />Yapay zekâ</li>
          </ul>
        </div>
        <div className="bolum-govde">
          {olculer.map((o) => (
            <SeritGrup key={o.baslik} {...o} />
          ))}
        </div>
      </section>

      <section className="bolum">
        <div className="bolum-ust">
          <h2 className="etiket" style={{ margin: 0 }}>Veri</h2>
        </div>
        <div style={{ overflowX: "auto" }}>
          <table className="veri-tablo">
            <thead>
              <tr>
                <th>Ölçü</th>
                <th className="sayi-hucre">Sabit ışık</th>
                <th className="sayi-hucre">Yapay zekâ</th>
                <th className="sayi-hucre">Fark</th>
              </tr>
            </thead>
            <tbody>
              {olculer.map((o) => {
                const fark = o.farkYuzde ?? farkYuzdesi(o.sabit, o.ai);
                const b = o.birim === "araç" ? 0 : 1;
                return (
                  <tr key={o.baslik}>
                    <td>{o.baslik}</td>
                    <td className="sayi-hucre">{sayi(o.sabit, b)} {o.birim}</td>
                    <td className="sayi-hucre">{sayi(o.ai, b)} {o.birim}</td>
                    <td className="sayi-hucre">{fark > 0 ? "+" : "−"}%{sayi(Math.abs(fark))}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
