"use client";

import { useState } from "react";

type Seri = { ad: string; kisa: string; deger: number; metin: string; renk: string };

/** Tek ölçü için iki sütunlu küçük grafik (sıfırdan başlayan ölçek, her panelin kendi ölçeği). */
export default function KucukGrafik({ baslik, birim, seriler }: { baslik: string; birim: string; seriler: Seri[] }) {
  const enBuyuk = Math.max(...seriler.map((s) => s.deger)) || 1;
  return (
    <figure className="panel" style={{ margin: 0 }}>
      <h3>
        {baslik} <span>({birim})</span>
      </h3>
      <div className="panel-cizim" role="list" aria-label={baslik}>
        {seriler.map((s) => (
          <Sutun key={s.kisa} seri={s} oran={s.deger / enBuyuk} />
        ))}
      </div>
      <div className="sutun-adlar" aria-hidden>
        {seriler.map((s) => (
          <span key={s.kisa}>{s.kisa}</span>
        ))}
      </div>
    </figure>
  );
}

function Sutun({ seri, oran }: { seri: Seri; oran: number }) {
  const [acik, setAcik] = useState(false);
  return (
    <div
      className="sutun"
      role="listitem"
      tabIndex={0}
      aria-label={`${seri.ad}: ${seri.metin}`}
      onMouseEnter={() => setAcik(true)}
      onMouseLeave={() => setAcik(false)}
      onFocus={() => setAcik(true)}
      onBlur={() => setAcik(false)}
    >
      <span className="sutun-deger" aria-hidden>{seri.metin}</span>
      <span className="sutun-dolgu" style={{ height: `calc((100% - 28px) * ${oran})`, background: seri.renk }} />
      {acik && <span className="ipucu" role="tooltip">{seri.ad}: {seri.metin}</span>}
    </div>
  );
}
