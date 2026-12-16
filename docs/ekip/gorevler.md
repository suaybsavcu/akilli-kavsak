# Görev panosu

Kim neyi, hangi sırayla yapıyor. Ayrıntılar kişi dosyalarında: [Şuayb](suayb.md) · [Yakup](yakup.md) · [Atacan](atacan.md) · [Rumet](rumet.md)

## Kim nereye dokunuyor?

| Alan | Kim |
|---|---|
| `ai/` (simülasyon, RL ajanı, YOLO, fail-safe bekçisi) | **Yalnızca Şuayb** |
| Backend okuma: iskelet, `/health`, `/ozet`, WebSocket | Yakup |
| Backend yazma + koruma: simülasyon başlatma, API anahtarı, rate limit, log, Docker, CI | Rumet |
| Backend küçük parça: `/kavsaklar` + kavşak tablosu | Atacan |
| Frontend: kıyas, canlı kavşak, senaryo sayfaları | Atacan |

## Bağımlılık sırası

```
Şuayb: servis.py ──▶ Yakup: /ozet + WebSocket ──▶ Atacan: canlı panel
                 ╲                              ╱
                  ╲── Rumet: simülasyon başlatma + güvenlik ─╱
```

Atacan, Yakup ve Rumet beklemek zorunda değil: [mimari.md](mimari.md)'deki örnek JSON'la hemen başlarlar.

## Sprint 0 (ilk gün) — "Git'e hazır ol"

Herkes [git-rehberi.md](git-rehberi.md)'yi takip eder: Git kurulumu → davet → `clone` → kendi dosyasındaki **ilk PR (ısınma)** görevi. Şuayb hepsini merge eder. Bu bitmeden Sprint 1'e geçilmez.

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
| Atacan | Canlı kavşak sayfası, fail-safe uyarısı, `/kavsaklar` ucu |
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
