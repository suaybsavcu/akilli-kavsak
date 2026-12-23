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

Bu dosya yoksa ya da backend kapalıysa panel yine açılır: kıyas sayfası kayıtlı sonucu (`lib/ornekVeri.ts`), canlı kavşak sayfası örnek bir akışı (`lib/canli.ts`) gösterir ve bunu sarı bir notla söyler. Canlı sayfa bağlantı koparsa 5 sn'de bir yeniden dener.

Kontroller:

```bash
npm run lint
npm run build
```

## Sayfalar

| Adres | Sayfa | Durum |
|---|---|---|
| `/` | Doğrudan `/kiyas`'a yönlenir | Hazır |
| `/kiyas` | Sabit ışık vs AI: bekleme, yolculuk süresi, geçen araç | Hazır (`GET /api/kavsaklar/1/ozet?senaryo=…`); senaryo adresten okunur: `/kiyas?senaryo=gece` |
| `/canli` | Canlı kavşak: kuşbakışı çizim, aktif faz, şerit kuyrukları, fail-safe bandı | Hazır (`WS /api/ws/kavsaklar/1`) |
| `/senaryo` | Senaryo seç, API anahtarıyla başlat, durumu izle; bitince `/kiyas?calisma=<run_id>` açılır | Hazır (`POST /api/simulasyonlar`, `GET /api/simulasyonlar/{run_id}`) |

Senaryo sayfası simülasyon başlatmak için API anahtarı ister. Anahtar panelin koduna ya da `.env.local`'e **yazılmaz** (`NEXT_PUBLIC_` değişkenleri tarayıcıya açık gider); kullanıcı formda girer, yalnızca o istekte `X-API-Key` başlığında gönderilir ve saklanmaz. Backend'in `FRONTEND_ORIGIN` ayarında panelin adresi olmalı (CORS).

## Dil (Türkçe / İngilizce)

Üst bardaki **EN / TR** düğmesi dili değiştirir; seçim tarayıcıda hatırlanır (`localStorage`), ilk açılış Türkçedir. Sayılar da dile göre biçimlenir (`52,1 sn · %56,8` ↔ `52.1 s · 56.8%`).

Bütün metinler `lib/metinler.ts` içinde, iki dil yan yana. Yeni bir metin eklerken ikisine de yazın: İngilizce nesne Türkçenin tipini taşıdığı için biri eksik kalırsa `npm run build` hata verir. Sayfada `const { m, dil } = useDil()` ile kullanılır (`lib/dil.ts`).

## Klasörler

- `app/`: sayfalar (klasör adı = adres)
- `components/`: tekrar kullanılan parçalar (`UstBar`, `KucukGrafik`, `KavsakCizimi`)
- `lib/`: API çağrıları (`api.ts`), veri tipleri (`tipler.ts`), örnek veri (`ornekVeri.ts`), sayı biçimi (`bicim.ts`), canlı mesaj tipleri ve örnek akış (`canli.ts`), WebSocket bağlantısı (`useCanliKavsak.ts`), senaryo listesi (`senaryolar.ts`), dil seçimi ve metinler (`dil.ts`, `metinler.ts`), simülasyon başlatma ve durum (`simulasyon.ts`)

## Görünüm

Sade bir sonuç raporu: açık zemin, sonuç tablosu, her ölçü için küçük bir grafik ve "Nasıl ölçüldü?" bölümü. Yazı tipi ve renkler ekibin tanıtım sitesiyle (`docs/index.html`) aynı: Overpass (`@fontsource/overpass`, sitenin kendi sunucusundan, SIL OFL 1.1), asfalt koyusu ve şerit sarısı. Grafikte sabit ışık açık gri, yapay zekâ koyu.
