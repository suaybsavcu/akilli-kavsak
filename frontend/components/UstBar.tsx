"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const SAYFALAR = [
  { yol: "/kiyas", ad: "Kıyas" },
  { yol: "/canli", ad: "Canlı kavşak" },
  { yol: "/senaryo", ad: "Senaryo" },
];

export default function UstBar() {
  const yol = usePathname();
  return (
    <header className="ust">
      <div className="sarmal">
        <Link href="/kiyas" className="logo">
          <span className="logo-isik" aria-hidden><i /><i /><i /></span>
          Akıllı Kavşak
        </Link>
        <nav aria-label="Panel sayfaları">
          {SAYFALAR.map((s) => (
            <Link key={s.yol} href={s.yol} aria-current={yol === s.yol ? "page" : undefined}>
              {s.ad}
            </Link>
          ))}
          <a className="genis-ekran" href="https://suaybsavcu.github.io/akilli-kavsak/" target="_blank" rel="noopener noreferrer">
            Proje sitesi<span className="ekran-okuyucu"> (yeni sekmede açılır)</span>
          </a>
        </nav>
      </div>
    </header>
  );
}
