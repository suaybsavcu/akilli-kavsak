import type { Metadata } from "next";
import UstBar from "@/components/UstBar";
import "./globals.css";

export const metadata: Metadata = {
  title: "Akıllı Kavşak",
  description: "Yapay zekâ ile yönetilen trafik ışığının sabit süreli ışığa göre sonuçları.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="tr">
      <head>
        {/* Barlow ve Barlow Condensed sitenin kendi sunucusundan (SIL OFL 1.1, public/yazitipi) */}
        {/* eslint-disable-next-line @next/next/no-css-tags */}
        <link rel="stylesheet" href="/yazitipi/yazitipi.css" />
      </head>
      <body>
        <UstBar />
        <main>{children}</main>
        <footer>
          Veriler SUMO trafik simülasyonundan. ·{" "}
          <a href="https://github.com/suaybsavcu/akilli-kavsak">GitHub</a>
        </footer>
      </body>
    </html>
  );
}
