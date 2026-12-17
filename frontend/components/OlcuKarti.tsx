"use client";

import { useState } from "react";
import { farkYuzdesi, sayi } from "@/lib/bicim";

type Props = {
  baslik: string;
  birim: string;
  sabit: number;
  ai: number;
  /** true: küçük değer iyi (bekleme, yolculuk). false: büyük değer iyi (geçen araç). */
  azIyi: boolean;
  /** Backend'in hesapladığı yüzde fark; yoksa burada hesaplanır. */
  farkYuzde?: number;
};

export default function OlcuKarti({ baslik, birim, sabit, ai, azIyi, farkYuzde }: Props) {
  const fark = farkYuzde ?? farkYuzdesi(sabit, ai);
  const aiIyi = azIyi ? fark < 0 : fark > 0;
  const enBuyuk = Math.max(sabit, ai) || 1;
  const basamak = birim === "araç" ? 0 : 1;

  const cubuklar = [
    { ad: "Sabit", tamAd: "Sabit ışık", deger: sabit, renk: "var(--seri-sabit)" },
    { ad: "AI", tamAd: "Yapay zekâ", deger: ai, renk: "var(--seri-ai)" },
  ];

  return (
    <section className="olcu">
      <h2>{baslik}</h2>
      <p className="olcu-deger">
        {sayi(ai, basamak)}
        <small>{birim}</small>
      </p>
      <p className={`olcu-fark ${aiIyi ? "iyi" : "kotu"}`}>
        <b>
          {fark < 0 ? "↓" : "↑"} %{sayi(Math.abs(fark))} {fark < 0 ? "daha az" : "daha fazla"}
        </b>{" "}
        · sabit ışıkta {sayi(sabit, basamak)} {birim}
      </p>

      <ul className="cubuklar" aria-label={`${baslik}: sabit ışık ve yapay zekâ`}>
        {cubuklar.map((c) => (
          <Cubuk key={c.ad} {...c} oran={c.deger / enBuyuk} metin={`${sayi(c.deger, basamak)} ${birim}`} />
        ))}
      </ul>
    </section>
  );
}

function Cubuk({ ad, tamAd, renk, oran, metin }: { ad: string; tamAd: string; renk: string; oran: number; metin: string }) {
  const [acik, setAcik] = useState(false);
  return (
    <li
      className="cubuk"
      tabIndex={0}
      aria-label={`${tamAd}: ${metin}`}
      onMouseEnter={() => setAcik(true)}
      onMouseLeave={() => setAcik(false)}
      onFocus={() => setAcik(true)}
      onBlur={() => setAcik(false)}
    >
      <span className="cubuk-ad">{ad}</span>
      <span className="cubuk-iz">
        <span className="cubuk-dolgu" style={{ width: `calc((100% - 72px) * ${Math.max(oran, 0.01)})`, background: renk }} />
        <span className="cubuk-deger">{metin}</span>
      </span>
      {acik && <span role="tooltip" className="ipucu-kutu">{tamAd}: {metin}</span>}
    </li>
  );
}
