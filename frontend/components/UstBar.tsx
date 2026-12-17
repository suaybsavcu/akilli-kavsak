"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const SEKMELER = [{ yol: "/kiyas", ad: "Kıyas" }];

export default function UstBar() {
  const yol = usePathname();
  return (
    <header className="ust">
      <Link href="/" className="logo" aria-label="Akıllı Kavşak, ana sayfa">
        <span className="isik" aria-hidden><i /><i /><i /></span>
        <span className="logo-yazi">Akıllı <b>Kavşak</b></span>
      </Link>
      <nav aria-label="Sayfalar">
        {SEKMELER.map((s) => (
          <Link key={s.yol} href={s.yol} className={`sekme${yol === s.yol ? " aktif" : ""}`} aria-current={yol === s.yol ? "page" : undefined}>
            {s.ad}
          </Link>
        ))}
      </nav>
    </header>
  );
}
