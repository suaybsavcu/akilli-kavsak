# Atacan — Frontend

**Klasör:** `frontend/` · **Yığın:** Next.js + Tailwind (CommunityHub ile aynı)

## Sorumluluk

Belediyeye ve topluluğa gösterilecek web paneli. **Üç sayfa yeterli.**

## Görevler

### Sprint 1 — İskelet + Kıyas
- [ ] `frontend/` içinde Next.js iskeleti, README'de çalıştırma komutu
- [ ] **Kıyas sayfası:** sabit ışık vs AI; bekleme, yolculuk süresi, geçen araç (büyük sayılar + çubuk grafik)
- [ ] Backend hazır olana kadar [mimari.md](mimari.md)'deki örnek JSON'la sahte veri (mock)

### Sprint 2 — Canlı kavşak
- [ ] **Canlı kavşak sayfası:** kuşbakışı kavşak; aktif yeşil yön, şerit başına kuyruktaki araç sayısı (WebSocket)
- [ ] `kaynak: "sabit_yedek"` gelince kırmızı uyarı bandı (fail-safe devrede)

### Sprint 3 — Senaryo
- [ ] **Senaryo sayfası:** sabah pik / akşam pik / gece seç → başlat → bitince kıyas sayfasına git
- [ ] Telefonda düzgün görünsün

### Sonra (zaman olursa)
- Tanıtım sitesini (`docs/index.html`) panelle aynı görünüme getirmek
- Türkçe / İngilizce dil seçeneği

## Kural

API adresi `.env.local` içinde, repoda değil.

## Bitti sayılır, eğer…

`frontend/README.md`'deki komutla açılıyor, backend kapalıyken de mock veriyle çalışıyor.
