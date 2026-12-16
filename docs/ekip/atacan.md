# Atacan — Frontend + biraz Backend

**Klasörler:** `frontend/` ve `backend/` (küçük bir parça) · **Yığın:** Next.js + Tailwind, Python + FastAPI

## Sorumluluk

- **Frontend:** Belediyeye ve topluluğa gösterilecek web paneli. Üç sayfa yeterli.
- **Backend:** Kavşak bilgilerini (ad, konum, şerit sayısı) tutan küçük bir parça. Panelin kendi ihtiyacı olduğu için Atacan'da.
- **AI kısmı yok.** `ai/` klasörü tamamen Şuayb'ın; Atacan oraya dokunmaz, sadece backend'in döndüğü veriyi kullanır.

## Görevler

### Sprint 1 — İskelet + Kıyas
- [ ] `frontend/` içinde Next.js iskeleti, README'de çalıştırma komutu
- [ ] **Kıyas sayfası:** sabit ışık vs AI; bekleme, yolculuk süresi, geçen araç (büyük sayılar + çubuk grafik)
- [ ] Backend hazır olana kadar [mimari.md](mimari.md)'deki örnek JSON'la sahte veri (mock)

### Sprint 2 — Canlı kavşak + backend parçası
- [ ] **Canlı kavşak sayfası:** kuşbakışı kavşak; aktif yeşil yön, şerit başına kuyruktaki araç sayısı (WebSocket)
- [ ] `kaynak: "sabit_yedek"` gelince kırmızı uyarı bandı (fail-safe devrede)
- [ ] **Backend:** `GET /api/kavsaklar` ucu + `kavsaklar` tablosu (ad, ilçe, enlem/boylam, şerit sayısı) ve içine prototip kavşağın kaydı. Yakup'un iskeletine `routers/kavsaklar.py` olarak eklenir

### Sprint 3 — Senaryo
- [ ] **Senaryo sayfası:** sabah pik / akşam pik / gece seç → başlat → bitince kıyas sayfasına git
- [ ] Telefonda düzgün görünsün

### Sonra (zaman olursa)
- Tanıtım sitesini (`docs/index.html`) panelle aynı görünüme getirmek
- Türkçe / İngilizce dil seçeneği

## Kural

API adresi `.env.local` içinde, repoda değil.

## Bitti sayılır, eğer…

`frontend/README.md`'deki komutla açılıyor, backend kapalıyken de mock veriyle çalışıyor; `/api/kavsaklar` kayıtlı kavşağı dönüyor.
