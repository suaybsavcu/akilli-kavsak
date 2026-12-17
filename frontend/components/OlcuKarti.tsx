"use client";

import { useState } from "react";
import { farkYuzdesi, sayi } from "@/lib/bicim";

export type Olcu = {
  baslik: string;
  birim: string;
  sabit: number;
  ai: number;
  /** true: küçük değer iyi (bekleme, yolculuk). false: büyük değer iyi (geçen araç). */
  azIyi: boolean;
  /** Backend'in hesapladığı yüzde fark; yoksa burada hesaplanır. */
  farkYuzde?: number;
};

const basamakSay = (birim: string) => (birim === "araç" ? 0 : 1);

/** Üstteki gösterge panelinin bir hücresi: yapay zekânın değeri ve sabit ışığa göre değişim. */
export function Gosterge({ baslik, birim, sabit, ai, azIyi, farkYuzde }: Olcu) {
  const fark = farkYuzde ?? farkYuzdesi(sabit, ai);
  const iyi = azIyi ? fark < 0 : fark > 0;
  const b = basamakSay(birim);
  return (
    <section className="gosterge">
      <h2 className="etiket" style={{ margin: 0 }}>{baslik}</h2>
      <p className="gosterge-deger">
        {sayi(ai, b)}
        <small>{birim}</small>
      </p>
      <p className="degisim" style={{ margin: 0 }}>
        <span className={iyi ? "iyi" : "kotu"}>
          {fark < 0 ? "▼" : "▲"} %{sayi(Math.abs(fark))}
        </span>
        <span className="once">sabit: {sayi(sabit, b)} {birim}</span>
      </p>
    </section>
  );
}

/** Bir ölçü için iki şerit: sabit ışık ve yapay zekâ. */
export function SeritGrup({ baslik, birim, sabit, ai }: Olcu) {
  const enBuyuk = Math.max(sabit, ai) || 1;
  const b = basamakSay(birim);
  const seritler = [
    { kisa: "SABİT", ad: "Sabit ışık", deger: sabit, renk: "var(--sabit)" },
    { kisa: "AI", ad: "Yapay zekâ", deger: ai, renk: "var(--amber)" },
  ];
  return (
    <div className="serit-grup">
      <h3>{baslik}</h3>
      <ul style={{ listStyle: "none", margin: 0, padding: 0 }} aria-label={`${baslik}: sabit ışık ve yapay zekâ`}>
        {seritler.map((s) => (
          <Serit key={s.kisa} {...s} oran={s.deger / enBuyuk} metin={`${sayi(s.deger, b)} ${birim}`} />
        ))}
      </ul>
    </div>
  );
}

function Serit({ kisa, ad, renk, oran, metin }: { kisa: string; ad: string; renk: string; oran: number; metin: string }) {
  const [acik, setAcik] = useState(false);
  return (
    <li
      className="serit"
      tabIndex={0}
      aria-label={`${ad}: ${metin}`}
      onMouseEnter={() => setAcik(true)}
      onMouseLeave={() => setAcik(false)}
      onFocus={() => setAcik(true)}
      onBlur={() => setAcik(false)}
    >
      <span className="serit-ad">{kisa}</span>
      <span className="serit-yol">
        <span className="serit-dolgu" style={{ width: `${Math.max(oran, 0.01) * 100}%`, background: renk }} />
        <span className="serit-deger">{metin}</span>
      </span>
      {acik && <span role="tooltip" className="ipucu-kutu">{ad}: {metin}</span>}
    </li>
  );
}
