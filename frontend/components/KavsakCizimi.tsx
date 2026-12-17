import type { CanliMesaj, Faz } from "@/lib/canli";

/* Kuşbakışı kavşak. Ölçüler ai/data/sade.edg.xml'e göre:
   doğu–batı ana bulvar (her yönde 2 şerit), kuzey–güney yan yol (her yönde 1 şerit). Sağdan trafik.
   viewBox 420×420; şerit genişliği 20. */

const YOL = "#4A4F55";
const ZEMIN = "#ECEEEA";
const ARAC = "#F4F5F3";
const ISIK = { yesil: "#1B9E5A", sari: "#F2B705", kirmizi: "#D7263D" };

const ARAC_BOY = 14;
const ARAC_EN = 10;
const ARALIK = 18;

type Kol = {
  id: string;
  /** dur çizgisindeki ilk aracın ön ucu ve kuyruğun uzadığı yön */
  x: number;
  y: number;
  dx: number;
  dy: number;
  sigar: number;
};

const KOLLAR: Kol[] = [
  { id: "bati_0", x: 190, y: 240, dx: -1, dy: 0, sigar: 9 },
  { id: "bati_1", x: 190, y: 220, dx: -1, dy: 0, sigar: 9 },
  { id: "dogu_0", x: 230, y: 180, dx: 1, dy: 0, sigar: 9 },
  { id: "dogu_1", x: 230, y: 200, dx: 1, dy: 0, sigar: 9 },
  { id: "kuzey_0", x: 200, y: 170, dx: 0, dy: -1, sigar: 8 },
  { id: "guney_0", x: 220, y: 250, dx: 0, dy: 1, sigar: 8 },
];

function isikRengi(yon: "kg" | "db", faz: Faz, sonYesil: Faz | null) {
  const benimYesil = yon === "kg" ? "kuzey_guney_yesil" : "dogu_bati_yesil";
  if (faz === benimYesil) return ISIK.yesil;
  if (faz === "sari" && sonYesil === benimYesil) return ISIK.sari;
  return ISIK.kirmizi;
}

type KolAdlari = { bati: string; dogu: string; kuzey: string; guney: string };

export default function KavsakCizimi({
  mesaj,
  sonYesil,
  ozet,
  kollar,
}: {
  mesaj: CanliMesaj;
  sonYesil: Faz | null;
  ozet: string;
  kollar: KolAdlari;
}) {
  const kuyruk = Object.fromEntries(mesaj.seritler.map((s) => [s.id, s.kuyruk_arac]));
  const kg = isikRengi("kg", mesaj.aktif_faz, sonYesil);
  const db = isikRengi("db", mesaj.aktif_faz, sonYesil);

  return (
    <svg viewBox="0 0 420 420" role="img" aria-label={ozet} className="kavsak-cizimi">
      <rect width="420" height="420" fill={ZEMIN} />
      {/* yollar */}
      <rect x="0" y="170" width="420" height="80" fill={YOL} />
      <rect x="190" y="0" width="40" height="420" fill={YOL} />

      {/* orta çizgiler (sarı, kesintisiz) ve aynı yöndeki şeritleri ayıran kesikli çizgiler */}
      <g stroke="#E0B12A" strokeWidth="1.5">
        <line x1="0" y1="210" x2="190" y2="210" />
        <line x1="230" y1="210" x2="420" y2="210" />
        <line x1="210" y1="0" x2="210" y2="170" />
        <line x1="210" y1="250" x2="210" y2="420" />
      </g>
      <g stroke="#C9CCC8" strokeWidth="1.2" strokeDasharray="10 10">
        <line x1="0" y1="190" x2="190" y2="190" />
        <line x1="230" y1="190" x2="420" y2="190" />
        <line x1="0" y1="230" x2="190" y2="230" />
        <line x1="230" y1="230" x2="420" y2="230" />
      </g>

      {/* dur çizgileri */}
      <g stroke="#FFFFFF" strokeWidth="3">
        <line x1="188" y1="210" x2="188" y2="250" />
        <line x1="232" y1="170" x2="232" y2="210" />
        <line x1="190" y1="168" x2="210" y2="168" />
        <line x1="210" y1="252" x2="230" y2="252" />
      </g>

      {/* kuyruktaki araçlar */}
      {KOLLAR.map((k) => {
        const n = kuyruk[k.id] ?? 0;
        const gorunen = Math.min(n, k.sigar);
        const yatay = k.dy === 0;
        return (
          <g key={k.id}>
            {Array.from({ length: gorunen }, (_, i) => {
              const bas = 4 + i * ARALIK;
              const w = yatay ? ARAC_BOY : ARAC_EN;
              const h = yatay ? ARAC_EN : ARAC_BOY;
              const cx = k.x + k.dx * (bas + ARAC_BOY / 2);
              const cy = k.y + k.dy * (bas + ARAC_BOY / 2);
              return <rect key={i} x={cx - w / 2} y={cy - h / 2} width={w} height={h} rx="2.5" fill={ARAC} />;
            })}
            {n > k.sigar && (
              <text
                x={k.x + k.dx * (4 + k.sigar * ARALIK + (yatay ? 10 : 8))}
                y={k.y + k.dy * (4 + k.sigar * ARALIK + 12) + (yatay ? 4 : 0)}
                textAnchor="middle"
                className="kavsak-fazla"
              >
                +{n - k.sigar}
              </text>
            )}
          </g>
        );
      })}

      {/* sinyal başları: her girişin sağ köşesinde */}
      {[
        { x: 180, y: 160, renk: kg },
        { x: 240, y: 160, renk: db },
        { x: 240, y: 260, renk: kg },
        { x: 180, y: 260, renk: db },
      ].map((s, i) => (
        <g key={i}>
          <rect x={s.x - 8} y={s.y - 8} width="16" height="16" rx="4" fill="#1C1F22" />
          <circle cx={s.x} cy={s.y} r="5" fill={s.renk} />
        </g>
      ))}

      {/* kol adları */}
      <g className="kavsak-ad">
        <text x="12" y="160">{kollar.bati}</text>
        <text x="408" y="268" textAnchor="end">{kollar.dogu}</text>
        <text x="240" y="20">{kollar.kuzey}</text>
        <text x="180" y="408" textAnchor="end">{kollar.guney}</text>
      </g>
    </svg>
  );
}
