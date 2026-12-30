import type { Metadata } from "next";
import AltBar from "@/components/AltBar";
import UstBar from "@/components/UstBar";
// Overpass: ekibin tanıtım sitesindeki yazı tipi. Paketle gelir, sitenin kendi sunucusundan yüklenir (SIL OFL 1.1).
import "@fontsource/overpass/latin-400.css";
import "@fontsource/overpass/latin-ext-400.css";
import "@fontsource/overpass/latin-600.css";
import "@fontsource/overpass/latin-ext-600.css";
import "@fontsource/overpass/latin-700.css";
import "@fontsource/overpass/latin-ext-700.css";
import "@fontsource/overpass/latin-800.css";
import "@fontsource/overpass/latin-ext-800.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "Akıllı Kavşak paneli",
  description: "Diyarbakır prototip kavşağında sabit süreli ışık ile Max Pressure kontrolünün simülasyon sonuçları.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="tr">
      <body>
        <UstBar />
        <main>
          <div className="sarmal">{children}</div>
        </main>
        <AltBar />
      </body>
    </html>
  );
}
