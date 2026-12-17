"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useDil } from "@/lib/dil";

const YOLLAR = [
  { yol: "/kiyas", anahtar: "kiyas" },
  { yol: "/canli", anahtar: "canli" },
  { yol: "/senaryo", anahtar: "senaryo" },
] as const;

export default function UstBar() {
  const yol = usePathname();
  const { dil, m, dilSec } = useDil();
  const diger = dil === "tr" ? "en" : "tr";
  return (
    <header className="ust">
      <div className="sarmal">
        <Link href="/kiyas" className="logo">
          <span className="logo-isik" aria-hidden><i /><i /><i /></span>
          <span className="logo-yazi">Akıllı Kavşak</span>
        </Link>
        <nav aria-label={m.ust.sayfalar}>
          {YOLLAR.map((s) => (
            <Link key={s.yol} href={s.yol} aria-current={yol === s.yol ? "page" : undefined}>
              <span className="uzun">{m.ust[s.anahtar]}</span>
              <span className="kisa">{m.ust.kisa[s.anahtar]}</span>
            </Link>
          ))}
          <a className="genis-ekran" href="https://suaybsavcu.github.io/akilli-kavsak/" target="_blank" rel="noopener noreferrer">
            {m.ust.projeSitesi}<span className="ekran-okuyucu">{m.ust.yeniSekme}</span>
          </a>
          <button
            type="button"
            className="dil-dugmesi"
            onClick={() => dilSec(diger)}
            lang={diger}
            aria-label={m.ust.digerDilAciklama}
            title={m.ust.digerDilAciklama}
          >
            {m.ust.digerDil}
          </button>
        </nav>
      </div>
    </header>
  );
}
