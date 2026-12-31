# Elle güvenlik testi kontrol listesi

**Sahibi:** Rumet · İlgili belge: [THREAT_MODEL.md](THREAT_MODEL.md)

Otomatik testler (`backend/tests/`), CI, `pip-audit` ve CodeQL tekrar eden kontrolleri yapar. Ancak mantık hatalarını ve yeni uçlardaki boşlukları yakalayamazlar. Bu liste şu durumlarda elle uygulanır:

- API'ye **yeni bir uç** eklendiğinde ya da mevcut bir uç değiştiğinde
- Kimlik doğrulama, istek sınırı veya CORS kodu değiştiğinde
- Belediye pilotundan (Faz 5) önce, baştan sona

> ⚠️ **Yalnızca kendi yerel sunucunuza** (`localhost`) karşı uygulayın. İzinsiz olarak başka bir sisteme saldırı denemek suçtur (TCK 243-245).

## Hazırlık

```bash
cd backend
cp .env.example .env            # API_KEYS ve FRONTEND_ORIGIN doldurun
SIMULASYON_KAYNAGI=sahte uvicorn main:app --port 8000
```

`main.py` henüz yoksa uçları bağlayan geçici bir dosyayı repo dışında oluşturun (bkz. `backend/README.md`).

Aşağıdaki örneklerde `A` geçerli API anahtarını, `U` ise `http://localhost:8000` adresini temsil ediyor. Windows'ta `curl` yerine `curl.exe` yazın.

---

## 1. Kimlik doğrulama: her korumalı uç için

| # | Deneme | Beklenen |
|---|---|---|
| 1.1 | Anahtarsız: `curl -i -X POST $U/api/simulasyonlar -H "Content-Type: application/json" -d "{}"` | `401` |
| 1.2 | Yanlış anahtar: `-H "X-API-Key: yanlis"` | `401` |
| 1.3 | Boş anahtar: `-H "X-API-Key: "` | `401` |
| 1.4 | Gerçek anahtarın bir harfi eksik | `401` |
| 1.5 | Çok uzun anahtar (10.000 karakter) | `401`, sunucu yavaşlamamalı |
| 1.6 | Başlık adı küçük harfle: `x-api-key: $A` | `202` (HTTP başlık adları büyük-küçük harfe duyarsızdır) |
| 1.7 | Anahtar başlık yerine URL'de: `?api_key=$A` | `401` (anahtar URL'de **kabul edilmemeli**, çünkü loglara düşer) |
| 1.8 | Eksik ve yanlış anahtar denemelerinde dönen mesaj | Birebir aynı olmalı |
| 1.9 | `API_KEYS` boşken doğru biçimde bir istek | `401` (fail-closed) |
| 1.10 | Anahtarsız insan onayı: `curl -i -X POST $U/api/kavsaklar/1/bekci/onay` | `401`, bekçi kilitliyse kilitli kalmalı |
| 1.11 | Bekçi kilitli değilken anahtarla insan onayı | `409` |

## 2. Yetki ve veri erişimi (BOLA/IDOR)

| # | Deneme | Beklenen |
|---|---|---|
| 2.1 | Rastgele `run_id`: `curl -i $U/api/simulasyonlar/00000000000000000000000000000000` | `404` |
| 2.2 | Biçimsiz `run_id`: `1`, `../../etc/passwd`, `' OR 1=1--` | `422` ya da `404`; iç hata **olmamalı** |
| 2.3 | `GET` cevabında `anahtar_id` ya da başka iç bir alan var mı? | Olmamalı |
| 2.4 | Ardışık iki `run_id` arasında bir desen var mı? | Olmamalı (`uuid4`) |

## 3. Girdi doğrulama

| # | Deneme | Beklenen |
|---|---|---|
| 3.1 | Bilinmeyen senaryo: `{"senaryo":"olmayan"}` | `422` |
| 3.2 | Komut/yol enjeksiyonu: `{"senaryo":"gece; rm -rf /"}`, `{"senaryo":"../../x"}` | `422` |
| 3.3 | Yanlış tip: `{"senaryo": 5}`, `{"senaryo": null}`, `[]` | `422` |
| 3.4 | Fazladan alan: `{"senaryo":"gece","admin":true}` | `422` |
| 3.5 | Bozuk JSON: `{"senaryo":` | `422` |
| 3.6 | Yanlış Content-Type (`text/plain`, form) | `422` |
| 3.7 | Çok büyük gövde (10 MB), `Transfer-Encoding: chunked` ile de | `413`. Sunucu gövdenin tamamını okumamalı |
| 3.8 | Hata cevaplarında dosya yolu, yığın izi ya da kütüphane sürümü var mı? | Olmamalı |

## 4. İstek sınırı ve kapasite (DoS)

| # | Deneme | Beklenen |
|---|---|---|
| 4.1 | Aynı IP'den 70 hızlı istek | 61. istekten sonra `429` ve `Retry-After` başlığı |
| 4.2 | `X-Forwarded-For: 1.2.3.4` uydurup sınırı aşmaya çalışmak | İşe yaramamalı, yine `429` |
| 4.3 | Aynı anahtarla dakikada 6 başlatma | 6. istek `429` |
| 4.4 | Eşzamanlı simülasyon sınırını doldurmak | Fazlası `503` |
| 4.5 | Yanlış anahtarla 100 deneme | 61. denemeden sonra `429`, anahtar kontrolüne bile ulaşmamalı |
| 4.6 | `SIMULASYON_ZAMAN_ASIMI_SN=5` ile uzun bir simülasyon | 5 sn sonra durum `hata` ("zaman aşımı"), yeni simülasyon başlatılabilmeli |
| 4.7 | Bozuk JSON (`{`) ile 70 istek | 61. istekten sonra `429` (bozuk gövde sınırı atlatmamalı) |

## 5. CORS

| # | Deneme | Beklenen |
|---|---|---|
| 5.1 | `-H "Origin: http://localhost:3000"` (izinli adres) | Cevapta `access-control-allow-origin` var |
| 5.2 | `-H "Origin: https://kotu-site.example"` | Cevapta `access-control-allow-origin` **yok** |
| 5.3 | Kötü bir siteden ön kontrol (`OPTIONS` + `Access-Control-Request-Method: POST`) | İzin verilmemeli |
| 5.4 | `FRONTEND_ORIGIN=*` ile başlatmak | Sunucu **açılmamalı** |

## 6. Denetim logu (`backend/logs/denetim.log`)

| # | Kontrol | Beklenen |
|---|---|---|
| 6.1 | Yukarıdaki denemelerden sonra log dosyası | Her başlatma, bitiş, hata, zaman aşımı ve yetkisiz deneme bir satır olarak yazılmış |
| 6.2 | `grep "$A" logs/denetim.log` | **Hiçbir sonuç** dönmemeli |
| 6.3 | Yanlış anahtar denemelerindeki anahtar loga yazılmış mı? | Yazılmamalı |
| 6.4 | Satır sonu içeren bir yol ile istek (`/api/simulasyonlar/x%0A{...}`) | Sahte bir log satırı oluşmamalı |
| 6.5 | 4.1'deki saldırıda kaç tane "sınır aşıldı" satırı yazıldı? | Pencere başına 1 |
| 6.6 | `DENETIM_SAKLAMA_GUN` gününden eski `denetim.log.YYYY-AA-GG` dosyaları | Günün ilk kaydından sonra silinmiş olmalı |

## 7. Taşıma ve dağıtım (Docker / sunucu aşamasında)

| # | Kontrol | Beklenen |
|---|---|---|
| 7.1 | HTTP (şifresiz) ile istek | HTTPS'e yönlendirilmeli ya da reddedilmeli |
| 7.2 | `.env` dosyası Docker imajının içinde mi? | Olmamalı. Değerler ortam değişkeniyle verilmeli |
| 7.3 | Konteyner root kullanıcısıyla mı çalışıyor? | Hayır |
| 7.4 | `/docs` ve `/openapi.json` üretimde açık mı? | Karar verilmeli (bkz. Açık noktalar) |

---

## Bulgu çıkarsa

1. Bulguyu **herkese açık bir issue olarak açmayın.**
2. `SECURITY.md`'deki gizli kanalı kullanın (repo → Security → Report a vulnerability) ya da doğrudan Şuayb'a haber verin.
3. Raporda şunlar olsun: başlık, önem derecesi, tekrar üretme adımları, beklenen ve gerçekleşen sonuç, önerilen çözüm.
4. Düzeltme PR'ına bulguyu tekrar üreten bir **otomatik test** eklenir. Böylece aynı hata bir daha geri gelmez.

## Açık noktalar

- Gövde boyutu sınırı (4 KB) yalnızca simülasyon uçlarında var. Gövde alan yeni bir uç eklenirse o da `KorumaliRota` kullanmalı. Sunucu kurulumunda Caddy ayrıca 64 KB üstünü `413` ile reddeder.
- `/docs` sunucu kurulumunda dışarıdan açılmaz ([SUNUCU.md](SUNUCU.md)). Belirli bir ağa açılsın mı, ekip olarak karar verilecek.
- `main.py` (Yakup) gelince 7. bölüm Docker ile birlikte doldurulacak.
