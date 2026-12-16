# Şuayb Savcu — AI Developer · Proje sorumlusu

**Klasör:** `ai/` · **GitHub:** [@suaybsavcu](https://github.com/suaybsavcu)

## Sorumluluk

- `ai/` klasörünün **tek sahibi**: simülasyon (SUMO), RL ajanı, kameradan araç sayımı, fail-safe bekçisi
- AI çıktısını backend'in kullanacağı arayüze bağlamak (`ai/src/servis.py`)
- Haftalık toplantı, PR incelemeleri, belediye sunumu

## Görevler

### Faz 2 — Kıyas ve senaryolar
- [ ] `ai/src/servis.py`: `ozet_hesapla()` ve `simulasyon_akisi()` fonksiyonlarını yaz ([mimari.md](mimari.md)) → **Yakup'un önünü açar, ilk iş bu**
- [ ] Senaryo dosyaları: `sabah_pik`, `aksam_pik`, `gece` için ayrı trafik talepleri
- [ ] Klasik yöntemlerle kıyas: Max Pressure ve aktüe (sensörlü) sinyal
- [ ] DQN'e ek olarak PPO dene, hangisi daha iyi ise onu tut
- [ ] Tüm sonuçları tek tabloda topla (`ai/results/`)

### Faz 3 — Kalibrasyon
- [ ] Gerçek kavşağın şerit ve faz yapısını sahada not al
- [ ] Belediyeden ya da açık veriden sayım verisi bul, trafik talebini buna göre ayarla
- [ ] Ajanı gerçek geometride yeniden eğit

### Faz 4 — Kamera ile sayım
- [ ] Açık veri setiyle YOLO araç tespiti + şerit bazlı sayım
- [ ] Sayım çıktısını ajanın girdisine bağla
- [ ] Arızalı sinyal tespiti (ışık uzun süre değişmiyorsa alarm)

### Fail-safe bekçisi (AI tarafı, Rumet dışarıdan test eder)
- [ ] Ajan kararını kontrol eden bekçi katmanı: kural dışı karar → sabit programa dön
- [ ] Ajan 15 sn cevap vermezse sabit programa dön

## Bitti sayılır, eğer…

Kod `ai/` altında, `cd ai && python src/...` ile çalışıyor, sonucu README'de güncel.
