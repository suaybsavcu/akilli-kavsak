"use client";

import { useEffect, useState } from "react";
import OlcuKarti from "@/components/OlcuKarti";
import { ozetGetir } from "@/lib/api";
import type { Ozet, VeriKaynagi } from "@/lib/tipler";

const SENARYO_ADI: Record<string, string> = {
  varsayilan: "Varsayılan",
  sabah_pik: "Sabah pik",
  aksam_pik: "Akşam pik",
  gece: "Gece",
};

const sayi = (n: number, basamak = 1) =>
  new Intl.NumberFormat("tr-TR", { maximumFractionDigits: basamak }).format(n);

export default function KiyasSayfasi() {
  const [veri, setVeri] = useState<{ ozet: Ozet; kaynak: VeriKaynagi } | null>(null);

  useEffect(() => {
    ozetGetir(1).then(setVeri);
  }, []);

  if (!veri) {
    return <p className="py-16 text-center text-[var(--yazi-ikincil)]">Kıyas yükleniyor…</p>;
  }

  const { ozet, kaynak } = veri;
  const olculer = [
    { baslik: "Ortalama bekleme", birim: "sn", sabit: ozet.sabit.ort_bekleme_sn, ai: ozet.ai.ort_bekleme_sn, azIyi: true, farkYuzde: ozet.fark_yuzde.bekleme },
    { baslik: "Ortalama yolculuk süresi", birim: "sn", sabit: ozet.sabit.ort_yolculuk_sn, ai: ozet.ai.ort_yolculuk_sn, azIyi: true, farkYuzde: ozet.fark_yuzde.yolculuk },
    { baslik: "Geçen araç", birim: "araç", sabit: ozet.sabit.gecen_arac, ai: ozet.ai.gecen_arac, azIyi: false },
  ];

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold sm:text-3xl">Sabit ışık mı, yapay zekâ mı?</h1>
        <p className="mt-1 text-[var(--yazi-ikincil)]">
          {ozet.ad} · Senaryo: {SENARYO_ADI[ozet.senaryo] ?? ozet.senaryo}
        </p>
      </header>

      {kaynak === "ornek" && (
        <div role="status" className="flex items-start gap-2 rounded-xl border border-[var(--uyari-cizgi)] bg-[var(--uyari-zemin)] px-4 py-3 text-sm">
          <span aria-hidden>⚠️</span>
          <span>
            <strong>Örnek veri.</strong> Backend&apos;e ulaşılamadı ya da adresi tanımlı değil; gösterilen sayılar simülasyonun kayıtlı bir sonucudur.
          </span>
        </div>
      )}

      <ul className="flex flex-wrap gap-4 text-sm" aria-label="Renkler">
        <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm bg-[var(--seri-sabit)]" />Sabit ışık</li>
        <li className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm bg-[var(--seri-ai)]" />AI</li>
      </ul>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {olculer.map((o) => (
          <OlcuKarti key={o.baslik} {...o} />
        ))}
      </div>

      <details className="rounded-2xl border border-[var(--cizgi)] bg-[var(--yuzey)] p-5">
        <summary className="cursor-pointer text-sm font-medium">Tablo olarak göster</summary>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left text-sm tabular-nums">
            <thead className="text-[var(--yazi-ikincil)]">
              <tr>
                <th className="py-1 pr-4 font-medium">Ölçü</th>
                <th className="py-1 pr-4 font-medium">Sabit ışık</th>
                <th className="py-1 pr-4 font-medium">AI</th>
                <th className="py-1 font-medium">Fark</th>
              </tr>
            </thead>
            <tbody>
              {olculer.map((o) => {
                const fark = o.farkYuzde ?? ((o.ai - o.sabit) / o.sabit) * 100;
                const b = o.birim === "araç" ? 0 : 1;
                return (
                  <tr key={o.baslik} className="border-t border-[var(--cizgi)]">
                    <td className="py-1.5 pr-4">{o.baslik}</td>
                    <td className="py-1.5 pr-4">{sayi(o.sabit, b)} {o.birim}</td>
                    <td className="py-1.5 pr-4">{sayi(o.ai, b)} {o.birim}</td>
                    <td className="py-1.5">{fark > 0 ? "+" : "−"}%{sayi(Math.abs(fark))}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </details>
    </div>
  );
}
