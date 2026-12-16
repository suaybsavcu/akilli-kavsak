# Görev panosu

Kim neyi, hangi sırayla yapıyor. Ayrıntılar kişi dosyalarında: [Şuayb](suayb.md) · [Yakup](yakup.md) · [Atacan](atacan.md) · [Rumet](rumet.md)

## Backend nasıl bölündü?

| Yakup (okuma) | Rumet (yazma + koruma) |
|---|---|
| FastAPI iskeleti, `/health` | Kimlik doğrulama (API anahtarı) |
| `/kavsaklar`, `/ozet` | `POST /simulasyonlar`, `GET /simulasyonlar/{id}` |
| WebSocket canlı yayın | Rate limit, CORS, denetim logu |
| SQLite tabloları | Docker Compose, GitHub Actions |

## Bağımlılık sırası

```
Şuayb: servis.py ──▶ Yakup: /ozet + WebSocket ──▶ Atacan: canlı panel
                 ╲                              ╱
                  ╲── Rumet: simülasyon başlatma + güvenlik ─╱
```

Atacan, Yakup ve Rumet beklemek zorunda değil: [mimari.md](mimari.md)'deki örnek JSON'la hemen başlarlar.

## Sprint 1 (ilk 2 hafta) — "Herkes ayağa kalksın"

| Kişi | İş | Çıktı |
|---|---|---|
| Şuayb | `ai/src/servis.py` + senaryo dosyaları | `ozet_hesapla("sabah_pik")` çalışıyor |
| Yakup | FastAPI iskeleti, `/health`, `/ozet` (mock) | `/docs` sayfası açılıyor |
| Atacan | Next.js iskeleti, kıyas sayfası (mock) | Grafikli sayfa açılıyor |
| Rumet | API anahtarı modülü, repo güvenlik ayarları, `.env.example` | Anahtarsız istek reddediliyor |

## Sprint 2 — "Uçtan uca bağla"

| Kişi | İş |
|---|---|
| Şuayb | Max Pressure kıyası, `simulasyon_akisi()` |
| Yakup | Gerçek `/ozet`, WebSocket |
| Atacan | Canlı kavşak sayfası, fail-safe uyarısı |
| Rumet | Simülasyon başlatma uçları, rate limit, log, fail-safe testi |

**Sprint 2 sonu demo:** Simülasyon başlat → canlı kavşak aksın → sonunda kıyas tablosu.

## Sprint 3 — "Belediyeye hazır"

| Kişi | İş |
|---|---|
| Şuayb | Gerçek kavşak + sayım verisiyle kalibrasyon |
| Yakup | Uç testleri |
| Atacan | Senaryo sayfası, mobil uyum |
| Rumet | Docker Compose, GitHub Actions, kısa tehdit modeli |

## Çalışma düzeni

- Her görev bir **GitHub issue**: başlıkta `[ai]`, `[backend]`, `[frontend]`, `[security]` etiketi.
- Herkes kendi dalında çalışır (`yakup/ozet-ucu` gibi), `main`'e yalnızca PR ile girilir.
- Haftada bir kısa toplantı: ne bitti, ne takıldı, sonraki hafta.
