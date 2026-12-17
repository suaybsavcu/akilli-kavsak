import Link from "next/link";

const SAYFALAR = [
  { yol: "/kiyas", ad: "Kıyas", aciklama: "Sabit ışık ile AI'ı bekleme, yolculuk süresi ve geçen araçla karşılaştır.", hazir: true },
  { yol: "/canli", ad: "Canlı kavşak", aciklama: "Kavşağı kuşbakışı izle: yeşil yön ve şerit kuyrukları.", hazir: false },
  { yol: "/senaryo", ad: "Senaryo", aciklama: "Sabah pik, akşam pik ya da gece seçip simülasyonu başlat.", hazir: false },
];

export default function AnaSayfa() {
  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold sm:text-3xl">Akıllı Kavşak paneli</h1>
        <p className="mt-1 text-[var(--yazi-ikincil)]">Yapay zekâyla yönetilen trafik ışığının sonuçları.</p>
      </header>
      <ul className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {SAYFALAR.map((s) => (
          <li key={s.yol}>
            {s.hazir ? (
              <Link href={s.yol} className="block h-full rounded-2xl border border-[var(--cizgi)] bg-[var(--yuzey)] p-5 hover:border-[var(--seri-ai)]">
                <h2 className="font-semibold">{s.ad} →</h2>
                <p className="mt-1 text-sm text-[var(--yazi-ikincil)]">{s.aciklama}</p>
              </Link>
            ) : (
              <div className="h-full rounded-2xl border border-dashed border-[var(--cizgi)] p-5 opacity-70">
                <h2 className="font-semibold">{s.ad} <span className="text-xs font-normal">· yakında</span></h2>
                <p className="mt-1 text-sm text-[var(--yazi-ikincil)]">{s.aciklama}</p>
              </div>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
