import type { Metadata, Viewport } from "next";
import UstBar from "@/components/UstBar";
// Yazı tipleri paketle birlikte gelir, sitenin kendi sunucusundan yüklenir (SIL OFL 1.1)
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/500.css";
import "@fontsource/ibm-plex-sans/600.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/600.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "Akıllı Kavşak",
  description: "Yapay zekâ ile yönetilen trafik ışığının sabit süreli ışığa göre sonuçları.",
};

export const viewport: Viewport = { themeColor: "#0B0D10" };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="tr">
      <body>
        <UstBar />
        <main>{children}</main>
        <footer>
          <span>KVŞ-01 · Diyarbakır · veri kaynağı: SUMO simülasyonu</span>
          <a href="https://github.com/suaybsavcu/akilli-kavsak">GitHub</a>
        </footer>
      </body>
    </html>
  );
}
