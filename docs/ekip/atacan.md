# Atacan — Frontend

**Klasör:** `frontend/` · **Yığın:** Next.js + Tailwind (CommunityHub ile aynı)

## Sorumluluk

Projenin "vitrin"i: belediyeye ve topluluğa gösterilecek web paneli. Belediye sunumunda ekranda görünen şey bu olacak.

## Görevler

### Başlangıç (1. hafta)
- [ ] `frontend/` içinde Next.js iskeleti, README'de çalıştırma komutu
- [ ] Backend hazır olana kadar [mimari.md](mimari.md)'deki örnek JSON'larla sahte veri (mock) kullan
- [ ] Sayfa planı: Ana sayfa, Kavşak paneli, Kıyas, Hakkında

### Faz 2
- [ ] **Kıyas sayfası:** sabit ışık vs AI; bekleme, yolculuk süresi, geçen araç (çubuk grafik + büyük sayılar)
- [ ] **Canlı kavşak:** kuşbakışı kavşak çizimi; aktif yeşil yön, şerit başına kuyruktaki araç sayısı (WebSocket)
- [ ] `kaynak: "sabit_yedek"` gelince kırmızı uyarı bandı (fail-safe devrede)
- [ ] **Senaryo seç:** sabah pik / akşam pik / gece → simülasyonu başlat, ilerlemeyi göster
- [ ] Mobil uyumlu

### Faz 3
- [ ] Mevcut tanıtım sitesini (`docs/index.html`) panelle aynı görsel dile getir
- [ ] Türkçe / İngilizce dil seçeneği (belediye + yabancı yarışmalar için)
- [ ] Erişilebilirlik: renk körü dostu renkler, klavyeyle gezinme

### Güvenlik (Rumet ile birlikte)
- [ ] API adresi ve anahtarlar `.env.local` içinde, repoda değil
- [ ] Kullanıcıdan gelen hiçbir veri `dangerouslySetInnerHTML` ile basılmaz

## Bitti sayılır, eğer…

`frontend/README.md`'deki komutla açılıyor, backend kapalıyken de mock veriyle çalışıyor, telefonda düzgün görünüyor.
