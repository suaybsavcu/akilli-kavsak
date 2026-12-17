import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Akıllı Kavşak",
  description: "Yapay zekâ destekli trafik ışığı paneli",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="tr">
      <body className="min-h-screen antialiased">
        <nav className="border-b border-[var(--cizgi)] bg-[var(--yuzey)]">
          <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3 text-sm">
            <Link href="/" className="font-semibold">🚦 Akıllı Kavşak</Link>
            <Link href="/kiyas" className="text-[var(--yazi-ikincil)] hover:text-[var(--yazi)]">Kıyas</Link>
          </div>
        </nav>
        <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>
      </body>
    </html>
  );
}
