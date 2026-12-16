# Rumet — Siber güvenlik

**Klasör:** `security/` · **GitHub:** [@rumetsasmaz](https://github.com/rumetsasmaz)

## Sorumluluk

Trafik ışığı **kritik altyapıdır**: yanlış bir karar kazaya yol açabilir. Rumet'in işi, sistemin saldırıya ve arızaya karşı güvenli kalmasını sağlamak ve bunu belediyeye belgeyle gösterebilmek.

## Görevler

### Başlangıç (1. hafta)
- [ ] `security/THREAT_MODEL.md`: tehdit modeli (STRIDE). En az şunlar:
  - Sahte kamera görüntüsü / sahte sayım verisi enjeksiyonu
  - YOLO'ya karşı adversarial saldırı (yol işaretine yapıştırılan desen vb.)
  - API'ye yetkisiz simülasyon başlatma, DoS
  - Backend ile sinyal kontrolcüsü arasındaki bağlantının ele geçirilmesi
- [ ] GitHub repo güvenliği: Dependabot (pip + npm), secret scanning, CodeQL
- [ ] `SECURITY.md`: açık bildirme yolu

### Faz 2
- [ ] Fail-safe kurallarını Şuayb ile birlikte yaz ve test et ([mimari.md](mimari.md) "Altın kural")
- [ ] Backend uçlarına kimlik doğrulama ve rate limit için Yakup'la birlikte gereksinim listesi
- [ ] Bağımlılık taraması: `pip-audit` ve `npm audit` için GitHub Actions adımı

### Faz 3
- [ ] Backend'e OWASP ZAP ile tarama, bulguları issue olarak aç
- [ ] Log ve denetim izi: kim, ne zaman, hangi simülasyonu başlattı
- [ ] KVKK: kamera görüntüsünde plaka ve yüz bulanıklaştırma, görüntü saklama süresi kuralı (Şuayb ile)

### Faz 5 (pilot öncesi)
- [ ] Sinyal kontrolcüsü ile iletişim için güvenlik gereksinimleri (ağ ayrımı, şifreli bağlantı)
- [ ] Belediyeye sunulacak kısa "güvenlik özeti" belgesi

## Bitti sayılır, eğer…

Her tehdidin karşısında bir önlem ya da açık bir issue var; repo güvenlik ayarları açık; fail-safe testi geçiyor.
