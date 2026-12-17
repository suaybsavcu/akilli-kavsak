"use client";

import { useDil } from "@/lib/dil";

export default function AltBar() {
  const { m } = useDil();
  return (
    <footer>
      <div className="sarmal">
        <span>{m.alt.topluluk}</span>
        <span className="alt-baglantilar">
          <a href="https://suaybsavcu.github.io/akilli-kavsak/" target="_blank" rel="noopener noreferrer">
            {m.ust.projeSitesi}<span className="ekran-okuyucu">{m.ust.yeniSekme}</span>
          </a>
          <a href="https://github.com/suaybsavcu/akilli-kavsak">{m.alt.kaynakKod}</a>
        </span>
      </div>
    </footer>
  );
}
