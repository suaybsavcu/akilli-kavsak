"use client";

import { useState } from "react";

const sayi = (n: number, basamak = 1) =>
  new Intl.NumberFormat("tr-TR", { maximumFractionDigits: basamak }).format(n);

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
  const fark = farkYuzde ?? ((ai - sabit) / sabit) * 100;
  const aiIyi = azIyi ? fark < 0 : fark > 0;
  const enBuyuk = Math.max(sabit, ai) || 1;
  const basamak = birim === "araç" ? 0 : 1;

  const cubuklar = [
    { ad: "Sabit ışık", deger: sabit, renk: "var(--seri-sabit)" },
    { ad: "AI", deger: ai, renk: "var(--seri-ai)" },
  ];

  return (
    <section className="rounded-2xl border border-[var(--cizgi)] bg-[var(--yuzey)] p-5">
      <h2 className="text-sm font-medium text-[var(--yazi-ikincil)]">{baslik}</h2>

      <p className="mt-1 text-4xl font-semibold tabular-nums">
        {sayi(ai, basamak)} <span className="text-lg font-normal text-[var(--yazi-ikincil)]">{birim}</span>
      </p>
      <p className="text-xs text-[var(--yazi-ikincil)]">AI ile</p>

      <p
        className={`mt-2 inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-sm font-medium ${
          aiIyi ? "bg-[var(--iyi-zemin)] text-[var(--iyi-yazi)]" : "bg-[var(--kotu-zemin)] text-[var(--kotu-yazi)]"
        }`}
      >
        <span aria-hidden>{fark < 0 ? "↓" : "↑"}</span>
        %{sayi(Math.abs(fark))} {fark < 0 ? "daha az" : "daha fazla"}
        <span className="sr-only">, sabit ışığa göre.</span>
        <span className="font-normal">· {aiIyi ? "AI daha iyi" : "sabit ışık daha iyi"}</span>
      </p>

      <div className="mt-5 flex flex-col gap-[2px]" role="list" aria-label={`${baslik}: sabit ışık ve AI`}>
        {cubuklar.map((c) => (
          <Cubuk key={c.ad} {...c} oran={c.deger / enBuyuk} metin={`${sayi(c.deger, basamak)} ${birim}`} />
        ))}
      </div>
    </section>
  );
}

function Cubuk({ ad, renk, oran, metin }: { ad: string; renk: string; oran: number; metin: string }) {
  const [acik, setAcik] = useState(false);
  return (
    <div
      role="listitem"
      tabIndex={0}
      className="group relative flex items-center gap-2 py-1 outline-none focus-visible:ring-2 focus-visible:ring-[var(--seri-ai)] rounded"
      onMouseEnter={() => setAcik(true)}
      onMouseLeave={() => setAcik(false)}
      onFocus={() => setAcik(true)}
      onBlur={() => setAcik(false)}
    >
      <span className="w-20 shrink-0 text-xs text-[var(--yazi-ikincil)]">{ad}</span>
      <div className="flex flex-1 items-center gap-2">
        <div
          className="h-5 rounded-r"
          style={{ width: `${Math.max(oran * 100, 1)}%`, background: renk }}
        />
        <span className="shrink-0 text-xs tabular-nums">{metin}</span>
      </div>
      {acik && (
        <div
          role="tooltip"
          className="pointer-events-none absolute -top-8 left-20 z-10 whitespace-nowrap rounded-md bg-[var(--yazi)] px-2 py-1 text-xs text-[var(--yuzey)] shadow"
        >
          {ad}: {metin}
        </div>
      )}
    </div>
  );
}
