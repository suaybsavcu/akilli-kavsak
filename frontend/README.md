# frontend/ — Web paneli

**Sorumlu:** Atacan · Görevler: [docs/ekip/atacan.md](../docs/ekip/atacan.md)

Next.js + Tailwind. Canlı kavşak görünümü, sabit ışık vs AI kıyası, senaryo çalıştırma.

Backend'den gelecek veri biçimi: [docs/ekip/mimari.md](../docs/ekip/mimari.md#api-sözleşmesi-v0). Backend hazır olana kadar oradaki örnek JSON'larla mock veri kullan.

## Çalıştırma

Node.js 20.9 ya da üstü gerekir.

```bash
cd frontend
npm install
npm run dev -- -p 3001
```

Sonra tarayıcıda: http://localhost:3001

Backend'e bağlanmak için `frontend/.env.local` dosyası oluştur (repoya girmez):

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

Bu dosya yoksa ya da backend kapalıysa panel yine açılır: örnek veriyi (`lib/ornekVeri.ts`) gösterir ve sayfanın üstünde "Örnek veri" uyarısı çıkar.

Kontroller:

```bash
npm run lint
npm run build
```

## Sayfalar

| Adres | Sayfa | Durum |
|---|---|---|
| `/` | Ana sayfa, sayfalara bağlantılar | Hazır |
| `/kiyas` | Sabit ışık vs AI: bekleme, yolculuk süresi, geçen araç | Hazır (`GET /api/kavsaklar/1/ozet`) |
| `/canli` | Canlı kavşak (WebSocket) | Sprint 2 |
| `/senaryo` | Senaryo seç ve başlat | Sprint 3 |

## Klasörler

- `app/`: sayfalar (klasör adı = adres)
- `components/`: tekrar kullanılan parçalar (`OlcuKarti`)
- `lib/`: API çağrıları (`api.ts`), veri tipleri (`tipler.ts`), örnek veri (`ornekVeri.ts`), sayı biçimi (`bicim.ts`)
- `public/yazitipi/`: Barlow ve Barlow Condensed, sitenin kendi sunucusundan (SIL OFL 1.1, lisans dosyaları yanında)

## Görünüm

Renkler trafik ışığından ve asfalttan (`app/globals.css` başındaki değişkenler): beton zemin, asfalt koyusu, kırmızı / sarı / yeşil ışık. Başlıklar Barlow Condensed, metin Barlow. Grafikte sabit ışık gri, yapay zekâ mavi.
