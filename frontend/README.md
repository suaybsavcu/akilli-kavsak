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
- `components/`: tekrar kullanılan parçalar (`UstBar`, `KucukGrafik`)
- `lib/`: API çağrıları (`api.ts`), veri tipleri (`tipler.ts`), örnek veri (`ornekVeri.ts`), sayı biçimi (`bicim.ts`)

## Görünüm

Sade bir sonuç raporu: açık zemin, sonuç tablosu, her ölçü için küçük bir grafik ve "Nasıl ölçüldü?" bölümü. Yazı tipi ve renkler ekibin tanıtım sitesiyle (`docs/index.html`) aynı: Overpass (`@fontsource/overpass`, sitenin kendi sunucusundan, SIL OFL 1.1), asfalt koyusu ve şerit sarısı. Grafikte sabit ışık açık gri, yapay zekâ koyu.
