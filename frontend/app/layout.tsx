import type { Metadata } from "next";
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
  description: "Diyarbakır prototip kavşağında sabit süreli ışık ile yapay zekâ kontrolünün simülasyon sonuçları.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="tr">
      <body>
        <UstBar />
        <main>
          <div className="sarmal">{children}</div>
        </main>
        <footer>
          <div className="sarmal">
            <span>Happy Hacking Space topluluk projesi</span>
            <span className="alt-baglantilar">
              <a href="https://suaybsavcu.github.io/akilli-kavsak/" target="_blank" rel="noopener noreferrer">Proje sitesi</a>
              <a href="https://github.com/suaybsavcu/akilli-kavsak">Kaynak kod</a>
            </span>
          </div>
        </footer>
      </body>
    </html>
  );
}
