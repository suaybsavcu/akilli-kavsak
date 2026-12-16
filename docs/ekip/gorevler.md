# Görev panosu

Kim neyi, hangi sırayla yapıyor. Ayrıntılar kişi dosyalarında: [Şuayb](suayb.md) · [Yakup](yakup.md) · [Atacan](atacan.md) · [Rumet](rumet.md)

## Bağımlılık sırası

```
Şuayb: servis.py ──▶ Yakup: /ozet + WebSocket ──▶ Atacan: canlı panel
                 ╲                              ╱
                  ╲── Rumet: fail-safe + güvenlik ─╱
```

Atacan ve Yakup beklemek zorunda değil: ikisi de [mimari.md](mimari.md)'deki örnek JSON'la hemen başlar.

## Sprint 1 (ilk 2 hafta) — "Herkes ayağa kalksın"

| Kişi | İş | Çıktı |
|---|---|---|
| Şuayb | `ai/src/servis.py` + senaryo dosyaları | `ozet_hesapla("sabah_pik")` çalışıyor |
| Yakup | FastAPI iskeleti, `/health`, `/ozet` (mock) | `/docs` sayfası açılıyor |
| Atacan | Next.js iskeleti, kıyas sayfası (mock) | Grafikli sayfa açılıyor |
| Rumet | Tehdit modeli, repo güvenlik ayarları, SECURITY.md | `security/THREAT_MODEL.md` |

## Sprint 2 — "Uçtan uca bağla"

| Kişi | İş |
|---|---|
| Şuayb | Max Pressure ve aktüe sinyal kıyası, `simulasyon_akisi()` |
| Yakup | Gerçek `/ozet`, WebSocket, simülasyon başlatma |
| Atacan | Canlı kavşak görünümü, senaryo seçme, fail-safe uyarısı |
| Rumet | Fail-safe testleri, API kimlik doğrulama gereksinimleri, pip-audit / npm audit |

**Sprint 2 sonu demo:** Panelden "sabah pik" seç → simülasyon başlasın → canlı kavşak aksın → sonunda kıyas tablosu.

## Sprint 3 — "Belediyeye hazır"

| Kişi | İş |
|---|---|
| Şuayb | Gerçek kavşak geometrisi + sayım verisiyle kalibrasyon |
| Yakup | Docker Compose, testler, GitHub Actions |
| Atacan | TR/EN, tanıtım sitesini yenileme, sunum modu |
| Rumet | ZAP taraması, KVKK notu, güvenlik özeti belgesi |

## Çalışma düzeni

- Her görev bir **GitHub issue**: başlıkta `[ai]`, `[backend]`, `[frontend]`, `[security]` etiketi.
- Herkes kendi dalında çalışır (`yakup/ozet-ucu` gibi), `main`'e yalnızca PR ile girilir.
- Haftada bir kısa toplantı (Happy Hacking Space): ne bitti, ne takıldı, sonraki hafta.
