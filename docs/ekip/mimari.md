# Mimari ve API sözleşmesi

Bu dosya, dört parçanın birbirine **nasıl bağlandığını** anlatır. Biri bu sözleşmeyi değiştirecekse önce PR açar, diğerleri onaylar.

## Genel akış

```
 ┌──────────────┐     ┌──────────────────────┐     ┌──────────────┐     ┌──────────────┐
 │ Kaynak       │     │ ai/  (Şuayb)         │     │ backend/     │     │ frontend/    │
 │ SUMO simül.  │ ──▶ │ YOLO araç sayımı     │ ──▶ │ Yakup·Rumet· │ ──▶ │ (Atacan)     │
 │ ya da kamera │     │ RL ajanı: faz kararı │     │ FastAPI + DB │     │ Web paneli   │
 └──────────────┘     └──────────────────────┘     └──────────────┘     └──────────────┘
                                 ▲                         ▲                    ▲
                                 └──────── security/ (Rumet): kimlik doğrulama, ─┘
                                           fail-safe, log, güvenlik testleri
```

1. **Kaynak:** Bugün SUMO simülasyonu. Faz 4'te kamera görüntüsü.
2. **AI:** Şerit başına kuyruk ve bekleme bilgisini alır, her 5 sn'de bir "hangi yöne yeşil" kararı verir (canlı akışı yapay zekâ değil, klasik bir yöntem olan Max Pressure yönetir; nedeni [bekcili_kiyas.md](../../ai/results/bekcili_kiyas.md)).
3. **Backend:** AI'ın ürettiği ölçümleri saklar, panele REST ve WebSocket ile sunar, simülasyon çalıştırma isteklerini kuyruğa alır.
4. **Frontend:** Canlı kavşak görünümü, sabit ışık ve AI kıyası, senaryo seçme.

## Altın kural: fail-safe

AI **hiçbir zaman** tek başına ışığı kontrol eden son nokta olmaz. AI cevap vermezse, hatalı ya da anlamsız karar üretirse sistem otomatik olarak **sabit süreli programa** döner. Minimum yeşil (10 sn) ve sarı (3 sn) kuralları AI'dan bağımsız olarak denetlenir. Sahibi: Rumet + Şuayb.

## Teknoloji seçimleri

| Parça | Seçim | Neden |
|---|---|---|
| AI | Python, SUMO, sumo-rl, stable-baselines3, (ileride) Ultralytics YOLO | Mevcut kod bu |
| Backend | Python + FastAPI, SQLite (başlangıç) → PostgreSQL | AI ile aynı dil; model ve SUMO doğrudan çağrılabilir |
| Frontend | Next.js + Tailwind (CommunityHub ile aynı) | Ekip bu yığını zaten tanıyor |
| Güvenlik | GitHub Dependabot, CodeQL, secret scanning, OWASP ZAP | Ücretsiz, repoya gömülü |

Ekip başka bir yığında anlaşırsa bu tablo güncellenir.

## API sözleşmesi (v0)

Tüm yollar `/api` altında. JSON döner.

| Yöntem | Yol | Ne yapar | Kimlik | Yazan |
|---|---|---|---|---|
| GET | `/api/health` | Servis ayakta mı | Yok | Yakup |
| GET | `/api/kavsaklar` | Kayıtlı kavşak listesi | Yok | Atacan |
| GET | `/api/kavsaklar/{id}/ozet` | Sabit ışık vs Max Pressure kıyas sonuçları | Yok | Yakup |
| WS | `/api/ws/kavsaklar/{id}` | Canlı durum: aktif faz, şerit kuyrukları | Yok (salt okunur) | Yakup |
| POST | `/api/simulasyonlar` | Yeni simülasyon başlat (senaryo seçerek) | **API anahtarı** | Rumet |
| GET | `/api/simulasyonlar/{run_id}` | Çalışmanın durumu ve sonucu | Yok | Rumet |
| GET | `/api/kavsaklar/{id}/bekci` | Bekçi kilitli mi, insan onayı bekliyor mu | Yok | Rumet |
| POST | `/api/kavsaklar/{id}/bekci/onay` | Bekçinin kilidini aç (insan onayı) | **API anahtarı** | Rumet |

API anahtarı istek başlığında gönderilir: `X-API-Key: ...`

### Örnek: `GET /api/health`

```json
{"durum": "ayakta"}
```

### Örnek: `GET /api/kavsaklar`

```json
[
  {
    "id": 1,
    "ad": "Diyarbakır - prototip kavşak",
    "ilce": "Bağlar / Kayapınar",
    "enlem": 37.933664,
    "boylam": 40.195836,
    "serit_sayisi": 6
  }
]
```

`serit_sayisi` kavşağa giren şeritlerin toplamı. `id`, diğer uçlardaki `{id}` ile aynıdır.

### Örnek: `GET /api/kavsaklar/1/ozet`

```json
{
  "kavsak_id": 1,
  "ad": "Diyarbakır - prototip kavşak",
  "senaryo": "varsayilan",
  "sabit": {"ort_bekleme_sn": 77.2, "ort_yolculuk_sn": 135.8, "gecen_arac": 2120},
  "ai":    {"ort_bekleme_sn": 7.8, "ort_yolculuk_sn": 52.9, "gecen_arac": 2212},
  "fark_yuzde": {"bekleme": -89.9, "yolculuk": -61.0}
}
```

`ai` alanı, canlı akışı da yöneten Max Pressure'ın sonucudur (bekçi açık, 5 sn'de bir karar, 3 sn sarı + 1 sn all-red). Alan adı, sözleşme bozulmasın diye `ai` kaldı.

İsteğe bağlı `?senaryo=sabah_pik` ile başka bir senaryonun sonucu istenir; verilmezse `varsayilan`. Bilinmeyen senaryo `422` alır.

Bu uç simülasyon başlatmaz, hazır sonucu okur. Kavşak yoksa ya da o senaryo hiç çalıştırılmadıysa cevap `404` olur; önce `POST /api/simulasyonlar` ile çalıştırılmalıdır.

### Örnek: `POST /api/simulasyonlar`

İstek (başlıkta `X-API-Key`). `senaryo` verilmezse `varsayilan` kullanılır. Bilinmeyen bir senaryo ya da fazladan bir alan gelirse cevap `422` olur.

```json
{"senaryo": "sabah_pik"}
```

Cevap: `202 Accepted`. `Location` başlığı durum adresini verir.

```json
{
  "run_id": "3f2a9c1e0b7d4e6f8a5b2c1d0e9f8a7b",
  "durum": "bekliyor",
  "senaryo": "sabah_pik",
  "durum_adresi": "/api/simulasyonlar/3f2a9c1e0b7d4e6f8a5b2c1d0e9f8a7b"
}
```

Hata kodları:
- `401`: anahtar yok ya da yanlış.
- `413`: istek gövdesi 4 KB'tan büyük.
- `429`: istek sınırı aşıldı. `Retry-After` başlığı kaç saniye beklenmesi gerektiğini söyler.
- `503`: aynı anda çok fazla simülasyon çalışıyor.

### Örnek: `GET /api/simulasyonlar/{run_id}`

`durum` şu değerlerden biridir: `bekliyor`, `calisiyor`, `bitti`, `hata`. `sonuc` alanı yukarıdaki `/ozet` JSON'uyla aynı biçimdedir ve yalnızca `bitti` durumunda dolar.

`veri_kaynagi` alanı `ai` ya da `sahte` olur. `ai/src/servis.py` henüz yokken `sahte` gelir; panel bu durumda "örnek veri" uyarısı gösterir.

```json
{
  "run_id": "3f2a9c1e0b7d4e6f8a5b2c1d0e9f8a7b",
  "senaryo": "sabah_pik",
  "durum": "bitti",
  "olusturma_zamani": "2026-12-16T19:20:00+00:00",
  "baslama_zamani": "2026-12-16T19:20:00+00:00",
  "bitis_zamani": "2026-12-16T19:21:40+00:00",
  "veri_kaynagi": "ai",
  "sonuc": {"kavsak_id": 1, "senaryo": "sabah_pik", "sabit": {}, "ai": {}, "fark_yuzde": {}},
  "hata": null
}
```

Olmayan bir `run_id` için cevap `404` olur. `run_id` 32 haneli onaltılık (hex) değilse cevap `422` olur.

### Örnek: WebSocket mesajı (her 10 sn)

```json
{
  "zaman_sn": 1830,
  "aktif_faz": "kuzey_guney_yesil",
  "kaynak": "ai",
  "seritler": [
    {"id": "kuzey_0", "kuyruk_arac": 4, "bekleme_sn": 18.0},
    {"id": "dogu_0",  "kuyruk_arac": 9, "bekleme_sn": 41.5}
  ]
}
```

Bütün izleyiciler aynı simülasyonu (`varsayilan`) görür; simülasyon bitince baştan başlar. Gerçek simülasyon çalıştırılamıyorsa, kavşak yoksa, `Origin` izinli değilse ya da bağlantı sınırı dolduysa (IP başına aynı anda en fazla 5) bağlantı kurulmadan `403` ile reddedilir.

`kaynak` alanı `ai` ya da `sabit_yedek` olur (`ai`: kararı bekçinin denetlediği yöntem veriyor, şu an Max Pressure). Panel, fail-safe devreye girdiğinde bunu kırmızı uyarı olarak gösterir.

### Örnek: bekçi durumu ve insan onayı

`GET /api/kavsaklar/1/bekci` → `{"kilitli": true}`. Bekçi 5 dakikada 3 kural ihlali görürse kilitlenir; ışığı sabit program yönetir ve kontrol kendiliğinden geri dönmez.

`POST /api/kavsaklar/1/bekci/onay` (gövdesiz, `X-API-Key` ile) → `202` ve `{"durum": "iletildi"}`. Kilit, simülasyonun sıradaki adımında açılır. Bekçi kilitli değilse cevap `409` olur. Canlı yayını olmayan kavşakta iki uç da `404` döner.

### AI tarafının backend'e verdiği arayüz

Şuayb `ai/src/servis.py` içinde şu iki fonksiyonu sağlar; backend (Yakup ve Rumet) bunları çağırır:

```python
def ozet_hesapla(senaryo: str) -> dict: ...         # yukarıdaki /ozet JSON'unu döner
def simulasyon_akisi(senaryo: str, bekci: Bekci | None = None) -> Iterator[dict]: ...  # her adımda WebSocket mesajını üretir
```

Senaryo adları: `varsayilan`, `sabah_pik`, `aksam_pik`, `gece`.
