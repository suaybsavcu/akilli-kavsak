"use client";

import { useEffect, useState } from "react";
import OlcuKarti from "@/components/OlcuKarti";
import { ozetGetir } from "@/lib/api";
import { farkYuzdesi, sayi } from "@/lib/bicim";
import type { Ozet, VeriKaynagi } from "@/lib/tipler";

const SENARYO_ADI: Record<string, string> = {
  varsayilan: "Varsayılan senaryo",
  sabah_pik: "Sabah pik",
  aksam_pik: "Akşam pik",
  gece: "Gece",
};

export default function KiyasSayfasi() {
  const [veri, setVeri] = useState<{ ozet: Ozet; kaynak: VeriKaynagi } | null>(null);

  useEffect(() => {
    ozetGetir(1).then(setVeri);
  }, []);

  if (!veri) return <p className="yukleniyor">Kıyas yükleniyor…</p>;

  const { ozet, kaynak } = veri;
  const olculer = [
    { baslik: "Ortalama bekleme", birim: "sn", sabit: ozet.sabit.ort_bekleme_sn, ai: ozet.ai.ort_bekleme_sn, azIyi: true, farkYuzde: ozet.fark_yuzde.bekleme },
    { baslik: "Ortalama yolculuk", birim: "sn", sabit: ozet.sabit.ort_yolculuk_sn, ai: ozet.ai.ort_yolculuk_sn, azIyi: true, farkYuzde: ozet.fark_yuzde.yolculuk },
    { baslik: "Geçen araç", birim: "araç", sabit: ozet.sabit.gecen_arac, ai: ozet.ai.gecen_arac, azIyi: false },
  ];
  const bekleme = ozet.fark_yuzde.bekleme;
  const azaldi = bekleme < 0;

  return (
    <>
      {kaynak === "ornek" && (
        <p role="status" className="durum-bandi">
          Örnek veri: backend&apos;e ulaşılamadı, simülasyonun kayıtlı bir sonucu gösteriliyor.
        </p>
      )}

      <header className="baslik-blok">
        <p className="ust-yazi">
          {ozet.ad.replace(" - ", " · ")} · {SENARYO_ADI[ozet.senaryo] ?? ozet.senaryo}
        </p>
        <h1>
          Bekleme <em>%{sayi(Math.abs(bekleme))}</em> {azaldi ? "azaldı." : "arttı."}
        </h1>
        <p>
          Aynı kavşak, aynı trafik. Işığa sabit süre yerine yapay zekâ karar verince araçlar kırmızıda
          ortalama <b>{sayi(ozet.sabit.ort_bekleme_sn)} yerine {sayi(ozet.ai.ort_bekleme_sn)} saniye</b> bekledi.
        </p>
      </header>

      <ul className="lejant" aria-label="Renkler">
        <li><i style={{ background: "var(--seri-sabit)" }} />Sabit ışık</li>
        <li><i style={{ background: "var(--seri-ai)" }} />Yapay zekâ</li>
      </ul>

      <div className="olculer">
        {olculer.map((o) => (
          <OlcuKarti key={o.baslik} {...o} />
        ))}
      </div>

      <details className="tablo-kutu">
        <summary>Tablo olarak göster</summary>
        <table>
          <thead>
            <tr><th>Ölçü</th><th>Sabit ışık</th><th>Yapay zekâ</th><th>Fark</th></tr>
          </thead>
          <tbody>
            {olculer.map((o) => {
              const fark = o.farkYuzde ?? farkYuzdesi(o.sabit, o.ai);
              const b = o.birim === "araç" ? 0 : 1;
              return (
                <tr key={o.baslik}>
                  <td>{o.baslik}</td>
                  <td>{sayi(o.sabit, b)} {o.birim}</td>
                  <td>{sayi(o.ai, b)} {o.birim}</td>
                  <td>{fark > 0 ? "+" : "−"}%{sayi(Math.abs(fark))}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </details>
    </>
  );
}
